import asyncio, httpx, re
from bs4 import BeautifulSoup
from ..utils import fetch_text, RateLimiter, DEFAULT_HEADERS
from ..models import Patent

SEARCH_URL = "https://patents.google.com/"
# 예: q=grouting+E02D&country=KR&language=KO&num=100

def parse_results(html: str):
    soup = BeautifulSoup(html, "lxml")
    items = []
    # 특허 검색 결과 페이지 구조가 수시로 바뀌므로 여러 셀렉터를 시도
    for row in soup.select("tr"):
        pub = row.select_one("[itemprop='publicationNumber']")
        ttl = row.select_one("[itemprop='title']")
        asg = row.select_one("[itemprop='assigneeOriginal']")
        ipc = row.select_one(".result-title-style + td")  # fallback: 근처 셀
        if pub and ttl:
            items.append({
                "publicationNumber": pub.get_text(strip=True),
                "title": ttl.get_text(strip=True),
                "assignee": asg.get_text(strip=True) if asg else "",
                "ipc": ipc.get_text(strip=True) if ipc else "",
            })
    # 대안 셀렉터
    if not items:
        for card in soup.select("search-result-item, section.search-results *"):
            pub = card.select_one("[itemprop='publicationNumber']")
            ttl = card.select_one("[itemprop='title']")
            asg = card.select_one("[itemprop='assigneeOriginal']")
            if pub and ttl:
                items.append({
                    "publicationNumber": pub.get_text(strip=True),
                    "title": ttl.get_text(strip=True),
                    "assignee": asg.get_text(strip=True) if asg else "",
                    "ipc": "",
                })
    return items

async def search(query: str, country="KR", language="KO", num=100):
    params = {
        "q": query,
        "country": country,
        "language": language,
        "num": str(num),
    }
    q = "&".join(f"{k}={httpx.QueryParams({k:v}).get(k)}" for k,v in params.items())
    url = f"{SEARCH_URL}?{q}"
    async with httpx.AsyncClient(headers=DEFAULT_HEADERS, follow_redirects=True) as client:
        text = await fetch_text(url, client, RateLimiter(rps=0.2))
    return parse_results(text)

def to_patent_rows(items, contractor_uid_resolver):
    rows = []
    for it in items:
        assignee = it.get("assignee","").strip()
        uid = contractor_uid_resolver(assignee) if assignee else ""
        rows.append(Patent(
            contractor_uid=uid,
            patent_no=it.get("publicationNumber",""),
            title=it.get("title",""),
            ipc=it.get("ipc",""),
            assignee_raw=assignee,
            source="GooglePatents"
        ).model_dump())
    return rows
