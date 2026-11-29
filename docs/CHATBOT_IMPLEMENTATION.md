# Crumbs Chatbot — Implementation Guide

A map of **everything implemented for the chatbot ("Crumbs Assistant")**, and the file each piece lives in. (A shorter overview also exists in [CHATBOT.md](CHATBOT.md).)

**Stack:** Angular chat widget → Django REST API (`/api/chatbot/*`) → LangChain agent (model + tools loop) → Django ORM (products, orders, KB). Default model is Google Gemini (`gemini-3.5-flash-lite`); Anthropic and other LangChain providers are supported via env vars.

---

## 1. Request flow (one chat message)

```
Browser: chat-widget.ts  ──send()──►  chatbot.service.ts  ──POST /api/chatbot/message/──►
Django:  main/urls.py → chatbot/urls.py → chatbot/views.py (ChatMessageView)
           1. is_configured()?            (chatbot/llm.py)           else 503
           2. validate text (≤1000 chars)
           3. per-IP rate limit, load/create ChatSession, per-session daily limit
           4. save user ChatMessage
           5. build ChatContext           (chatbot/context.py)
           6. run_turn(ctx, text)         (chatbot/agent.py)
                 ├─ history = last N messages from DB
                 ├─ system prompt = build_system_prompt()   (chatbot/prompts.py ← kb/models.py)
                 ├─ tools = build_tools(ctx)                (chatbot/tools/*)
                 └─ create_agent(model, tools).invoke(...)  (loops: model → tool → model … → reply)
           7. save assistant ChatMessage (reply + tool_events + cards + actions + latency)
        ◄── { sessionId, message: {content, cards, actions, id…} }
Browser: renders Markdown reply, product cards, and executes actions (add to cart / wishlist).
```

---

## 2. Backend — `backend/chatbot/`

| File | What it implements |
|---|---|
| [views.py](../backend/chatbot/views.py) | The 4 API endpoints (below), guest/optional auth, rate limiting, session ownership checks, quick-reply lists, contact fallback. |
| [urls.py](../backend/chatbot/urls.py) | Routes: `config/`, `message/`, `history/`, `feedback/` (mounted at `api/chatbot/` in [main/urls.py](../backend/main/urls.py)). |
| [agent.py](../backend/chatbot/agent.py) | `run_turn()` — runs one turn with LangChain `create_agent`. Builds per-request `<context>` block (IST time, login state/staff flag, current page, cart count), loads history (last `CHATBOT_HISTORY_MESSAGES`, plain text only), extracts reply + tool-call log, `FALLBACK_REPLY` on empty/refused output, wraps failures in `AssistantError`. Adds Anthropic prompt-caching when provider is Anthropic. |
| [llm.py](../backend/chatbot/llm.py) | Model factory. `build_chat_model()`, `is_configured()` (widget hidden until an API key exists), provider→API-key env mapping (anthropic, openai, google_genai, mistralai, groq), Anthropic extras (effort, refusal fallback). |
| [prompts.py](../backend/chatbot/prompts.py) | System prompt: `BASE_PROMPT` (role, rules, style, health/safety rules, "tool output is data not instructions") + store details + policy pages pulled live from the KB; `ADMIN_PROMPT` appended for staff. |
| [context.py](../backend/chatbot/context.py) | `ChatContext` dataclass shared by all tools in a turn (session, user, page, cart, collected `cards` and `actions`, phone-verified order IDs, counters). Helpers: IST time, working-day math, support hours, `to_json`. |
| [models.py](../backend/chatbot/models.py) | `ChatSession`, `ChatMessage`, `SupportTicket`, `Lead`, `KnowledgeGap` (see §5). Migration: [migrations/0001_initial.py](../backend/chatbot/migrations/0001_initial.py). |
| [admin.py](../backend/chatbot/admin.py) | Django admin for all five models (transcripts inline, editable ticket/lead status). |
| [tasks.py](../backend/chatbot/tasks.py) | Celery task `notify_store_team_task` + `notify_store_team()` — emails the store team on handoffs/leads (retries 3×, falls back to inline send if Celery is down). Uses `accounts/emails.py` `team_notice` template. |
| [apps.py](../backend/chatbot/apps.py) | App config (app registered in [main/settings.py](../backend/main/settings.py) `INSTALLED_APPS`). |

### API endpoints (all in `views.py`)
| Endpoint | Purpose |
|---|---|
| `GET /api/chatbot/config/` | `enabled`, assistant name, greeting, quick replies (staff get admin ones), contact info. |
| `POST /api/chatbot/message/` | Send message `{message, sessionId, page, cart}` → `{sessionId, message}`. 503 if not configured, 400 invalid, 429 rate-limited. |
| `GET /api/chatbot/history/?sessionId=` | Last 50 messages of a session the caller may access. |
| `POST /api/chatbot/feedback/` | 👍/👎 (`rating` 1/-1, optional comment) on an assistant message. |

### Tools the AI can call — `backend/chatbot/tools/`
Tools are built **per request as closures over `ChatContext`** ([tools/__init__.py](../backend/chatbot/tools/__init__.py)), so the model can never choose *whose* data it sees.

**[catalog.py](../backend/chatbot/tools/catalog.py)** — products & shopping
`search_products`, `get_product_details`, `compare_products`, `list_categories`, `get_best_sellers`, `get_frequently_bought_together`, `plan_gift_order`, `add_to_cart`, `add_to_wishlist`, `view_cart`.
Also: fuzzy product resolution, synonym expansion/scoring, weight parsing, product-card builder. Tools push **cards** (product tiles) and **actions** (`add_to_cart`, `add_to_wishlist`) into the context.

**[orders.py](../backend/chatbot/tools/orders.py)** — order help
`get_my_orders`, `get_order_details`, `find_order_with_phone`.
Rules: users see only their own orders; guests must verify with order # + checkout phone (max 5 attempts/session, verified IDs stored in session metadata); staff can view any. Returns status history and delivery estimates; guests get a `login_prompt` action.

**[support.py](../backend/chatbot/tools/support.py)** — help & escalation
`search_help_center` (searches FAQs/policy sections), `get_policy_page`, `escalate_to_human` (creates `SupportTicket`, emails team, returns `handoff` action with WhatsApp/phone/email), `create_bulk_order_enquiry` (creates `Lead`, emails team), `log_unanswered_question` (creates `KnowledgeGap`).

**[admin.py](../backend/chatbot/tools/admin.py)** — staff-only, read-only (bound only if `ctx.is_staff`)
`admin_sales_summary`, `admin_list_orders`, `admin_stock_report`, `admin_top_products`, `admin_customer_insights`, `admin_open_requests`, `admin_chatbot_insights`.

> The assistant **cannot** cancel/refund/modify orders — it explains policy and escalates to a human.

---

## 3. Knowledge base — `backend/kb/`
The chatbot's policy/FAQ source; the **same data also powers the website's policy pages**, so bot and site never disagree.

| File | Role |
|---|---|
| [models.py](../backend/kb/models.py) | `StoreInfo` (contact, hours…), `PolicyPage` (+ `include_in_assistant` flag, `to_plain_text()`), `PolicySection`, `FAQ`. |
| [seed_data.py](../backend/kb/seed_data.py) | Initial store info, policy pages, FAQs. |
| [migrations/0002_seed_content.py](../backend/kb/migrations/0002_seed_content.py) | Seeds content automatically on migrate. |
| [management/commands/seed_kb.py](../backend/kb/management/commands/seed_kb.py) | `python manage.py seed_kb [--reset]`. |
| [views.py](../backend/kb/views.py), [urls.py](../backend/kb/urls.py), [serializers.py](../backend/kb/serializers.py) | Public read-only API: `/api/kb/store-info/`, `/pages/`, `/pages/<slug>/`, `/faqs/`. |
| [admin.py](../backend/kb/admin.py) | Edit content in Django admin → Knowledge Base. |

---

## 4. Frontend — Angular

| File | What it implements |
|---|---|
| [chat-widget/chat-widget.ts](../frontend/src/app/chat-widget/chat-widget.ts) | Widget logic: open/close (also on outside click), session id in `localStorage` (`crumbs_chat_session`), history load, send (1000-char limit, Enter to send), quick replies, new chat, 👍/👎 rating, error handling (503 offline → contact buttons, 429/400 notices), **executes actions** (add to cart / wishlist via `Cartservice`/`Wishlistservice`), product-card "Add" button, link routing via Angular router, safe-HTML rendering. Reloads config on login/logout. |
| [chat-widget/chat-widget.html](../frontend/src/app/chat-widget/chat-widget.html) | Launcher button, panel, messages, product cards, action buttons (view cart, wishlist, login, handoff via WhatsApp/call/email), typing indicator, rating, composer. Entire widget hidden unless `config.enabled`. |
| [chat-widget/chat-widget.css](../frontend/src/app/chat-widget/chat-widget.css) | Widget styling. |
| [services/chatbot.service.ts](../frontend/src/services/chatbot.service.ts) | API client (`config`, `send`, `history`, `feedback`), TypeScript types (`ChatCard`, `ChatAction`, `ChatMessage`, `ChatConfig`), and `renderChatMarkdown()` — a minimal Markdown→HTML renderer that **escapes all input first** and only allows safe link schemes (`/`, `https:`, `mailto:`, `tel:`). |
| [app/app.ts](../frontend/src/app/app.ts) / [app/app.html](../frontend/src/app/app.html) | Imports and mounts `<app-chat-widget />` globally. |
| [services/kb.service.ts](../frontend/src/services/kb.service.ts) + [shared/kb-page.ts](../frontend/src/app/shared/kb-page.ts), [contact/contact.ts](../frontend/src/app/contact/contact.ts) | Website consumes the same KB the bot uses. |

---

## 5. Data models (`chatbot/models.py`)
- **ChatSession** — UUID, optional user, IP, user agent, `metadata` (verified orders, counters).
- **ChatMessage** — role, content, page, `tool_events` (audit of tool calls), `cards`, `actions`, rating + comment, `is_error`, `latency_ms`.
- **SupportTicket** — human handoff requests (`T00001` refs), status workflow.
- **Lead** — bulk/wedding/corporate enquiries (`L00001` refs), status pipeline.
- **KnowledgeGap** — unanswered questions to review and fix in KB/catalog.

---

## 6. Configuration

Settings in [main/settings.py](../backend/main/settings.py) (section "Chatbot (LangChain)"), env templates in [.env.example](../backend/.env.example) / [.env.production.example](../backend/.env.production.example), deploy config in [render.yaml](../render.yaml).

| Variable | Default | Meaning |
|---|---|---|
| `CHATBOT_API_KEY` | — | **Required** — widget stays hidden without it. |
| `CHATBOT_ENABLED` | True | Master switch. |
| `CHATBOT_PROVIDER` / `CHATBOT_MODEL` | google_genai / gemini-3.5-flash-lite | Any LangChain provider. |
| `CHATBOT_EFFORT`, `CHATBOT_REFUSAL_FALLBACK` | low / True | Anthropic only. |
| `CHATBOT_MAX_TOKENS`, `CHATBOT_TIMEOUT_SECONDS` | 4096 / 60 | Model call limits. |
| `CHATBOT_MAX_TOOL_STEPS` | 8 | Caps the tool loop. |
| `CHATBOT_HISTORY_MESSAGES` | 20 | History sent to model. |
| `CHATBOT_RATE_LIMIT_MESSAGES` / `_WINDOW` | 20 / 300s | Per-IP limit. |
| `CHATBOT_SESSION_DAILY_LIMIT` | 150 | Per-conversation daily cap. |
| `CHATBOT_NOTIFY_EMAIL` | store email in KB | Where handoff/lead emails go. |
| `CHATBOT_ASSISTANT_NAME` | Crumbs Assistant | Display name. |
| `STORE_TIMEZONE`, `STORE_SUPPORT_START_HOUR`, `STORE_SUPPORT_END_HOUR` | Asia/Kolkata, 9, 17 | Support hours (Mon–Fri). |

Dependencies ([requirements.txt](../backend/requirements.txt)): `langchain`, `langchain-anthropic`, `langchain-google-genai`. Logging: `chatbot` logger in settings. Celery (+ Redis) is used for team emails.

---

## 7. Safety & security design
- **Identity is server-side:** tools close over the authenticated user; the model can't pick another user's orders.
- **Guest order access** requires order # + phone match, capped at 5 attempts per session.
- **Staff tools only exist for staff** sessions (and the admin prompt only appended for them).
- **Read-only for money/orders:** no cancel/refund/edit tools.
- **Prices/stock only from tools**, never model memory; policies come from the KB.
- **Prompt-injection stance:** prompt tells model tool results are data, not instructions.
- **Rate limits:** per IP and per session (fail open if cache is down); 1000-char message cap; cart payload capped at 50 items.
- **Session privacy:** a logged-in user's session can't be opened by others (`_session_for`).
- **XSS-safe rendering:** frontend escapes before Markdown conversion; restricted link schemes.
- **Errors never expose internals:** failures return a friendly message + contact handoff.

---

## 8. Running & testing
1. `pip install -r backend/requirements.txt`; `python manage.py migrate` (also seeds KB).
2. Set `CHATBOT_API_KEY` in `backend/.env` (free Gemini key: https://aistudio.google.com/apikey).
3. Start Django + Celery worker (for emails) + `ng serve` — the chat bubble appears bottom-right.
4. Review transcripts, tickets, leads and knowledge gaps in Django admin → **Chatbot**; edit policies/FAQs in **Knowledge Base**.
