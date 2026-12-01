# avepointpy

Read-only Python client for the **AvePoint Elements API** (Cloud Backup for Microsoft 365
and the other Elements backup services), built on
[mspcore](https://github.com/Ruderali/mspcore).

It answers the questions an MSP asks every day across all of its customers:

- Which customers does the partner manage, and which M365 tenants do they have?
- Which backup jobs failed, and when did each customer last back up successfully?
- How many users, mailboxes, sites and OneDrives are protected (for seat reconciliation)?

Status: alpha. Restore and onboarding endpoints are deliberately not wrapped.

## Install

```bash
pip install git+https://github.com/Ruderali/mspcore.git
pip install git+https://github.com/Ruderali/avepointpy.git
```

Python 3.9+.

## Getting credentials

1. Sign in to **Elements** as a partner admin.
2. Go to **Settings > API app registration** (under *Additional*) and click
   **Create app registration** on the *Public API* tab.
3. **Basic information:** name the app and grant read-only permissions:
   - `elements.customers.read.all`: list customers
   - `elements.jobs.read.all`: backup jobs and job reports
   - `elements.cbprotected.read.all`: protected objects, overview totals, user status
4. **Customer scope:** all customers, specific customers, or customer groups.
5. **Certificates and secrets:** on the *Client secret* tab, add a secret and copy the
   value straight away (it is only shown once). Certificate credentials are not supported
   by this library yet.
6. Save, open the app, and copy the **Application (Client) ID**.

Store the ID and secret in your secret manager, not in code.

## Quick start

```python
from avepointpy import AvePointClient
from avepointpy.models import BackupModule

client = AvePointClient.from_env()  # reads AVEPOINT_* variables

for customer in client.iter_customers():
    failed = client.list_failed_jobs(customer.id)
    totals = client.protected_object_totals(customer.id)
    print(customer.organization, len(failed), "failed jobs", totals)

    for tenant_id in customer.tenant_ids:
        seats = client.count_protected_users(customer.id, tenant_id)
        print("  tenant", tenant_id, "protected users:", seats)

mailboxes = client.count_protected_objects(customer.id, BackupModule.EXCHANGE_MAILBOXES)
```

Or pass credentials directly:

```python
client = AvePointClient(client_id="...", client_secret="...")
```

## Environment variables

`AvePointClient.from_env(prefix="AVEPOINT")` reads:

| Variable | Required | Default | Purpose |
|---|---|---|---|
| `AVEPOINT_CLIENT_ID` | yes | | Application (client) ID |
| `AVEPOINT_CLIENT_SECRET` | yes | | Client secret value |
| `AVEPOINT_BASE_URL` | no | `https://graph.avepointonlineservices.com` | API host (some regions use e.g. `graph-us.`) |
| `AVEPOINT_TOKEN_URL` | no | `https://identity.avepointonlineservices.com/connect/token` | OAuth2 token endpoint |
| `AVEPOINT_SCOPE` | no | the three read scopes above | Space-separated scopes |
| `AVEPOINT_TIMEOUT` | no | `30` | Request timeout, seconds |
| `AVEPOINT_MAX_RETRIES` | no | `3` | Retries on 429 / transient 5xx |

Use a different prefix for a second partner account: `AvePointClient.from_env("AVEPOINT_EU")`.

## Notes and known gaps

- **Token URL is a best guess.** The public Elements docs reviewed do not state it. If
  token requests fail with 404, set `AVEPOINT_TOKEN_URL` to the endpoint shown for your
  app registration.
- **Certificate auth** is a stub (`CertificateAuth` raises `NotImplementedError`).
- Tokens are cached in memory until shortly before expiry and refreshed on a 401.
- Model fields keep raw integer codes; `avepointpy.models` has `IntEnum`s to label them.
- Some timestamps and sizes are kept as strings where the API's format is unclear.

## Errors

All errors subclass `AvePointError` (and the matching `mspcore` exception):
`AvePointAuthenticationError`, `AvePointForbiddenError` (missing permission or
customer out of scope), `AvePointNotFoundError`, `AvePointRateLimitError`,
`AvePointServerError`, `AvePointValidationError`, `AvePointConfigurationError`.

## Docs

- [API reference](docs/api-reference.md)
- [Notes for AI agents](docs/agents.md)

## Development

```bash
python -m venv .venv
.venv/Scripts/pip install -e ../mspcore -e ".[testing]"
.venv/Scripts/python -m pytest
```

## License

MIT
