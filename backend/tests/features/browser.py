"""A visitor: keeps cookies and sends what the real frontend sends."""

from typing import Any

from fastapi.testclient import TestClient


class Browser:
    """Small wrapper around the test client."""

    def __init__(self, client: TestClient, origin: str) -> None:
        self.client = client
        self.headers = {"Origin": origin}

    def request(self, method: str, path: str, **options: Any) -> Any:  # noqa: ANN401
        headers = self.headers | options.pop("headers", {})
        return self.client.request(method, f"/api/v1{path}", headers=headers, **options)

    def get(self, path: str, **options: Any) -> Any:  # noqa: ANN401
        return self.request("GET", path, **options)

    def post(self, path: str, body: Any = None, **options: Any) -> Any:  # noqa: ANN401
        return self.request("POST", path, json=body, **options)

    def patch(self, path: str, body: Any = None, **options: Any) -> Any:  # noqa: ANN401
        return self.request("PATCH", path, json=body, **options)

    def put(self, path: str, body: Any = None, **options: Any) -> Any:  # noqa: ANN401
        return self.request("PUT", path, json=body, **options)

    def delete(self, path: str, **options: Any) -> Any:  # noqa: ANN401
        return self.request("DELETE", path, **options)

    def sign_in(self, email: str, password: str, code: str = "") -> Any:  # noqa: ANN401
        """Sign in, and keep the CSRF token as the frontend does."""
        response = self.post("/auth/login", {"email": email, "password": password, "code": code})
        if response.status_code == 200:
            self.headers["X-CSRF-Token"] = response.json()["csrf_token"]
        return response


def error_code(response: Any) -> str:  # noqa: ANN401
    code = response.json()["error"]["code"]
    assert isinstance(code, str)
    return code
