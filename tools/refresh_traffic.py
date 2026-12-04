#!/usr/bin/env python3
"""刷新 data/traffic.json：从每日监控采集结果提取各站真人流量。

数据来源：~/workspace/monitoring/report-latest.json（GitHub 与 Cloudflare 每日监控
日报的同一套采集，Cloudflare Web Analytics / RUM，siteTag 口径，已排除机器人）。
口径提醒：by_date 与 total 都为空 = 暂无数据（可能延迟），不是 0，不要当 0 展示。

用法：python3 tools/refresh_traffic.py [采集JSON路径]
"""
import json
import sys
from pathlib import Path

SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "workspace/monitoring/report-latest.json"
OUT = Path(__file__).resolve().parent.parent / "data" / "traffic.json"


def row_pv_visits(row):
    if not row:
        return None, None
    if isinstance(row, list):
        row = row[0] if row else {}
    pv = row.get("count")
    visits = (row.get("sum") or {}).get("visits")
    return pv, visits


def main():
    d = json.loads(SRC.read_text())
    wa = d.get("cloudflare", {}).get("web_analytics", [])
    sites = {}
    tot_pv = tot_visits = 0
    for r in wa:
        host = r.get("host", "")
        slug = host.replace(".pages.dev", "")
        pv, visits = row_pv_visits(r.get("total"))
        has = pv is not None
        sites[slug] = {"pv": pv, "visits": visits, "has_data": has}
        if has:
            tot_pv += pv or 0
            tot_visits += visits or 0
    out = {
        "updated_from": str(SRC),
        "window": {"since": d.get("since"), "until": d.get("until")},
        "source": "Cloudflare Web Analytics (RUM, siteTag 口径, 已排除机器人)",
        "totals": {"pv": tot_pv, "visits": tot_visits},
        "sites": sites,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print(f"traffic.json 已更新：{len(sites)} 个站点，合计 {tot_pv} 浏览 / {tot_visits} 访问")


if __name__ == "__main__":
    main()
