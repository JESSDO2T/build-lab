# KIPRIS OpenAPI 예시 (키 필요)
# 참고: KIPRIS Plus / Patents Utility Service 등
import os, httpx, asyncio
from ..models import Patent
from ..utils import RateLimiter

KIPRIS_APP_ID = os.getenv("KIPRIS_APP_ID", "")
KIPRIS_APP_KEY = os.getenv("KIPRIS_APP_KEY", "")

# 엔드포인트는 KIPRIS Plus 문서를 기준으로 조정하세요.
BASE = "http://plus.kipris.or.kr/openapi/rest/patUtiSvc"
EP = "/getUtiPatList"  # 예시: 검색 리스트

async def search_kipris(keyword: str, rows=50, start=1):
    if not (KIPRIS_APP_ID and KIPRIS_APP_KEY):
        return []
    params = {
        "applicationId": KIPRIS_APP_ID,
        "accessKey": KIPRIS_APP_KEY,
        "searchWord": keyword,
        "numOfRows": str(rows),
        "pageNo": str(start),
    }
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.get(BASE+EP, params=params)
        r.raise_for_status()
        # XML 응답 → dict 변환 필요 (xmltodict 권장)
        return [r.text]
