from typing import List
from fastapi.concurrency import run_in_threadpool
from sentence_transformers import SentenceTransformer
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.block import Block


class AsyncBlockIndexer:
    def __init__(
        self, session: AsyncSession, model_name: str = "all-MiniLM-L6-v2", max_words: int = 300
    ) -> None:
        self.session = session
        self.model = SentenceTransformer(model_name)
        self.max_words = max_words

    def _split(self, text: str) -> List[str]:
        words = text.split()
        return [
            " ".join(words[i: i + self.max_words]) for i in range(0, len(words), self.max_words)
        ]

    def _embed(self, chunk: str) -> list[float]:
        return self.model.encode(chunk).tolist()

    async def add_text(self, url: str, text: str) -> int:
        chunks = await run_in_threadpool(self._split, text)
        inserted = 0
        for idx, chunk in enumerate(chunks):
            vec = await run_in_threadpool(self._embed, chunk)
            self.session.add(Block(url=url, block_index=idx, text=chunk, embedding=vec))
            inserted += 1
        await self.session.commit()
        return inserted
