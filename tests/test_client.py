import json
from urllib.parse import parse_qs, urlsplit

import pytest
import responses

from avepointpy import (
    AvePointClient,
    AvePointConfigurationError,
    AvePointForbiddenError,
    AvePointNotFoundError,
    CertificateAuth,
)
from avepointpy.models import BackupModule, JobStatus

from .conftest import BASE


def _query(call):
    return {k: v[0] for k, v in parse_qs(urlsplit(call.request.url).query).items()}


def test_requires_credentials():
    with pytest.raises(AvePointConfigurationError):
        AvePointClient()


def test_from_env():
    env = {"AVEPOINT_CLIENT_ID": "id", "AVEPOINT_CLIENT_SECRET": "hunter22", "AVEPOINT_TIMEOUT": "5"}
    c = AvePointClient.from_env(environ=env)
    assert c.timeout == 5.0
    assert "hunter22" not in repr(c.auth)


def test_certificate_auth_is_stub():
    with pytest.raises(NotImplementedError):
        CertificateAuth("id", "cert.pem")


def test_token_cached_and_sent(client, mocked):
    mocked.add(responses.POST, f"{BASE}/customers/batch", json={"data": [], "metadata": {}})
    client.list_customers()
    client.list_customers()
    token_calls = [c for c in mocked.calls if "connect/token" in c.request.url]
    assert len(token_calls) == 1
    form = parse_qs(token_calls[0].request.body)
    assert form["grant_type"] == ["client_credentials"]
    assert "elements.jobs.read.all" in form["scope"][0]
    api = [c for c in mocked.calls if "customers/batch" in c.request.url][0]
    assert api.request.headers["Authorization"] == "Bearer tok"


def test_list_customers_pages(client, mocked):
    page1 = {
        "data": [{"id": f"c{i}", "organization": f"Org {i}", "tenants": []} for i in range(2)],
        "metadata": {"pageIndex": 1, "pageSize": 2, "totalCount": 3},
    }
    page2 = {
        "data": [
            {
                "id": "c2",
                "organization": "Org 2",
                "ownerEmail": "a@b.c",
                "jobStatus": 2,
                "managementMode": 1,
                "tenants": [{"id": "t1", "name": "Tenant"}],
            }
        ],
        "metadata": {"pageIndex": 2, "pageSize": 2, "totalCount": 3},
    }
    mocked.add(responses.POST, f"{BASE}/customers/batch", json=page1)
    mocked.add(responses.POST, f"{BASE}/customers/batch", json=page2)
    customers = client.list_customers(page_size=2)
    assert [c.id for c in customers] == ["c0", "c1", "c2"]
    assert customers[2].owner_email == "a@b.c"
    assert customers[2].tenant_ids == ["t1"]
    calls = [c for c in mocked.calls if "customers/batch" in c.request.url]
    assert [_query(c)["pageIndex"] for c in calls] == ["1", "2"]


def test_get_customer_filters_by_id(client, mocked):
    mocked.add(
        responses.POST,
        f"{BASE}/customers/batch",
        json={"data": [{"id": "c9"}], "metadata": {"totalCount": 1}},
    )
    assert client.get_customer("c9").id == "c9"
    call = [c for c in mocked.calls if "customers/batch" in c.request.url][0]
    assert json.loads(call.request.body) == {"customerIds": ["c9"]}


def test_jobs_and_helpers(client, mocked):
    mocked.add(
        responses.POST,
        f"{BASE}/customers/c1/avpt-products/jobs/batch",
        json={
            "data": [
                {"jobId": "j1", "status": 3, "failedCount": "4", "jobType": 7},
                {"jobId": "j2", "status": 2, "endTime": "2026-11-01T02:00:00Z"},
                {"jobId": "j3", "status": 2, "endTime": "2026-11-02T02:00:00Z"},
            ],
            "metadata": {"totalCount": 3},
        },
    )
    jobs = client.list_jobs("c1", job_type=7)
    assert jobs[0].failed_count == 4
    assert JobStatus(jobs[0].status) is JobStatus.FAILED
    assert [j.job_id for j in client.list_failed_jobs("c1")] == ["j1"]
    assert client.last_successful_job("c1").job_id == "j3"
    call = [c for c in mocked.calls if "jobs/batch" in c.request.url][0]
    assert json.loads(call.request.body) == {"jobType": 7}


def test_job_report_skip_token(client, mocked):
    url = f"{BASE}/customers/c1/jobs/J1/report-details"
    mocked.add(
        responses.GET,
        url,
        json={"data": [{"title": "a", "status": 0}], "metadata": {"skipToken": "abc"}},
    )
    mocked.add(responses.GET, url, json={"data": [{"title": "b", "status": 1}], "metadata": {}})
    rows = list(client.iter_job_report("c1", "J1"))
    assert [r.title for r in rows] == ["a", "b"]
    calls = [c for c in mocked.calls if "report-details" in c.request.url]
    assert "skipToken" not in _query(calls[0])
    assert _query(calls[1])["skipToken"] == "abc"


def test_overview_totals(client, mocked):
    mocked.add(
        responses.GET,
        f"{BASE}/customers/c1/cloud-backup-m365/overview",
        json={
            "data": [
                {"tenantId": "t1", "serviceModule": "Exchange Online", "totalProtectedObjects": 25,
                 "dataSizeStoredInAvePoint": "1 GB", "dataSizeStoredInBYOS": "0 GB"},
                {"tenantId": "t2", "serviceModule": "Exchange Online", "totalProtectedObjects": 5},
                {"tenantId": "t1", "serviceModule": "OneDrive", "totalProtectedObjects": 7},
            ],
            "metadata": {"totalCount": 3},
        },
    )
    rows = client.list_backup_overview("c1")
    assert rows[0].data_size_stored_in_avepoint == "1 GB"
    assert rows[0].data_size_stored_in_byos == "0 GB"
    assert client.protected_object_totals("c1") == {"Exchange Online": 30, "OneDrive": 7}


def test_protected_objects(client, mocked):
    url = f"{BASE}/customers/c1/m365/backup/modules/0/protected-objects"
    mocked.add(
        responses.GET,
        url,
        json={
            "data": [{"displayName": "x@y.z", "mailboxType": "User Mailbox", "size": 10}],
            "metadata": {"totalCount": 42},
        },
    )
    objs = list(client.iter_protected_objects("c1", BackupModule.EXCHANGE_MAILBOXES))
    assert objs[0].mailbox_type == "User Mailbox"
    assert client.count_protected_objects("c1", 0) == 42


def test_user_protection(client, mocked):
    mocked.add(
        responses.POST,
        f"{BASE}/customers/c1/tenants/t1/cloud-backup-m365/users/batch",
        json={
            "data": [
                {"userId": "u1", "moduleStatus": [{"module": 0, "isProtected": True}]},
                {"userId": "u2", "moduleStatus": [{"Module": 0, "IsProtected": False}]},
            ],
            "metadata": {"totalCount": 2},
        },
    )
    assert client.count_protected_users("c1", "t1") == 1


def test_error_mapping(client, mocked):
    mocked.add(responses.POST, f"{BASE}/customers/batch", status=403, json={"message": "no"})
    with pytest.raises(AvePointForbiddenError):
        client.list_customers()
    mocked.add(
        responses.GET, f"{BASE}/customers/zz/cloud-backup-m365/overview", status=404, json={}
    )
    with pytest.raises(AvePointNotFoundError):
        client.list_backup_overview("zz")
