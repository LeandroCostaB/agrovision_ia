import httpx
import json
from .config import config

class OllamaClient:
    def __init__(self):
        self.url = config.OLLAMA_URL
        self.model = config.OLLAMA_MODEL
        self.timeout = config.OLLAMA_TIMEOUT
        self.keep_alive = config.OLLAMA_KEEP_ALIVE

    async def chat(self, messages):
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "keep_alive": self.keep_alive
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(self.url, json=payload)
                response.raise_for_status()
                return response.json()
            except Exception as e:
                print(f"Erro ao falar com Ollama: {e}")
                return {"message": {"content": f"Desculpe, ocorreu um erro na comunicação com o agente de IA: {e}"}}

    async def get_tags(self):
        tags_url = self.url.replace("/api/chat", "/api/tags")
        async with httpx.AsyncClient(timeout=10) as client:
            try:
                response = await client.get(tags_url)
                return response.json()
            except:
                return {"models": []}

ollama_client = OllamaClient()
