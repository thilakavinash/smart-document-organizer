"""
Google Gemini provider.
Requires: pip install google-generativeai
Config: settings.LLM_PROVIDER = "gemini", settings.LLM_MODEL e.g. "gemini-1.5-flash",
        settings.LLM_API_KEY = your Gemini API key.
"""


def call(prompt: str, model: str, api_key: str, timeout: int) -> str:
    """Returns the raw text response from Gemini. Raises on failure - the
    caller (llm_classifier.classify_with_llm) is responsible for catching
    exceptions and treating them as 'LLM unavailable'."""
    import google.generativeai as genai

    genai.configure(api_key=api_key)
    gen_model = genai.GenerativeModel(model)
    response = gen_model.generate_content(
        prompt,
        generation_config={"temperature": 0, "max_output_tokens": 500},
        request_options={"timeout": timeout},
    )
    return response.text or ""
