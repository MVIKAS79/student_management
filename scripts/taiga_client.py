"""Small HTTPS client for the Taiga endpoints used by backlog automation."""

import json
import re
from http.client import HTTPException
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlencode, urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


class TaigaError(Exception):
    """An API or configuration error suitable for display without response data."""

    def __init__(self, message, status=None):
        super().__init__(message)
        self.status = status


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class TaigaClient:
    RESOURCES = frozenset({
        "memberships", "roles", "userstory-statuses", "task-statuses",
        "issue-statuses", "issue-types", "priorities", "severities", "points",
        "userstories", "milestones", "tasks", "issues",
    })
    WRITABLE = frozenset({"userstories", "milestones", "tasks", "issues"})

    def __init__(self, api_url, *, allow_writes=False, timeout=20, opener=None):
        self.api_url = api_url.rstrip("/")
        self.base = urlsplit(self.api_url)
        if (self.base.scheme != "https" or not self.base.hostname or self.base.username
                or self.base.password or self.base.query or self.base.fragment
                or not self.base.path.endswith("/api/v1")):
            raise TaigaError("TAIGA_API_URL must be an HTTPS URL ending in /api/v1, without credentials.")
        self.allow_writes = allow_writes
        self.timeout = timeout
        self.opener = opener if opener is not None else build_opener(NoRedirect())
        self._token = None

    def authenticate(self, *, token=None, username=None, password=None, github_code=None):
        if not token:
            if github_code:
                credentials = {"type": "github", "code": github_code}
            elif username and password:
                credentials = {"type": "normal", "username": username, "password": password}
            else:
                raise TaigaError("Provide a Taiga bearer token or a Taiga username and password.")
            result = self._request("POST", "auth", credentials, authenticated=False)
            token = result.get("auth_token")
        if not isinstance(token, str) or not re.fullmatch(r"[\x21-\x7e]+", token):
            raise TaigaError("Taiga did not provide a usable bearer token.")
        self._token = token
        return self._request("GET", "users/me")

    def project(self, slug):
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", slug):
            raise TaigaError("Invalid Taiga project slug.")
        try:
            record = self._request("GET", "projects/by_slug?" + urlencode({"slug": slug}))
        except TaigaError as exc:
            if exc.status == 404:
                raise TaigaError("Taiga project was not found or is not visible to this account.", 404) from None
            raise
        if record.get("slug") != slug or type(record.get("id")) is not int:
            raise TaigaError("Taiga returned a different project or an invalid project ID.")
        return record

    def project_records(self, resource, project_id):
        if resource not in self.RESOURCES:
            raise TaigaError("Unsupported Taiga list resource.")
        path = resource + "?" + urlencode({"project": project_id})
        url = f"{self.api_url}/{path}"
        seen = set()
        records = []
        while url:
            if url in seen:
                raise TaigaError(f"Taiga pagination repeated a page for {resource}.")
            seen.add(url)
            page, headers = self._send("GET", url, f"GET {resource}")
            if not isinstance(page, list) or not all(isinstance(item, dict) for item in page):
                raise TaigaError(f"Taiga returned an invalid list for {resource}.")
            if any("project" in item and item["project"] != project_id for item in page):
                raise TaigaError(f"Taiga returned records from another project for {resource}.")
            records.extend(page)
            next_page = headers.get("X-Pagination-Next", "").strip()
            if next_page.isdecimal() and int(next_page) > 0:
                url = f"{self.api_url}/{path}&page={int(next_page)}"
            elif next_page and next_page.lower() not in {"0", "null", "none", "false"}:
                url = urljoin(url, next_page)
                next_url = urlsplit(url)
                if (next_url.path != f"{self.base.path}/{resource}"
                        or parse_qs(next_url.query).get("project") != [str(project_id)]):
                    raise TaigaError(f"Taiga returned an invalid pagination path for {resource}.")
            else:
                url = None
        return records

    def detail(self, resource, record_id, project_id):
        if resource not in self.WRITABLE or type(record_id) is not int:
            raise TaigaError("Invalid Taiga record reference.")
        record = self._request("GET", f"{resource}/{record_id}")
        if record.get("id") != record_id or record.get("project") != project_id:
            raise TaigaError("Taiga returned a detail from the wrong record or project.")
        return record

    def create(self, resource, payload):
        if resource not in self.WRITABLE:
            raise TaigaError("Unsupported Taiga creation resource.")
        return self._request("POST", resource, payload)

    def update_story(self, story_id, payload, version):
        if type(story_id) is not int or type(version) is not int:
            raise TaigaError("Cannot update an existing story without a valid ID and version.")
        return self._request("PATCH", f"userstories/{story_id}", {**payload, "version": version})

    def _request(self, method, path, payload=None, *, authenticated=True):
        # Labels omit filters and response bodies, which can contain sensitive data.
        label = f"{method} {path.split('?', 1)[0]}"
        result, _ = self._send(method, f"{self.api_url}/{path}", label, payload, authenticated)
        if not isinstance(result, dict):
            raise TaigaError(f"Taiga returned an invalid object for {label}.")
        return result

    def _send(self, method, url, label, payload=None, authenticated=True):
        if method != "GET" and authenticated and not self.allow_writes:
            raise TaigaError("Project writes are disabled in this execution mode.")
        target = urlsplit(url)
        if ((target.scheme, target.netloc) != (self.base.scheme, self.base.netloc)
                or not target.path.startswith(self.base.path + "/")
                or target.fragment):
            raise TaigaError("Taiga request attempted to leave the configured API.")
        headers = {"Accept": "application/json"}
        if authenticated:
            if not self._token:
                raise TaigaError("Authenticate before accessing Taiga project data.")
            headers["Authorization"] = f"Bearer {self._token}"
        data = None
        if payload is not None:
            data = json.dumps(payload, ensure_ascii=False).encode()
            headers["Content-Type"] = "application/json"
        request = Request(url, data=data, headers=headers, method=method)
        try:
            with self.opener.open(request, timeout=self.timeout) as response:
                return json.load(response), response.headers
        except HTTPError as exc:
            # Never forward exception messages, URLs, headers or response bodies.
            status = exc.code
            exc.close()
            hint = {
                400: "Taiga rejected the request fields.",
                401: "Authentication failed or the bearer token expired.",
                403: "The authenticated account lacks permission.",
                404: "The record was not found or is not visible.",
                409: "The record changed. Run a fresh dry-run.",
                412: "The record version changed. Run a fresh dry-run.",
                429: "Rate limited. Wait before running again.",
            }.get(status, "The API request failed.")
            raise TaigaError(f"{label} returned HTTP {status}. {hint}", status) from None
        except (OSError, URLError, HTTPException):
            raise TaigaError(f"Network failure or timeout during {label}.") from None
        except (ValueError, UnicodeError):
            raise TaigaError(f"Taiga returned unreadable JSON for {label}.") from None
