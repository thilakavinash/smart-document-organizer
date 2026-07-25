"""
OpenAI provider.
Requires: pip install openai
Config: settings.LLM_PROVIDER = "openai", settings.LLM_MODEL e.g. "gpt-4o-mini",
        settings.LLM_API_KEY = your OpenAI API key.
"""


def call(prompt: str, model: str, api_key: str, timeout: int) -> str:
    """Returns the raw text response from OpenAI. Raises on failure - the
    caller (llm_classifier.classify_with_llm) is responsible for catching
    exceptions and treating them as 'LLM unavailable'."""
    from openai import OpenAI

    client = OpenAI(api_key=api_key, timeout=timeout)
    response = client.chat.completions.create(
        model=model,
        temperature=0,
        max_tokens=500,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content or ""
