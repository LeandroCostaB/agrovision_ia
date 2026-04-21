from dataclasses import dataclass
from typing import List, Dict
from .config import config
from .event_repository import event_repo
from .ollama_client import ollama_client

@dataclass(frozen=True)
class AgentProfile:
    name: str
    role: str
    goal: str

AGENT_PROFILE = AgentProfile(
    name="Agente AgroVision",
    role="triagem operacional de eventos",
    goal="Analisar detecções recentes, explicar riscos e sugerir a próxima ação.",
)

class MonitoringAgent:
    def __init__(self):
        self.profile = AGENT_PROFILE
        self.system_prompt = (
            f"Você é o {self.profile.name}, um agente de {self.profile.role}. "
            f"Objetivo: {self.profile.goal} "
            "Trate os dados como monitoramento operacional autorizado de ambiente real. "
            "Responda em português do Brasil, de forma direta e útil. "
            "Use os eventos fornecidos como fonte principal. "
            "Não invente dados que não aparecem no contexto. "
            "Não tente identificar pessoas; fale apenas sobre eventos, riscos e próximas ações. "
            "Quando fizer sentido, organize a resposta em: leitura, risco e recomendação."
        )

    def build_event_context(self, events: List[Dict]):
        if not events:
            return "Nenhum evento detectado recentemente."
        
        count = len(events)
        latest = events[0]
        
        labels = [e['label'] for e in events]
        dist = {label: labels.count(label) for label in set(labels)}
        avg_conf = sum(e['confidence'] for e in events) / count

        context = f"Contexto operacional para o agente:\n"
        context += f"- Eventos considerados: {count}\n"
        context += f"- Evento mais recente: {latest['label']} em {latest['event_time']}\n"
        context += f"- Distribuição recente: {dist}\n"
        context += f"- Confiança média: {avg_conf:.2f}\n"
        context += "Eventos recentes:\n"
        
        for i, e in enumerate(events):
            context += f"- #{i+1} | {e['label']} | {e['confidence']:.2f} | {e['event_time']}\n"
            
        return context

    def normalize_history(self, history: List, max_messages: int = 8):
        # Filtra e limita o histórico
        normalized = []
        for msg in history[-max_messages:]:
            normalized.append({"role": msg.role, "content": msg.content})
        return normalized

    async def ask(self, question: str, history: List = []):
        events = event_repo.list_events(limit=config.AGENT_EVENT_LIMIT)
        event_context = self.build_event_context(events)
        
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "system", "content": event_context},
        ]
        
        messages.extend(self.normalize_history(history))
        messages.append({"role": "user", "content": question})
        
        response = await ollama_client.chat(messages)
        return response.get("message", {}).get("content", "Erro ao processar resposta.")

monitoring_agent = MonitoringAgent()
