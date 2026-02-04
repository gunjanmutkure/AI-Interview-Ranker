# models/llm_client.py

import os
from huggingface_hub import InferenceClient
from openai import OpenAI

class LLMClient:
    """
    HuggingFace client (FREE mode for your project)
    Works with HF Inference API text-generation supported models.
    """

    def __init__(self, api_key: str, model_name: str = "HuggingFaceTB/SmolLM3-3B"):
        if not api_key:
            raise ValueError("HF API key is missing. Set HF_API_KEY in .env")

        self.client = InferenceClient(
            model=model_name,
            token=api_key
        )

    def generate_text(self, prompt: str, max_tokens: int = 300, temperature: float = 0.7) -> str:
        try:
            response = self.client.text_generation(
                prompt,
                max_new_tokens=max_tokens,
                temperature=temperature,
                return_full_text=False
            )

            if isinstance(response, str):
                text = response
            else:
                text = str(response)

            if not text.strip():
                raise ValueError("Empty response from HF model")

            return text.strip()

        except Exception as e:
            raise RuntimeError(f"LLM API error: {str(e)}")


class OpenAILLMClient:
    """
    OpenAI client (paid / quota based)
    """
    def __init__(self, api_key: str = None, model_name: str = "gpt-4o-mini"):
        if api_key is None:
            api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:
            raise ValueError("OpenAI API key is missing. Set OPENAI_API_KEY in .env")

        self.client = OpenAI(api_key=api_key)
        self.model_name = model_name

    def generate_text(self, prompt: str, max_tokens: int = 400, temperature: float = 0.3) -> str:
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "You are an expert interview coach and resume analyzer."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=max_tokens,
                temperature=temperature
            )
            return response.choices[0].message.content.strip()

        except Exception as e:
            raise RuntimeError(f"OpenAI API error: {str(e)}")
import subprocess

class OllamaLLMClient:
    """
    Ollama Local LLM Client (Windows safe – absolute path)
    """
    def __init__(self, model_name: str = "llama3"):
        self.model_name = model_name
        self.ollama_path = r"C:\Users\gunjan mutkure\AppData\Local\Programs\Ollama\ollama.exe"

    def generate_text(
        self,
        prompt: str,
        max_tokens: int = 400,
        temperature: float = 0.3
    ) -> str:
        try:
            result = subprocess.run(
                f'"{self.ollama_path}" run {self.model_name}',
                input=prompt.encode("utf-8", errors="ignore"),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                shell=True
            )

            if result.returncode != 0:
                raise RuntimeError(
                    result.stderr.decode("utf-8", errors="ignore")
                )

            output = result.stdout.decode("utf-8", errors="ignore")
            return output.strip()

        except Exception as e:
            raise RuntimeError(f"Ollama LLM error: {str(e)}")
