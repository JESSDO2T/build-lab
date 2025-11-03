# KISCON(건설산업지식정보시스템) 수집 경로
# 1) 공식 내보내기(엑셀) → ingest_export(path)
# 2) (권장X) 헤드리스 브라우징으로 검색 결과 스냅샷 후 파싱
import pandas as pd

def ingest_export(path: str):
    """
    KISCON에서 업종/지역 필터링 후 엑셀로 내보낸 파일을 적재.
    필요한 컬럼(회사명, 업종, 면허번호, 상태 등)만 선택/정규화하여 반환.
    """
    df = pd.read_excel(path)
    # TODO: 컬럼명 매핑
    # 예시:
    # df.rename(columns={"회사명":"legal_name","업종":"license_type","면허번호":"license_no"}, inplace=True)
    return df[[]]  # 스키마에 맞춰 가공
