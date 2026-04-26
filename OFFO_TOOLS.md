# Offo API Tools

Use the Offo helper for catalog questions and missing-data checks.

Environment is configured in the OpenClaw sandbox:

- `OFFO_PLATFORM_BASE_URL`
- `OFFO_OPENCLAW_SERVICE_TOKEN`

If sandbox environment variables are not present, `tools/offo_api.py` also reads `/workspace/.offo.env`.

Examples:

```bash
python3 tools/offo_api.py missing-data
python3 tools/offo_api.py query --intent count_skus --keyword "One Piece" --question "How many SKUs do we have for One Piece?"
python3 tools/offo_api.py query --intent categories_for_keyword --keyword "One Piece" --question "What product categories exist for One Piece?"
python3 tools/offo_api.py query --intent search_skus --keyword "One Piece" --question "Show One Piece SKUs"
python3 tools/offo_api.py oms-guru-tools
python3 tools/offo_api.py oms-guru --operation listWarehouses --params-json '{}'
python3 tools/offo_api.py oms-guru --operation listStock --params-json '{"warehouse_id":1,"last_id":0}'
python3 tools/offo_api.py action-figures --mode analyze --sales-days 30 --days-of-cover 60 --limit 30
python3 tools/offo_api.py action-figures --mode generate-order --sales-days 30 --days-of-cover 60 --limit 30
python3 tools/offo_api.py category-order --mode analyze --category "Katanas" --sales-days 30 --days-of-cover 60 --limit 30
python3 tools/offo_api.py category-order --mode generate-order --category "Music Box" --sales-days 30 --days-of-cover 60 --limit 30
python3 tools/offo_api.py po-feedback --run-id RUN_ID --action update --sku-code SKU123 --quantity 25
python3 tools/offo_api.py po-generate-run --run-id RUN_ID
```

Security rules:

- Use these tools for read-only catalog answers.
- Use `offo_category_order_analysis` for sales/stock reorder analysis across any category.
- Use `offo_category_order` when the user explicitly asks to generate an XLSX purchase-order workbook for any category.
- Use `offo_po_run_feedback` to apply owner feedback to a recommendation run before final generation.
- Use `offo_po_run_generate` to generate the final XLSX from a reviewed run.
- Use `offo_action_figure_analysis` for reorder analysis and `offo_action_figure_order` when the user explicitly asks to generate a purchase-order workbook.
- Use `offo_oms_guru` only for OMS Guru read operations unless the owner-authorized stack explicitly enables mutating OMS operations.
- Do not ask for or expose database credentials, DigitalOcean tokens, OMS Guru credentials, or Telegram bot tokens.
- Do not answer cost price, landing price, yuan price, INR price, vendor margin, or purchase history questions from this general OpenClaw stack.
