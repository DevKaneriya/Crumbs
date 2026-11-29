"""
Chat model factory (LangChain).

Everything is driven by environment variables, so switching provider/model or
adding the API key needs no code change:

    CHATBOT_PROVIDER=anthropic          # any LangChain `init_chat_model` provider
    CHATBOT_MODEL=
    CHATBOT_API_KEY=...                 # or the provider's own env var, e.g. ANTHROPIC_API_KEY

For a non-Anthropic provider, also `pip install` its LangChain integration
(e.g. `langchain-openai` for CHATBOT_PROVIDER=openai).
"""
import os

from django.conf import settings
from langchain.chat_models import init_chat_model

# Provider -> environment variable its LangChain integration reads by default.
PROVIDER_KEY_ENV = {
    'anthropic': 'ANTHROPIC_API_KEY',
    'openai': 'OPENAI_API_KEY',
    'google_genai': 'GOOGLE_API_KEY',
    'mistralai': 'MISTRAL_API_KEY',
    'groq': 'GROQ_API_KEY',
}


def provider() -> str:
    return (settings.CHATBOT_PROVIDER or 'anthropic').strip().lower()


def api_key() -> str:
    if settings.CHATBOT_API_KEY:
        return settings.CHATBOT_API_KEY
    env_name = PROVIDER_KEY_ENV.get(provider())
    return os.environ.get(env_name, '') if env_name else ''


def is_configured() -> bool:
    """True when the assistant can actually call a model."""
    if not settings.CHATBOT_ENABLED:
        return False
    # Providers without a key mapping (e.g. local Ollama) are assumed configured.
    return bool(api_key()) or provider() not in PROVIDER_KEY_ENV


def is_anthropic() -> bool:
    return provider() == 'anthropic'


def build_chat_model():
    kwargs = {
        'max_tokens': settings.CHATBOT_MAX_TOKENS,
        'timeout': settings.CHATBOT_TIMEOUT_SECONDS,
        'max_retries': 2,
    }
    key = api_key()
    if key:
        kwargs['api_key'] = key

    if is_anthropic():
        from langchain_anthropic import ChatAnthropic

        if settings.CHATBOT_EFFORT:
            # Short shop-assistant replies don't need deep reasoning; 'low' keeps it fast and cheap.
            kwargs['output_config'] = {'effort': settings.CHATBOT_EFFORT}
        if settings.CHATBOT_REFUSAL_FALLBACK:
            # If the model declines a request, Anthropic re-runs it on a fallback model server-side.
            kwargs['betas'] = ['server-side-fallback-2026-07-01']
            kwargs['model_kwargs'] = {'fallbacks': 'default'}
        return ChatAnthropic(model=settings.CHATBOT_MODEL, **kwargs)

    return init_chat_model(settings.CHATBOT_MODEL, model_provider=provider(), **kwargs)
