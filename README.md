# Offo OpenClaw Integration

OpenClaw configuration artifacts for the Offo ecommerce database MVP.

OpenClaw should be treated as the conversational agent, not the owner of sensitive data access.

## Environment

```text
OFFO_PLATFORM_BASE_URL=https://<app-domain>
OFFO_OPENCLAW_SERVICE_TOKEN=<scoped-token>
```

The scoped token can call `/openclaw/*` endpoints only.

## Access Model

- General users: OpenClaw can answer read-only questions through sanitized Offo API endpoints.
- Owners/editors: writes and cost-price access should use owner-specific API flows with stricter audit logging.
- OpenClaw must not receive raw database credentials, OMS Guru credentials, DigitalOcean API tokens, or Supabase service-role keys.
