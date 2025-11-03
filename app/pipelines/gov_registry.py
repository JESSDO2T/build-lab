# 기업 레지스트리(공공데이터포털 API 등) 연계 예시
# 실제 사용 시 data.go.kr에서 제공하는 기업/사업자 등록정보 API 스펙에 맞게 엔드포인트/파라미터를 교체하세요.
import os, httpx, asyncio

DATA_GO_KR_KEY = os.getenv("DATA_GO_KR_KEY","")

async def lookup_company(legal_name: str):
    if not DATA_GO_KR_KEY:
        return {}
    # TODO: 실제 API 엔드포인트 적용
    url = "https://api.example.gov/company/search"
    params = {"serviceKey": DATA_GO_KR_KEY, "q": legal_name}
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.get(url, params=params)
        r.raise_for_status()
        return r.json()
