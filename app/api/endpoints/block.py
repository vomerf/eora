from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.services.page_crawler import AsyncPageCrawler
from app.utils import upsert_page_return_changed
from app.services.block_indexer import AsyncBlockIndexer
from app.services.llm_client import gigachat_client
from fastapi.concurrency import run_in_threadpool
from app.parser import clean_page

router = APIRouter()


@router.post("/")
async def crawl_site(
    start_url: str = Query(..., description="Стартовый URL (корень сайта)"),
    max_pages: int = Query(50, ge=1, le=500),
    session: AsyncSession = Depends(get_session),
) -> dict[str, str | int]:
    crawler = AsyncPageCrawler(base_url=start_url)
    indexer = AsyncBlockIndexer(session)

    total_pages = 0
    indexed_pages = 0
    indexed_blocks = 0

    async for url, text in crawler.crawl(start_url, max_pages=max_pages):
        total_pages += 1
        changed = await upsert_page_return_changed(session, url, text)
        if not changed:
            continue

        text = await run_in_threadpool(gigachat_client.ask, clean_page(text))
        indexed_pages += 1
        inserted = await indexer.add_text(url, text)
        indexed_blocks += inserted

    return {
        "status": "ok",
        "total_pages_seen": total_pages,
        "pages_indexed": indexed_pages,
        "blocks_indexed": indexed_blocks,
    }
