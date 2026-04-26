# Missing Data Prompt Cron

Suggested schedule: every day at 18:00 IST.

## Prompt

Check Offo missing data tasks using `offo_missing_data`.

If there are open tasks:

1. Group them by missing field.
2. Send a concise Telegram message to the configured owner/editor chat.
3. Ask users to fill missing images, categories, franchise names, or purchase prices.
4. Do not mention cost fields to non-owner users.

If there are no open tasks, say nothing.

## Guardrails

- Do not request database credentials.
- Do not write directly to the database.
- Do not expose sensitive pricing fields in a general chat.
