import pytest
import responses

from avepointpy import DEFAULT_BASE_URL, DEFAULT_TOKEN_URL, AvePointClient

BASE = DEFAULT_BASE_URL + "/partner/external/v3/general"


@pytest.fixture
def mocked():
    with responses.RequestsMock(assert_all_requests_are_fired=False) as rsps:
        rsps.add(
            responses.POST,
            DEFAULT_TOKEN_URL,
            json={"access_token": "tok", "token_type": "Bearer", "expires_in": 3600},
        )
        yield rsps


@pytest.fixture
def client(mocked):
    c = AvePointClient("app-id", "app-secret", max_retries=0)
    yield c
    c.close()
