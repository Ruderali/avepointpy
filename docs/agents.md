# Notes for AI agents

Guidance for coding agents working in or with this repository.

## What this library is

A small, **read-only** client for the AvePoint Elements partner API. One class,
`AvePointClient`, composed of `CustomerMixin`, `JobMixin` and `ProtectedDataMixin`
on top of `mspcore.HTTPClient`. HTTP, retries, auth caching, pagination and the
`from_dict` machinery all live in `mspcore`; do not reimplement them here.

## Layout

```
src/avepointpy/
  client.py          AvePointClient, env var mapping, default base URL
  auth.py            client_secret_auth(), CertificateAuth stub, token URL / scopes
  exceptions.py      AvePoint* exceptions + ERROR_MAP for mspcore
  mixins/_base.py    API_PREFIX and the two paginator builders
  mixins/*.py        one mixin per API domain
  models/*.py        dataclass models and IntEnums
tests/               pytest + responses; no network
```

## Conventions

- Add an endpoint by adding a method to the right mixin (or a new `*Mixin` composed into
  `AvePointClient`), a model in `models/`, a row in `docs/api-reference.md`, and a
  `responses` test.
- Offer `iter_*` (generator) plus `list_*` (list) for collection endpoints.
- Model fields are `Optional` with defaults unless the API always returns them. Keep raw
  integer codes in models; put labels in `models/enums.py`.
- Keep code Python 3.9-compatible (`typing.List`, `Optional`, `from __future__ import annotations`).
- Never log or `repr` secrets; use `mspcore.SecretString`.

## Things that are guesses

- `DEFAULT_TOKEN_URL` is not confirmed by public docs.
- Response shapes for `last_run_time`, `finish_time`, `backup_size` and `job_duration`
  are kept as strings because the documented samples are inconsistent.
- The API's job ordering is undocumented, so `last_successful_job` sorts client-side.

## Safety

Restore, onboarding and subscription-changing endpoints exist in the API but are out of
scope. Do not add write methods without an explicit request, and never run tests
against a live tenant.

## Running tests

```bash
.venv/Scripts/python -m pytest -q
```
