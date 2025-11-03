# Contractor Scanner (Starter Kit)

이 스타터 킷은 **설계도 메타 → 시공법 후보 → 특허/시공사 매칭**을 위해
`시공사 UID 중심 스키마`에 맞춰 **특허DB(KIPRIS/Google Patents), KISCON(건설산업지식정보시스템), 기업 레지스트리**를
크롤링/수집하는 예제 코드입니다.

> ⚠️ 반.드.시 각 사이트의 **약관/robots.txt/API 정책**을 준수하세요. 로그인/캡차가 있는 서비스(KISCON 등)는
> 공식 내보내기/오픈API 사용을 권장합니다. 본 코드는 교육 및 내부 PoC 목적의 예시입니다.

## 구조
```
contractor_scanner_starter/
 ├─ app/
 │   ├─ models.py            # 스키마(Pydantic) + UID/정규화
 │   ├─ utils.py             # HTTP 클라이언트/레이트리밋/캐시
 │   ├─ matching.py          # IPC/키워드 → 방법(Method) 매칭
 │   ├─ pipelines/
 │   │   ├─ google_patents.py# Google Patents 스크레이퍼
 │   │   ├─ kipris_api.py    # KIPRIS OpenAPI 호출(키 필요)
 │   │   ├─ kiscon.py        # KISCON: 수동 내보내기/헤드리스 예시
 │   │   └─ gov_registry.py  # 기업 레지스트리(공공데이터포털 등)
 │   └─ run_scan.py          # 엔드-투-엔드 실행 엔트리포인트
 ├─ config.yaml              # 키워드/IPC-방법 매핑/검색 윈도
 ├─ requirements.txt
 ├─ .env.example
 └─ out/                     # CSV 결과 저장 폴더
```

## 빠른 시작
1) Python 3.10+ 환경 준비, 의존성 설치
```
pip install -r requirements.txt
```
2) `.env` 파일 생성 (API 키 입력)
3) 설정 수정: `config.yaml`
4) 실행
```
python -m app.run_scan --source google_patents kipris gov_registry kiscon --qdf_days 3650
```

## 결과물
- `out/contractors.csv` … 시공사 마스터(UID 중심)
- `out/company_alias.csv` … 엔터티 분해/동의어
- `out/patents.csv` … 특허(출원/권리자, IPC, 제목)
- `out/licenses.csv` … KISCON 라이선스/업종
- `out/method_capability.csv` … 방법×회사 역량(근거 포함)

## 주의
- 사이트 구조 변경/차단에 대비하여 `utils.py`의 헤더/백오프/캐시를 조정하세요.
- KISCON은 로그인/세션이 필요할 수 있습니다. 공식 **엑셀 내보내기**를 활용해
  `pipelines/kiscon.py`의 `ingest_export()`로 적재하는 방식을 추천합니다.
