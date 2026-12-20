"""Model clients. The key and the model name come from the environment, never from the code."""
import os
import time

DEFAULT_MODEL = "gemini-3.6-flash"  # override with LLM_MODEL
RETRY_CODES = {429, 500, 502, 503, 504}


def model_name():
    return os.environ.get("LLM_MODEL") or DEFAULT_MODEL


class GeminiClient:
    def __init__(self, api_key=None, model=None, max_tries=5, timeout_seconds=45):
        api_key = api_key or os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("No Gemini key found. Set the GEMINI_API_KEY environment variable.")
        from google import genai
        from google.genai import types

        self._client = genai.Client(
            api_key=api_key, http_options=types.HttpOptions(timeout=int(timeout_seconds * 1000))
        )
        self.model = model or model_name()
        self.max_tries = max_tries

    def answer(self, prompt):
        from google.genai import errors, types

        level = (os.environ.get("LLM_THINKING") or "LOW").upper()
        use_thinking = level != "OFF"
        for attempt in range(1, self.max_tries + 1):
            config = types.GenerateContentConfig(
                temperature=0.0,
                **({"thinking_config": types.ThinkingConfig(thinking_level=level)} if use_thinking else {}),
            )
            try:
                response = self._client.models.generate_content(model=self.model, contents=prompt, config=config)
                pause = float(os.environ.get("LLM_DELAY") or 0)  # spacing between calls, to stay under rate limits
                if pause:
                    time.sleep(pause)
                return (response.text or "").strip()
            except errors.APIError as e:
                if use_thinking and e.code == 400 and "thinking" in str(e).lower():
                    use_thinking = False
                    continue
                if e.code not in RETRY_CODES or attempt == self.max_tries:
                    raise
                time.sleep(20 * attempt if e.code == 429 else 2**attempt)


class FakeClient:
    """Returns canned answers by substring of the prompt, so tests run offline."""

    def __init__(self, answers, default="", model="fake"):
        self.answers = answers
        self.default = default
        self.model = model
        self.calls = []

    def answer(self, prompt):
        self.calls.append(prompt)
        for key, value in self.answers.items():
            if key in prompt:
                return value
        return self.default
