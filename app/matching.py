# IPC/키워드 → 방법(method) 매칭 로직 (간단 규칙 기반 예시)
from typing import List, Dict
import re

IPC_TO_METHOD = {
    "E21D": "BOX_JACK",
    "E02D": "JET_GROUT",  # 그라운드 계열
}

KEYWORDS = {
    "Box Jacking": "BOX_JACK",
    "guide H-beam": "BOX_JACK",
    "jet grouting": "JET_GROUT",
    "permeation": "PERM_GROUT",
    "compaction": "COMP_GROUT",
    "wellpoint": "WELLPOINT",
}

def pick_methods(title: str, ipc: str) -> List[str]:
    out = set()
    for k, m in KEYWORDS.items():
        if k.lower() in (title or "").lower():
            out.add(m)
    for code, m in IPC_TO_METHOD.items():
        if code in (ipc or ""):
            out.add(m)
    return list(out)
