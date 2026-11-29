# Crumbs Assistant: AI Chatbot

An AI shopping assistant inside the Crumbs storefront. Customers use it to find products, add to cart, track orders, read policies and reach the team. Staff can ask read-only questions about sales, stock and requests.

Built with **LangChain** (agent + tool calling) on **Django REST Framework**, with an **Angular** chat widget. Default model: Google **Gemini** (free tier).

---

## 1. How it works

```
Angular widget  ──►  /api/chatbot/*  ──►  views.py  ──►  agent.py  ──►  llm.py (model)
                                                              │
                                                              ▼
                                                      tools/* (Django ORM)  ──►  kb app (policies, FAQs)
```

One chat turn:
1. Widget calls `POST /api/chatbot/message/` with message, session ID, page and cart.
2. `views.py` validates, rate-limits, loads the `ChatSession`, saves the message.
3. `agent.py` builds the agent (model + tools + system prompt), replays the last 20 messages and adds a context block (time, login state, page, cart size).
4. The model calls tools (max 8 steps) and writes a reply.
5. Tools also return **cards** (product tiles) and **actions** (add to cart, login prompt, human handoff).
6. The reply is saved and sent back.

---

## 2. Features

**Customers**
- **Products:** search, details, compare, categories, best sellers, bought-together, gift-order planner.
- **Cart & wishlist:** add items (only when asked), view cart with saving tips.
- **Orders:** logged-in users see their own; guests need order number + phone.
- **Policies & FAQs:** answered from the knowledge base.
- **Bulk orders:** saved as a `Lead`, team emailed.
- **Human handoff:** creates a `SupportTicket`, shows WhatsApp / Call / Email buttons.
- **Learning:** unanswered questions saved as `KnowledgeGap`.
- **Extras:** thumbs up/down feedback; replies in English, Hindi, Gujarati or Hinglish.

**Staff** (`is_staff` only, read-only): sales summary, order list, stock report, top products, customer insights, open requests, chatbot stats.

**Never does:** cancel/refund orders, invent prices or offers, give medical advice, discuss non-Crumbs topics.

---

## 3. Safety

- Tools are built **per request** for the real user, so the model can't choose whose data it reads.
- Rate limits: 20 messages / 5 min per IP, 150 / day per session; 1,000 chars per message.
- Guest order lookups: max 5 per chat.
- Replies are HTML-escaped before Markdown, so there's no XSS.
- On model failure the user gets a friendly error plus contact buttons.
- Team emails go through a Celery task with 3 retries.

---

## 4. Files

### Backend: `backend/chatbot/`
| File | Purpose |
|---|---|
| `urls.py` | Routes: `config/`, `message/`, `history/`, `feedback/` |
| `views.py` | Endpoints, optional-cookie auth, rate limiting, session checks |
| `agent.py` | `run_turn()`: runs one chat turn |
| `llm.py` | Builds the model; picks the provider |
| `prompts.py` | System prompt (built from the knowledge base) |
| `context.py` | `ChatContext`, IST time, support-hours helpers |
| `models.py` | `ChatSession`, `ChatMessage`, `SupportTicket`, `Lead`, `KnowledgeGap` |
| `tasks.py` | Celery email to the store team |
| `admin.py` | Django admin for the models |

### Tools: `backend/chatbot/tools/`
| File | Tools |
|---|---|
| `catalog.py` | `search_products`, `get_product_details`, `compare_products`, `list_categories`, `get_best_sellers`, `get_frequently_bought_together`, `plan_gift_order`, `add_to_cart`, `add_to_wishlist`, `view_cart` |
| `orders.py` | `get_my_orders`, `get_order_details`, `find_order_with_phone` |
| `support.py` | `search_help_center`, `get_policy_page`, `escalate_to_human`, `create_bulk_order_enquiry`, `log_unanswered_question` |
| `admin.py` | 7 staff tools, all named `admin_*` |
| `__init__.py` | `build_tools()` combines them all |

### Knowledge base: `backend/kb/`
Stores policies, store info and FAQs in the database, shared by the website and the bot. Edit in Django admin and both update.
- `models.py`: `StoreInfo`, `PolicyPage`, `PolicySection`, `FAQ`
- `seed_data.py` + `management/commands/seed_kb.py`: load starting content with `python manage.py seed_kb`
- `views.py`, `urls.py`: API at `/api/kb/`

### Config
- `backend/main/settings.py`: `CHATBOT_*` settings
- `backend/main/urls.py`: mounts `api/chatbot/` and `api/kb/`
- `backend/requirements.txt`: langchain packages
- `backend/.env.example`: env template
- `render.yaml`: deployment (API key entered in the Render dashboard)

### Frontend: `frontend/src/`
| File | Purpose |
|---|---|
| `app/chat-widget/chat-widget.ts` / `.html` / `.css` | The widget: launcher, messages, product cards, quick replies, handoff buttons |
| `services/chatbot.service.ts` | API calls + safe Markdown renderer |
| `services/kb.service.ts` | Fetches policies from `/api/kb/` |
| `app/shared/kb-page.ts` | Renders policy pages from the knowledge base |
| `app/app.ts` / `app.html` | Mounts `<app-chat-widget />` on every page |

---

## 5. API

| Endpoint | Purpose |
|---|---|
| `GET /api/chatbot/config/` | Is the bot enabled, name, greeting, quick replies |
| `POST /api/chatbot/message/` | Send a message, get a reply |
| `GET /api/chatbot/history/?sessionId=` | Last 50 messages |
| `POST /api/chatbot/feedback/` | Thumbs up (1) / down (-1) |

---

## 6. Configuration (env vars)

| Variable | Default | Notes |
|---|---|---|
| `CHATBOT_API_KEY` | empty | **Required.** The widget stays hidden without it |
| `CHATBOT_PROVIDER` | `google_genai` | Or `anthropic`, `openai`, etc. |
| `CHATBOT_MODEL` | `gemini-3.5-flash-lite` | |
| `CHATBOT_ENABLED` | `True` | Master switch |
| `CHATBOT_NOTIFY_EMAIL` | store email in the KB | Where handoff and lead emails go |

Other limits (tokens, timeout, tool steps, history size, rate limits) are in `settings.py`. Switching provider needs no code changes.

> The free Gemini tier has request limits. Use a paid key for real customers.
