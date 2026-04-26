#!/usr/bin/env python3
import argparse
import json
import os
from pathlib import Path
import sys
import urllib.error
import urllib.request


def load_workspace_env():
    env_file = Path(__file__).resolve().parents[1] / ".offo.env"
    if not env_file.exists():
        return

    for line in env_file.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


def request(method, path, payload=None):
    load_workspace_env()
    base_url = os.environ.get("OFFO_PLATFORM_BASE_URL", "").rstrip("/")
    token = os.environ.get("OFFO_OPENCLAW_SERVICE_TOKEN", "")
    if not base_url or not token:
        raise SystemExit("OFFO_PLATFORM_BASE_URL and OFFO_OPENCLAW_SERVICE_TOKEN must be set")

    body = None
    headers = {"Authorization": f"Bearer {token}"}
    if payload is not None:
        body = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(f"{base_url}{path}", data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            sys.stdout.write(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        sys.stderr.write(error.read().decode("utf-8"))
        raise SystemExit(error.code)


def main():
    parser = argparse.ArgumentParser(description="Call Offo platform OpenClaw endpoints")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("missing-data")

    query = subparsers.add_parser("query")
    query.add_argument("--question", required=True)
    query.add_argument("--intent", required=True, choices=["search_skus", "count_skus", "categories_for_keyword"])
    query.add_argument("--keyword", required=True)

    subparsers.add_parser("oms-guru-tools")

    oms_guru = subparsers.add_parser("oms-guru")
    oms_guru.add_argument("--operation", required=True)
    oms_guru.add_argument("--params-json", default="{}")

    action_figures = subparsers.add_parser("action-figures")
    action_figures.add_argument("--mode", required=True, choices=["analyze", "generate-order"])
    action_figures.add_argument("--warehouse-id", type=int)
    action_figures.add_argument("--sales-days", type=int)
    action_figures.add_argument("--days-of-cover", type=int)
    action_figures.add_argument("--min-recommended-qty", type=int)
    action_figures.add_argument("--limit", type=int)
    action_figures.add_argument("--max-invoice-pages-per-window", type=int)
    action_figures.add_argument("--output")

    category_order = subparsers.add_parser("category-order")
    category_order.add_argument("--mode", required=True, choices=["analyze", "generate-order"])
    category_order.add_argument("--category", required=True)
    category_order.add_argument("--category-aliases", help="Comma-separated category aliases, for example 'Small Figures,Big Figures'.")
    category_order.add_argument("--title-keywords", help="Comma-separated title/name keywords for category matching.")
    category_order.add_argument("--sku-code-keywords", help="Comma-separated SKU-code fragments for category matching.")
    category_order.add_argument("--warehouse-id", type=int)
    category_order.add_argument("--sales-days", type=int)
    category_order.add_argument("--days-of-cover", type=int)
    category_order.add_argument("--min-recommended-qty", type=int)
    category_order.add_argument("--limit", type=int)
    category_order.add_argument("--max-invoice-pages-per-window", type=int)
    category_order.add_argument("--output")

    po_feedback = subparsers.add_parser("po-feedback")
    po_feedback.add_argument("--run-id", required=True)
    po_feedback.add_argument("--action", required=True, choices=["update", "remove", "add"])
    po_feedback.add_argument("--sku-code", required=True)
    po_feedback.add_argument("--quantity", type=int)

    po_generate = subparsers.add_parser("po-generate-run")
    po_generate.add_argument("--run-id", required=True)
    po_generate.add_argument("--output")

    args = parser.parse_args()
    if args.command == "missing-data":
        request("GET", "/openclaw/missing-data")
        return

    if args.command == "oms-guru-tools":
        request("GET", "/openclaw/oms-guru/tools")
        return

    if args.command == "oms-guru":
        request(
            "POST",
            "/openclaw/oms-guru",
            {"operation": args.operation, "params": json.loads(args.params_json)},
        )
        return

    if args.command == "action-figures":
        payload = compact(
            {
                "warehouseId": args.warehouse_id,
                "salesDays": args.sales_days,
                "daysOfCover": args.days_of_cover,
                "minRecommendedQty": args.min_recommended_qty,
                "limit": args.limit,
                "maxInvoicePagesPerWindow": args.max_invoice_pages_per_window,
                "outputPath": args.output,
            }
        )
        path = "/openclaw/purchase-orders/action-figures/analyze"
        if args.mode == "generate-order":
            path = "/openclaw/purchase-orders/action-figures/generate"
        request("POST", path, payload)
        return

    if args.command == "category-order":
        payload = compact(
            {
                "category": args.category,
                "categoryAliases": csv_list(args.category_aliases),
                "titleKeywords": csv_list(args.title_keywords),
                "skuCodeKeywords": csv_list(args.sku_code_keywords),
                "warehouseId": args.warehouse_id,
                "salesDays": args.sales_days,
                "daysOfCover": args.days_of_cover,
                "minRecommendedQty": args.min_recommended_qty,
                "limit": args.limit,
                "maxInvoicePagesPerWindow": args.max_invoice_pages_per_window,
                "outputPath": args.output,
            }
        )
        path = "/openclaw/purchase-orders/category/analyze"
        if args.mode == "generate-order":
            path = "/openclaw/purchase-orders/category/generate"
        request("POST", path, payload)
        return

    if args.command == "po-feedback":
        payload = compact({"runId": args.run_id, "action": args.action, "skuCode": args.sku_code, "quantity": args.quantity})
        request("POST", "/openclaw/purchase-orders/runs/feedback", payload)
        return

    if args.command == "po-generate-run":
        request("POST", "/openclaw/purchase-orders/runs/generate", compact({"runId": args.run_id, "outputPath": args.output}))
        return

    request(
        "POST",
        "/openclaw/query",
        {"question": args.question, "intent": args.intent, "keyword": args.keyword},
    )


def compact(payload):
    return {key: value for key, value in payload.items() if value is not None}


def csv_list(value):
    if not value:
        return None
    return [part.strip() for part in value.split(",") if part.strip()]


if __name__ == "__main__":
    main()
