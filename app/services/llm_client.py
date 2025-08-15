from gigachat import GigaChat
from app.core.config import settings


class GigaChatClient:
    def __init__(self):
        self.client = GigaChat(credentials=settings.GIGA_CHAT_TOKEN, verify_ssl_certs=False)

    def ask(self, prompt: str) -> str:
        response = self.client.chat(prompt)
        return response.choices[0].message.content.strip()


gigachat_client = GigaChatClient()
