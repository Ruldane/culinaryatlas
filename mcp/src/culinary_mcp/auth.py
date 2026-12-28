"""The credential of the person, created on the site and passed in the environment."""

from collections.abc import Generator

import httpx2 as httpx
from pydantic import SecretStr


class PersonalToken(httpx.Auth):
    """Adds the access token to a request. The API checks it, with its scopes, every time."""

    def __init__(self, token: SecretStr) -> None:
        self._token = token

    def auth_flow(self, request: httpx.Request) -> Generator[httpx.Request, httpx.Response]:
        """Send the request with the token."""
        request.headers["Authorization"] = f"Bearer {self._token.get_secret_value()}"
        yield request
