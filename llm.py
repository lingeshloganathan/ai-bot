import os
import requests
from typing import Optional, List
from langchain_core.language_models.llms import LLM
from requests.exceptions import HTTPError
from dotenv import load_dotenv
load_dotenv()
import time


class OpenRouterLLM(LLM):
    model: str = "mistralai/mistral-7b-instruct:free"

    @property
    def _llm_type(self) -> str:
        return "openrouter"

    def _call(self, prompt: str, stop=None) -> str:
        try:
            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {os.getenv('OPENROUTER_API_KEY')}",
                    "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "messages": [
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": prompt},
                ],
            },
            timeout=30
        )

            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"]

        except HTTPError as e:
            if e.response.status_code == 429:
                return (
                    "⚠️ I’m getting too many requests right now.\n\n"
                    "Please wait a moment and try again."
                )
                raise