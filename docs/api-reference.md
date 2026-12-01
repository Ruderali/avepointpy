# API reference

All paths below are relative to `https://graph.avepointonlineservices.com` and start
with `/partner/external/v3/general`.

## `AvePointClient`

```python
AvePointClient(client_id=None, client_secret=None, *, base_url=None, token_url=None,
               scope=None, auth=None, timeout=30.0, max_retries=3, ...)
AvePointClient.from_env(prefix="AVEPOINT", environ=None, **overrides)
```

Context manager; `close()` releases the session. Extra keyword arguments go to
`mspcore.HTTPClient`.

## Customers (`CustomerMixin`)

| Method | Endpoint | Returns |
|---|---|---|
| `iter_customers(customer_ids=None, *, page_size=100, max_items=None)` | `POST /customers/batch` | `Iterator[Customer]` |
| `list_customers(customer_ids=None, **kw)` | same | `list[Customer]` |
| `get_customer(customer_id)` | same, filtered by id | `Customer` or `None` |

## Jobs (`JobMixin`)

| Method | Endpoint | Returns |
|---|---|---|
| `iter_jobs(customer_id, *, job_type=None, job_module=None, page_size=100, max_items=None)` | `POST /customers/{id}/avpt-products/jobs/batch` | `Iterator[Job]` |
| `list_jobs(customer_id, **kw)` | same | `list[Job]` |
| `list_failed_jobs(customer_id, **kw)` | same, filtered client-side | `list[Job]` |
| `last_successful_job(customer_id, **kw)` | same, newest finished by `end_time` | `Job` or `None` |
| `iter_job_report(customer_id, job_id, *, page_size=1000, max_items=None)` | `GET /customers/{id}/jobs/{jobId}/report-details` | `Iterator[JobReportDetail]` |

## Protected data (`ProtectedDataMixin`)

| Method | Endpoint | Returns |
|---|---|---|
| `list_backup_overview(customer_id)` | `GET /customers/{id}/cloud-backup-m365/overview` | `list[BackupOverview]` |
| `protected_object_totals(customer_id)` | same, summed per module | `dict[str, int]` |
| `iter_protected_objects(customer_id, module, *, page_size=1000, max_items=None)` | `GET /customers/{id}/m365/backup/modules/{module}/protected-objects` | `Iterator[ProtectedObject]` |
| `count_protected_objects(customer_id, module)` | same, `pageSize=1`, reads `metadata.totalCount` | `int` or `None` |
| `iter_user_protection(customer_id, tenant_id, user_emails=None, ...)` | `POST /customers/{id}/tenants/{tenantId}/cloud-backup-m365/users/batch` | `Iterator[UserProtectionStatus]` |
| `count_protected_users(customer_id, tenant_id)` | same, counts users with any protected module | `int` |

## Paging

- `pageIndex`/`pageSize` endpoints (max 100 per page) stop on a short page or once
  `metadata.totalCount` items have been read.
- `skipToken` endpoints (max 1000 per page) follow `metadata.skipToken` until it is absent.

## Models (`avepointpy.models`)

Dataclasses with a tolerant `from_dict` (unknown keys ignored, missing optional keys
`None`) and `to_dict`.

| Model | Fields |
|---|---|
| `Customer` | `id`, `organization`, `owner_email`, `job_status`, `country_or_region`, `management_mode`, `tenants`; property `tenant_ids` |
| `CustomerTenant` | `id`, `name` |
| `Job` | `job_id`, `job_type`, `job_module`, `status`, `name`, `total_count`, `failed_count`, `successful_count`, `skipped_count`, `warning_count`, `backup_size`, `start_time`, `end_time`, `job_duration`, `last_modify_time`; properties `is_failed`, `is_successful` |
| `JobReportDetail` | `title`, `type`, `source_object_location`, `container`, `size`, `status`, `finish_time`, `comment`, `error_code` |
| `BackupOverview` | `customer_id`, `tenant_id`, `customer`, `service_type`, `service_module`, `last_run_time`, `total_scanned_objects`, `total_protected_objects`, `data_size_stored_in_avepoint`, `data_size_stored_in_byos` |
| `ProtectedObject` | `display_name`, `mailbox_type`, `container_name`, `tenant_id`, `size` |
| `UserProtectionStatus` | `user_id`, `email`, `display_name`, `module_status`; property `is_protected` |
| `ModuleProtection` | `module`, `is_protected` |

Enums: `CustomerJobStatus`, `ManagementMode`, `JobType`, `JobStatus`, `BackupModule`.

## Auth (`avepointpy.auth`)

- `client_secret_auth(client_id, client_secret, *, token_url=None, scope=None, **kw)`
  returns an `mspcore.OAuth2ClientCredentials` with an in-memory token cache.
- `CertificateAuth`: not implemented (raises `NotImplementedError`).
- `DEFAULT_TOKEN_URL`, `DEFAULT_SCOPES`.
