import asyncio, argparse, csv, os, yaml
from pathlib import Path
from .models import make_contractor_uid, Contractor, CompanyAlias, Patent
from .pipelines import google_patents
from .pipelines.kipris_api import search_kipris
from .pipelines.gov_registry import lookup_company
from .matching import pick_methods

OUT = Path("out")
OUT.mkdir(exist_ok=True)

def ensure_csv(path: Path, header: list):
    if not path.exists():
        with path.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(header)

def contractor_uid_resolver(legal_name: str) -> str:
    if not legal_name:
        return ""
    return make_contractor_uid(legal_name, country="KR")

async def run_google_patents(cfg):
    q = cfg.get("google_patents_query", "grouting E02D site:KR")
    items = await google_patents.search(q, country=cfg.get("country","KR"), language="KO", num=100)
    rows = google_patents.to_patent_rows(items, contractor_uid_resolver)
    # write patents.csv
    p = OUT / "patents.csv"
    ensure_csv(p, ["contractor_uid","patent_no","title","ipc","filing_date","grant_date","assignee_raw","source"])
    with p.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["contractor_uid","patent_no","title","ipc","filing_date","grant_date","assignee_raw","source"])
        for r in rows:
            w.writerow(r)
    # write contractors.csv (assignees only, minimal)
    c = OUT / "contractors.csv"
    ensure_csv(c, ["contractor_uid","legal_name","country","status"])
    with c.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["contractor_uid","legal_name","country","status"])
        for it in items:
            assignee = (it.get("assignee") or "").strip()
            if assignee:
                w.writerow({
                    "contractor_uid": contractor_uid_resolver(assignee),
                    "legal_name": assignee,
                    "country": cfg.get("country","KR"),
                    "status": "active",
                })

async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", nargs="+", default=["google_patents"])
    ap.add_argument("--config", default="config.yaml")
    ap.add_argument("--qdf_days", type=int, default=3650)
    args = ap.parse_args()

    cfg = {}
    if os.path.exists(args.config):
        cfg = yaml.safe_load(open(args.config, "r", encoding="utf-8")) or {}

    if "google_patents" in args.source:
        await run_google_patents(cfg)

    # 확장: kipris, gov_registry, kiscon … (키/로그인 필요)
    # if "kipris" in args.source:
    #     res = await search_kipris("그라우팅")
    # if "gov_registry" in args.source:
    #     js = await lookup_company("DL E&C")

if __name__ == "__main__":
    asyncio.run(main())
