from __future__ import annotations

import dataclasses
import datetime as dt
import time
from typing import TYPE_CHECKING

import requests
from TIPCommon.base.utils import CreateSession

from .constants import (
    MAX_ATTEMPTS,
    MAX_RETRY_DELAY,
    PAGE_SIZE,
    REQUEST_TIMEOUT,
    RETRY_STATUS_CODES,
)
from .exceptions import DopplerError

if TYPE_CHECKING:
    from TIPCommon.types import SingleJson


@dataclasses.dataclass(slots=True)
class IntegrationParameters:
    api_root: str
    api_token: str
    verify_ssl: bool


def validate_response(response: requests.Response) -> None:
    """Raise a readable error when the server refuses the request."""
    try:
        response.raise_for_status()
    except requests.HTTPError as error:
        raise DopplerError(f"{error} {response.text[:300]}") from error


def create_session(params: IntegrationParameters) -> requests.Session:
    session = CreateSession.create_session()
    session.verify = params.verify_ssl
    session.headers["Authorization"] = f"Bearer {params.api_token}"
    return session


def _iso(moment: dt.datetime) -> str:
    return moment.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class DopplerApiClient:
    def __init__(self, params: IntegrationParameters) -> None:
        self.api_root: str = params.api_root.rstrip("/")
        self.session: requests.Session = create_session(params)

    def _get(self, path: str, params: SingleJson | None = None) -> SingleJson:
        """GET with retries on rate limits and server errors."""
        for attempt in range(1, MAX_ATTEMPTS + 1):
            response = self.session.get(f"{self.api_root}{path}", params=params, timeout=REQUEST_TIMEOUT)
            if response.status_code not in RETRY_STATUS_CODES or attempt == MAX_ATTEMPTS:
                break
            delay = str(response.headers.get("Retry-After", ""))
            time.sleep(min(int(delay) if delay.isdigit() else 2**attempt, MAX_RETRY_DELAY))
        validate_response(response)
        return response.json()

    def search_activity_logs(self, start: dt.datetime, end: dt.datetime, limit: int) -> list[SingleJson]:
        """Return the activity log entries between two dates."""
        # The endpoint has no date filter and returns the newest entries first.
        results: list[SingleJson] = []
        page = 1
        while len(results) < limit:
            params = {"page": page, "per_page": PAGE_SIZE}
            logs = self._get("/v3/logs", params).get("logs") or []
            stamps = [log["created_at"][:19] + "Z" for log in logs]
            results.extend(log for log, stamp in zip(logs, stamps, strict=True) if _iso(start) <= stamp <= _iso(end))
            if not logs or min(stamps) < _iso(start):
                break
            page += 1
        return results[:limit]
