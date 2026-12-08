#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""aisub — AI 订阅跨区比价器

同一份官方订阅，不同地区 Store 的价格最多能差 60%。
aisub 把各地区价格拉到一张表里，按人民币排好序，直接告诉你哪里最便宜。

用法:
    python aisub.py services                列出支持的服务
    python aisub.py list claude-pro         列出各地区价格（按 CNY 升序）
    python aisub.py list claude-pro --top 10
    python aisub.py best claude-pro         只看最低价地区
    python aisub.py vs claude-pro --base US 与基准地区对比
    python aisub.py rate USD                查看内置汇率

数据文件: data/prices.json（可手工更新，见 README）
"""

import argparse
import json
import sys
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent / "data" / "prices.json"


def load_data():
    if not DATA_FILE.exists():
        sys.exit(f"[错误] 找不到数据文件: {DATA_FILE}")
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def fmt(cny):
    return f"CN¥{cny:,.2f}"


def get_service(data, key):
    services = data["services"]
    if key not in services:
        sys.exit(f"[错误] 未知服务: {key}\n可用: {', '.join(services)}")
    return services[key]


def cmd_services(data):
    meta = data["meta"]
    print(f"数据快照: {meta['updated']}   汇率日期: {meta['rates_date']}")
    print(f"来源: {meta['source']}\n")
    print(f"{'服务键':<18}{'名称':<14}{'厂商':<12}{'周期':<10}地区数")
    print("-" * 66)
    for key, svc in data["services"].items():
        print(f"{key:<18}{svc['name']:<14}{svc['vendor']:<12}{svc['period']:<10}{len(svc['regions'])}")


def cmd_list(data, service, top=None, as_json=False):
    svc = get_service(data, service)
    rows = sorted(svc["regions"], key=lambda r: r["cny"])
    if top:
        rows = rows[:top]
    if as_json:
        print(json.dumps({"service": service, "rows": rows}, ensure_ascii=False, indent=2))
        return

    base = next((r for r in svc["regions"] if r["code"] == "US"), None)
    print(f"{svc['name']}（{svc['vendor']}，{svc['period']}）— 按人民币升序")
    print(f"数据: {data['meta']['updated']} / {data['meta']['source']}\n")
    print(f"{'#':<4}{'地区':<12}{'代码':<6}{'本地价':<16}{'折合 CNY':>12}{'对比美区':>10}")
    print("-" * 62)
    for i, r in enumerate(rows, 1):
        diff = ""
        if base and base["cny"]:
            pct = (r["cny"] / base["cny"] - 1) * 100
            diff = f"{pct:+.0f}%"
        print(f"{i:<4}{r['name_zh']:<12}{r['code']:<6}{r['local']:<16}{fmt(r['cny']):>12}{diff:>10}")


def cmd_best(data, service):
    svc = get_service(data, service)
    rows = sorted(svc["regions"], key=lambda r: r["cny"])
    base = next((r for r in svc["regions"] if r["code"] == "US"), None)
    best = rows[0]
    print(f"{svc['name']} 最低价地区: {best['name_zh']}（{best['code']}）")
    print(f"  本地价 {best['local']} ≈ {fmt(best['cny'])} / {svc['period']}")
    if base and base["cny"]:
        save = base["cny"] - best["cny"]
        print(f"  对比美区 {fmt(base['cny'])}: 省 {fmt(save)}（{(1 - best['cny'] / base['cny']) * 100:.0f}%）")
    print("\n前 5 名:")
    for i, r in enumerate(rows[:5], 1):
        print(f"  {i}. {r['name_zh']:<10}{r['local']:<14}{fmt(r['cny'])}")


def cmd_vs(data, service, base_code):
    svc = get_service(data, service)
    base = next((r for r in svc["regions"] if r["code"] == base_code.upper()), None)
    if not base:
        sys.exit(f"[错误] 找不到地区代码: {base_code}")
    print(f"以 {base['name_zh']}（{fmt(base['cny'])}）为基准\n")
    rows = sorted(svc["regions"], key=lambda r: r["cny"])
    print(f"{'地区':<12}{'代码':<6}{'折合 CNY':>12}{'差额':>12}{'比例':>9}")
    print("-" * 51)
    for r in rows:
        d = r["cny"] - base["cny"]
        pct = (r["cny"] / base["cny"] - 1) * 100
        mark = "  ← 基准" if r["code"] == base["code"] else ""
        print(f"{r['name_zh']:<12}{r['code']:<6}{fmt(r['cny']):>12}{d:>+12,.2f}{pct:>+8.0f}%{mark}")


def cmd_rate(data, currency=None):
    rates = data["rates"]
    if currency:
        cur = currency.upper()
        if cur not in rates:
            sys.exit(f"[错误] 无此汇率: {cur}（共 {len(rates)} 种）")
        print(f"1 {cur} ≈ CN¥{rates[cur]}   （{data['meta']['rates_date']}）")
    else:
        print(f"汇率快照 {data['meta']['rates_date']}")
        for cur, v in sorted(rates.items()):
            print(f"  1 {cur:<5} ≈ CN¥{v}")


def main():
    parser = argparse.ArgumentParser(
        prog="aisub",
        description="AI 订阅跨区比价器 — 同一份订阅，不同地区价格差多少？",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="示例:\n  python aisub.py list claude-pro --top 10\n  python aisub.py best claude-pro\n  python aisub.py vs claude-pro --base US",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("services", help="列出支持的服务")
    sub.add_parser("rate", help="查看内置汇率").add_argument("currency", nargs="?", help="指定币种，如 USD")

    p_list = sub.add_parser("list", help="列出各地区价格")
    p_list.add_argument("service", help="服务键，如 claude-pro")
    p_list.add_argument("--top", type=int, help="只显示前 N 个")
    p_list.add_argument("--json", action="store_true", help="输出 JSON")

    p_best = sub.add_parser("best", help="只看最低价")
    p_best.add_argument("service")

    p_vs = sub.add_parser("vs", help="与基准地区对比")
    p_vs.add_argument("service")
    p_vs.add_argument("--base", default="US", help="基准地区代码，默认 US")

    args = parser.parse_args()
    data = load_data()

    if args.cmd == "services":
        cmd_services(data)
    elif args.cmd == "list":
        cmd_list(data, args.service, top=args.top, as_json=args.json)
    elif args.cmd == "best":
        cmd_best(data, args.service)
    elif args.cmd == "vs":
        cmd_vs(data, args.service, args.base)
    elif args.cmd == "rate":
        cmd_rate(data, args.currency)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
