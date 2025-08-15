from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from hashlib import md5
from sqlalchemy.dialects.postgresql import insert
from app.models.pages import Page


async def get_similar_blocks(embedding: list[float], session: AsyncSession, top_n: int = 5):
    embedding_str = "[" + ",".join(map(str, embedding)) + "]"
    result = await session.execute(
        text(
            """
            SELECT url, block_index, text
            FROM blocks
            ORDER BY embedding <-> :embedding
            LIMIT :top_k
        """
        ),
        {"embedding": embedding_str, "top_k": top_n},
    )
    return result.fetchall()


async def upsert_page_return_changed(session: AsyncSession, url: str, text: str) -> bool:
    text_hash = md5(text.encode("utf-8")).hexdigest()

    stmt = insert(Page).values(url=url, text=text, hash=text_hash)
    # обновляем ТОЛЬКО если hash реально поменялся
    stmt = stmt.on_conflict_do_update(
        index_elements=[Page.url],
        set_={"text": stmt.excluded.text, "hash": stmt.excluded.hash},
        where=Page.hash != stmt.excluded.hash,
    )

    result = await session.execute(stmt)
    # rowcount > 0 => была вставка или апдейт
    changed = result.rowcount and result.rowcount > 0
    await session.commit()
    return bool(changed)
