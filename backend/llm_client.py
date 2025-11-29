
import os
from typing import List
import google.generativeai as genai



class GeminiClient:
    def __init__(self, model_name: str = "gemini-2.5-flash"):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError(
                 "GEMINI_API_KEY is not set. Please export it in your shell before running the app."
            )
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model_name)

    def generate(self, parts: List[str], temperature: float = 0.3) -> str:
        try:
            response = self.model.generate_content(parts, generation_config={
                "temperature": temperature,
            })
            return response.text.strip()
        except Exception as e:
            # Return a safe, visible error string the UI can show
            return f"[LLM ERROR] {e}"
