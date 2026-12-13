import io
import json
from email.message import Message
from urllib.error import HTTPError, URLError

import pytest

from scripts.taiga_client import TaigaClient, TaigaError

BASE = "https://api.taiga.io/api/v1"


def response(value, **headers):
    stream = io.BytesIO(json.dumps(value).encode())
    stream.headers = Message()
    for key, value in headers.items():
        stream.headers[key.replace("_", "-")] = value
    return stream


def http_error(code):
    return HTTPError(BASE, code, "private diagnostics test-secret", {}, io.BytesIO(b"test-secret"))


class MockOpener:
    def __init__(self, *results):
        self.results = list(results)
        self.calls = []

    def open(self, request, timeout):
        self.calls.append((request, timeout))
        result = self.results.pop(0)
        if isinstance(result, Exception):
            raise result
        return result


def test_password_authentication_uses_bearer_without_echoing(capsys):
    opener = MockOpener(response({"auth_token": "test-secret"}), response({"id": 4}))
    client = TaigaClient(BASE, opener=opener, timeout=7)
    assert client.authenticate(username="test-user", password="fake-password") == {"id": 4}
    login, wait = opener.calls[0]
    assert wait == 7 and login.get_method() == "POST" and login.full_url.endswith("/auth")
    assert json.loads(login.data) == {"type": "normal", "username": "test-user", "password": "fake-password"}
    assert login.get_header("Authorization") is None
    assert opener.calls[1][0].get_header("Authorization") == "Bearer test-secret"
    assert capsys.readouterr().out == ""


def test_github_authentication_submits_an_oauth_code():
    opener = MockOpener(response({"auth_token": "fake-bearer"}), response({"id": 4}))
    TaigaClient(BASE, opener=opener).authenticate(github_code="fake-code")
    assert json.loads(opener.calls[0][0].data) == {"type": "github", "code": "fake-code"}


def test_authentication_failure_redacts_server_details():
    opener = MockOpener(http_error(401))
    with pytest.raises(TaigaError, match="Authentication failed") as error:
        TaigaClient(BASE, opener=opener).authenticate(token="test-secret")
    assert "test-secret" not in str(error.value)
    assert error.value.status == 401


def test_lookup_by_slug_and_reject_wrong_project():
    opener = MockOpener(response({"id": 4}), response({"id": 110, "slug": "example"}),
                        response({"id": 111, "slug": "different"}))
    client = TaigaClient(BASE, opener=opener)
    client.authenticate(token="token")
    assert client.project("example")["id"] == 110
    assert opener.calls[1][0].full_url == BASE + "/projects/by_slug?slug=example"
    with pytest.raises(TaigaError, match="different project"):
        client.project("example")


def test_invalid_slug_and_not_found_are_distinct():
    opener = MockOpener(response({"id": 4}), http_error(404))
    client = TaigaClient(BASE, opener=opener)
    client.authenticate(token="token")
    with pytest.raises(TaigaError, match="Invalid Taiga project slug"):
        client.project("../example")
    assert len(opener.calls) == 1
    with pytest.raises(TaigaError, match="not found"):
        client.project("example")


@pytest.mark.parametrize("next_page", ["2", BASE + "/tasks?project=7&page=2"])
def test_pagination_preserves_the_project_filter(next_page):
    opener = MockOpener(response({"id": 4}), response([{"id": 1}], X_Pagination_Next=next_page),
                        response([{"id": 2}], X_Pagination_Next="0"))
    client = TaigaClient(BASE, opener=opener)
    client.authenticate(token="token")
    assert client.project_records("tasks", 7) == [{"id": 1}, {"id": 2}]
    assert opener.calls[-1][0].full_url == BASE + "/tasks?project=7&page=2"


def test_pagination_never_sends_credentials_to_a_different_host():
    opener = MockOpener(response({"id": 4}), response(
        [], X_Pagination_Next="https://example.org/api/v1/tasks?project=7&page=2"))
    client = TaigaClient(BASE, opener=opener)
    client.authenticate(token="token")
    with pytest.raises(TaigaError, match="leave the configured API"):
        client.project_records("tasks", 7)
    assert len(opener.calls) == 2


@pytest.mark.parametrize("failure, message", [
    (URLError("test-secret"), "Network failure"),
    (http_error(403), "lacks permission"),
    (http_error(429), "Rate limited"),
])
def test_api_failures_are_sanitized_and_are_not_retried(failure, message):
    opener = MockOpener(response({"id": 4}), failure)
    client = TaigaClient(BASE, opener=opener, allow_writes=True)
    client.authenticate(token="test-secret")
    with pytest.raises(TaigaError, match=message) as error:
        client.create("tasks", {"project": 7})
    assert "test-secret" not in str(error.value)
    assert len(opener.calls) == 2


def test_read_only_client_blocks_all_project_writes():
    opener = MockOpener(response({"id": 4}))
    client = TaigaClient(BASE, opener=opener)
    client.authenticate(token="token")
    with pytest.raises(TaigaError, match="writes are disabled"):
        client.create("issues", {})
    with pytest.raises(TaigaError, match="writes are disabled"):
        client.update_story(1, {}, 1)
    assert len(opener.calls) == 1


def test_invalid_json_is_reported_without_raw_body():
    invalid = response(None)
    invalid.seek(0)
    invalid.truncate()
    invalid.write(b"token=test-secret")
    invalid.seek(0)
    opener = MockOpener(invalid)
    with pytest.raises(TaigaError, match="unreadable JSON") as error:
        TaigaClient(BASE, opener=opener).authenticate(token="test-secret")
    assert "test-secret" not in str(error.value)
