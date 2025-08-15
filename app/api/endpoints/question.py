from fastapi import APIRouter, Depends

from sqlalchemy.ext.asyncio import AsyncSession
from app.services.block_indexer import AsyncBlockIndexer
from app.core.database import get_session
from app.schemas.client_query import QueryRequest
from fastapi.concurrency import run_in_threadpool
from app.utils import get_similar_blocks
from app.parser import build_answer_prompt
from app.services.llm_client import gigachat_client

router = APIRouter()


@router.post("/")
async def create_answer(
    req: QueryRequest, session: AsyncSession = Depends(get_session)
) -> dict[str, str | list[str]]:

    q_emb = await run_in_threadpool(AsyncBlockIndexer(session)._embed, req.question)
    blocks = await get_similar_blocks(q_emb, session, req.top_n)

    if not blocks:
        return {"answer": "Информация по вашему вопросу не найдена.", "sources": []}

    context = "\n\n".join([f"[{i + 1}] {b.text}" for i, b in enumerate(blocks)])
    sources = [f"[{i + 1}] {b.url}" for i, b in enumerate(blocks)]
    answer = await run_in_threadpool(
        gigachat_client.ask, build_answer_prompt(context, req.question, sources)
    )
    if answer.strip() == '<NO_ANSWER>':
        return {"answer": "К сожалению такой информации нет", "sources": []}

    return {"answer": answer, "sources": sources}
