# app/crawler/async_page_crawler.py
import asyncio
from typing import AsyncGenerator, Tuple, List
from fastapi.concurrency import run_in_threadpool
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import httpx
from app.constants import HEADERS
from utils import clean_text


class AsyncPageCrawler:
    def __init__(self, base_url: str, timeout: float = 10.0):
        self.base_url = base_url.rstrip("/")
        self.visited = set()
        self.timeout = httpx.Timeout(10.0)

    async def _extract_text(self, html: str) -> str:
        soup = await run_in_threadpool(BeautifulSoup, html, "lxml")
        for tag in soup(["script", "style"]):
            tag.decompose()
        raw = " ".join(soup.stripped_strings)
        text = await run_in_threadpool(clean_text, raw)
        return text

    async def _extract_links(self, html: str, current_url: str) -> List[str]:
        soup = await run_in_threadpool(BeautifulSoup, html, "lxml")
        links = []
        for a in soup.find_all("a", href=True):
            full_url = urljoin(current_url, a["href"]).split("#")[0].rstrip("/")
            if full_url.startswith(self.base_url):
                links.append(full_url)
        return list(dict.fromkeys(links))

    async def fetch(self, url: str, client: httpx.AsyncClient) -> Tuple[str, str]:
        """возвращает (html, текст)"""
        r = await client.get(url, headers=HEADERS)
        r.raise_for_status()
        html = r.text
        text = await self._extract_text(html)
        return html, text

    async def crawl(
        self, start_url: str, max_pages: int = 9999
    ) -> AsyncGenerator[Tuple[str, str], None]:
        """Генератор который возвращает текст и url"""
        async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
            queue: asyncio.Queue[str] = asyncio.Queue()
            await queue.put(start_url.rstrip("/"))

            while not queue.empty() and len(self.visited) < max_pages:
                url = await queue.get()
                if url in self.visited:
                    continue

                try:
                    html, text = await self.fetch(url, client)
                except Exception as e:
                    print(f"[crawl] error fetching {url}: {e}")
                    continue

                self.visited.add(url)
                yield url, text

                try:
                    links = await self._extract_links(html, url)
                    for link in links:
                        if link not in self.visited:
                            await queue.put(link)
                except Exception as e:
                    print(f"[crawl] error extracting links {url}: {e}")
