"""
Anthropic Claude provider.
Requires: pip install anthropic
Config: settings.LLM_PROVIDER = "claude", settings.LLM_MODEL e.g. "claude-sonnet-4-6",
        settings.LLM_API_KEY = your Anthropic API key.
"""


def call(prompt: str, model: str, api_key: str, timeout: int) -> str:
    """Returns the raw text response from Claude. Raises on failure - the
    caller (llm_classifier.classify_with_llm) is responsible for catching
    exceptions and treating them as 'LLM unavailable'."""
    import anthropic

    client = anthropic.Anthropic(api_key=api_key, timeout=timeout)
    response = client.messages.create(
        model=model,
        max_tokens=500,
        temperature=0,
        messages=[{"role": "user", "content": prompt}],
    )
    parts = [
        block.text for block in response.content
        if getattr(block, "type", None) == "text"
    ]
    return "\n".join(parts)
