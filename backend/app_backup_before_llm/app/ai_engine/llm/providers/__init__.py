"""
Provider registry
------------------
Maps a provider name (string, from settings.LLM_PROVIDER) to the module that
implements `call(prompt, model, api_key, timeout) -> str` for that provider.

Adding a new provider means adding one module + one registry entry here -
no other application code needs to change (satisfies the provider-agnostic
requirement: switching providers is a config change, not a code change).
"""
from importlib import import_module
from types import ModuleType
from typing import Optional

_PROVIDER_MODULES = {
    "claude": "app.ai_engine.llm.providers.claude_provider",
    "openai": "app.ai_engine.llm.providers.openai_provider",
    "gemini": "app.ai_engine.llm.providers.gemini_provider",
}


def get_provider(name: str) -> Optional[ModuleType]:
    """
    Returns the provider module for `name`, or None if the name is unknown
    or the provider's SDK isn't installed. Never raises - callers treat a
    None return the same as "LLM unavailable" and fall back to keeping the
    existing rule-based result untouched.
    """
    if not name:
        return None
    module_path = _PROVIDER_MODULES.get(name.strip().lower())
    if not module_path:
        return None
    try:
        return import_module(module_path)
    except ImportError:
        return None


def available_providers() -> list[str]:
    return list(_PROVIDER_MODULES.keys())
