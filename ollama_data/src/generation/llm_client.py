"""Wrapper cho Ollama Client."""

import ollama

from src.config import settings
from src.generation.prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE


class OllamaClient:
    """Gọi mô hình LLM cục bộ qua Ollama."""

    def __init__(
        self,
        host: str = settings.ollama_host,
        model_name: str = settings.model_name,
        temperature: float = settings.llm_temperature,
        num_ctx: int = settings.llm_num_ctx,
    ):
        self.host = host
        self.model_name = model_name
        self.temperature = temperature
        self.num_ctx = num_ctx
        self.client = ollama.Client(host=self.host)

    def generate_irac(self, query: str, context: str) -> str:
        user_prompt = USER_PROMPT_TEMPLATE.format(context=context, query=query)
        response = self.client.chat(
            model=self.model_name,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            options={
                "temperature": self.temperature,
                "num_ctx": self.num_ctx,
            },
        )
        return response["message"]["content"]
