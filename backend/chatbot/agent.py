"""One assistant turn: LangChain agent (model + tools loop) over the stored conversation."""
import logging

from django.conf import settings
from langchain.agents import create_agent
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from .context import ChatContext, local_now
from .llm import build_chat_model, is_anthropic
from .models import ChatMessage
from .prompts import build_system_prompt
from .tools import build_tools

logger = logging.getLogger('chatbot')

FALLBACK_REPLY = ("Sorry, I couldn't help with that one. You can reach our team on WhatsApp/phone or by email — "
                  "or ask me something else about our products, orders or policies.")


class AssistantError(Exception):
    """Raised when the model call fails (network, auth, provider errors)."""


def _context_block(ctx: ChatContext) -> str:
    if ctx.is_authenticated:
        name = ctx.user.get_full_name() or ctx.user.email
        who = f'logged in as {name} ({ctx.user.email})' + (' — STAFF' if ctx.is_staff else '')
    else:
        who = 'not logged in (guest)'
    lines = [
        f'Current time: {local_now().strftime("%a %d %b %Y, %I:%M %p")} IST',
        f'Customer: {who}',
    ]
    if ctx.page_path:
        lines.append(f'Customer is viewing: {ctx.page_path}')
    if ctx.cart_snapshot:
        lines.append(f'Items in cart: {sum(int(i.get("quantity") or 0) for i in ctx.cart_snapshot)}')
    return '<context>\n' + '\n'.join(lines) + '\n</context>'


def _history(session) -> list:
    """Previous turns as plain text (tool calls of earlier turns are not replayed)."""
    rows = list(session.messages.filter(is_error=False)
                .order_by('-created_at', '-id')[:settings.CHATBOT_HISTORY_MESSAGES])
    rows.reverse()
    messages = []
    for m in rows:
        if m.role == ChatMessage.ROLE_USER:
            messages.append(HumanMessage(content=m.content))
        elif messages:  # never start the history with an assistant turn
            messages.append(AIMessage(content=m.content))
    return messages


def _text_of(message: AIMessage) -> str:
    content = message.content
    if isinstance(content, str):
        return content.strip()
    parts = [block.get('text', '') for block in content
             if isinstance(block, dict) and block.get('type') == 'text']
    return '\n'.join(p for p in parts if p).strip()


def _system_message(ctx: ChatContext) -> SystemMessage:
    text = build_system_prompt(ctx.is_staff)
    if is_anthropic():
        # Stable prefix (tools + system) is cached by Anthropic across turns and customers.
        return SystemMessage(content=[{'type': 'text', 'text': text, 'cache_control': {'type': 'ephemeral'}}])
    return SystemMessage(content=text)


def run_turn(ctx: ChatContext, user_message: str) -> tuple[str, list]:
    """Run the agent for one customer message. Returns (reply_text, tool_events)."""
    history = _history(ctx.session)
    turn = HumanMessage(content=f'{_context_block(ctx)}\n\n{user_message}')
    try:
        agent = create_agent(build_chat_model(), build_tools(ctx), system_prompt=_system_message(ctx))
        result = agent.invoke(
            {'messages': [*history, turn]},
            config={'recursion_limit': settings.CHATBOT_MAX_TOOL_STEPS * 2 + 1},
        )
    except Exception as exc:
        # GraphRecursionError, provider/auth/network errors, etc.
        logger.exception('Assistant turn failed for session %s', ctx.session.id)
        raise AssistantError(str(exc)) from exc

    new_messages = result['messages'][len(history) + 1:]
    tool_events = [{'name': call['name'], 'args': call.get('args', {})}
                   for m in new_messages if isinstance(m, AIMessage) for call in (m.tool_calls or [])]

    final = next((m for m in reversed(new_messages) if isinstance(m, AIMessage)), None)
    reply = _text_of(final) if final else ''
    stop_reason = (final.response_metadata or {}).get('stop_reason') if final else None
    if stop_reason == 'refusal' or not reply:
        logger.warning('Empty/refused assistant reply (stop_reason=%s) in session %s', stop_reason, ctx.session.id)
        reply = FALLBACK_REPLY
    return reply, tool_events
