
"""
Gemini Client
PromptLab AI - Prompt Debugger
"""

from dataclasses import dataclass
from typing import Optional

from google import genai
from google.genai import types


# Current Gemini model
MODEL_NAME = "gemini-3.8-flash"


# Improvement styles
STYLE_INSTRUCTIONS = {
    "Professional": (
        "Rewrite the prompt in a professional and clear tone."
    ),
    "Detailed": (
        "Rewrite the prompt with detailed instructions and context."
    ),
    "Creative": (
        "Rewrite the prompt creatively while maintaining clarity."
    ),
    "Simple": (
        "Rewrite the prompt using simple and easy-to-understand language."
    ),
    "Concise": (
        "Rewrite the prompt in a short, direct and effective way."
    ),
    "Academic": (
        "Rewrite the prompt in a formal academic style."
    ),
}


@dataclass
class GeminiResponse:
    ok: bool
    text: str = ""
    error: Optional[str] = None


class GeminiClient:

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        self.client = None
        self.is_ready = False
        self.init_error = None

        if not api_key:
            self.init_error = (
                "Gemini API key is missing. "
                "Configure it in the Admin Panel."
            )
            return

        try:
            self.client = genai.Client(api_key=api_key)
            self.is_ready = True

        except Exception as error:
            self.init_error = (
                f"Gemini client initialization failed: {error}"
            )

    def generate(self, prompt: str) -> GeminiResponse:
        """Generate a response from Gemini."""

        client = self.client
        if not self.is_ready or client is None:
            return GeminiResponse(
                ok=False,
                error=self.init_error
            )

        if not prompt or not prompt.strip():
            return GeminiResponse(
                ok=False,
                error="Prompt cannot be empty."
            )

        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.7,
                    max_output_tokens=2048,
                ),
            )

            result = response.text

            if not result:
                return GeminiResponse(
                    ok=False,
                    error="Gemini returned an empty response."
                )

            return GeminiResponse(
                ok=True,
                text=result.strip()
            )

        except Exception as error:
            return GeminiResponse(
                ok=False,
                error=f"Gemini API error: {error}"
            )

    def improve_prompt(
        self,
        prompt: str,
        style: str = "Professional"
    ) -> GeminiResponse:
        """Improve a user's prompt using the selected style."""

        instruction = STYLE_INSTRUCTIONS.get(
            style,
            STYLE_INSTRUCTIONS["Professional"]
        )

        improvement_prompt = f"""
You are an expert AI prompt engineer.

Your task is to improve the user's prompt.

Instructions:
{instruction}

Requirements:
1. Preserve the original intention.
2. Improve clarity and specificity.
3. Add useful context where appropriate.
4. Make instructions easy to understand.
5. Return only the improved prompt.

Original prompt:
{prompt}

Improved prompt:
"""

        return self.generate(improvement_prompt)

    def chat(
        self,
        message: str,
        history: Optional[list] = None
    ) -> GeminiResponse:
        """Chat with Gemini using previous conversation history."""

        conversation = (
            "You are PromptLab AI, a helpful AI prompt engineering "
            "assistant. Help users write, understand and improve "
            "their prompts.\n\n"
        )

        if history:
            for turn in history:
                role = turn.get("role", "user")
                content = turn.get("content", "")

                if role == "assistant":
                    conversation += f"Assistant: {content}\n"
                else:
                    conversation += f"User: {content}\n"

        conversation += f"\nUser: {message}\nAssistant:"

        return self.generate(conversation)
