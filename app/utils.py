import asyncio, httpx, time, random, os, json, hashlib
from pathlib import Path
from typing import Optional

DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36",
    "Accept-Language": "ko,en;q=0.9",
}

class RateLimiter:
    def __init__(self, rps: float = 0.5):
        self.min_interval = 1.0 / max(rps, 0.01)
        self._last = 0.0
    async def wait(self):
        now = time.time()
        diff = now - self._last
        if diff < self.min_interval:
            await asyncio.sleep(self.min_interval - diff + random.random()*0.1)
        self._last = time.time()

class Cache:
    def __init__(self, root: str = ".cache"):
        self.root = Path(root)
        self.root.mkdir(exist_ok=True)
    def _key(self, url: str) -> Path:
        h = hashlib.sha1(url.encode("utf-8")).hexdigest()
        return self.root / f"{h}.json"
    def get(self, url: str) -> Optional[dict]:
        p = self._key(url)
        if p.exists():
            try:
                return json.loads(p.read_text())
            except Exception:
                return None
        return None
    def set(self, url: str, data: dict):
        p = self._key(url)
        p.write_text(json.dumps(data, ensure_ascii=False, indent=2))

async def fetch_text(url: str, client: httpx.AsyncClient, limiter: RateLimiter, use_cache=True) -> str:
    cache = Cache()
    if use_cache:
        cached = cache.get(url)
        if cached and "text" in cached:
            return cached["text"]
    await limiter.wait()
    r = await client.get(url, headers=DEFAULT_HEADERS, timeout=30.0)
    r.raise_for_status()
    text = r.text
    if use_cache:
        cache.set(url, {"text": text})
    return text
