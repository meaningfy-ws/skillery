"""What the Appsmith adapter does today with the cookies of its session (D-3).

The fake instance of `test_platform_adapter_appsmith` hands out no cookie, so the lines that send the
XSRF token back are run here.
"""

import http.cookiejar

import test_platform_adapter_appsmith as appsmith_tests


def _cookie(name: str, value: str) -> http.cookiejar.Cookie:
    return http.cookiejar.Cookie(
        version=0,
        name=name,
        value=value,
        port=None,
        port_specified=False,
        domain="127.0.0.1",
        domain_specified=False,
        domain_initial_dot=False,
        path="/",
        path_specified=True,
        secure=False,
        expires=None,
        discard=True,
        comment=None,
        comment_url=None,
        rest={},
    )


class _WithCookies(appsmith_tests.FakeAppsmith):
    """The fake instance, which also sets two cookies on the first call and keeps every header."""

    def __init__(self, *documents):
        super().__init__(*documents)
        self.jar = None
        self.sent = []  # (path, headers) of every request

    def opener(self, url, jar):
        self.jar = jar
        return self

    def open(self, request, timeout=None):
        path = request.full_url.split("://", 1)[1].split("/", 1)[1]
        self.sent.append(
            ("/" + path, {key.lower(): value for key, value in request.header_items()})
        )
        if path == "api/v1/users/me":
            self.jar.set_cookie(_cookie("SESSION", "session-value"))
            self.jar.set_cookie(_cookie("XSRF-TOKEN", "token-value"))
        return super().open(request, timeout)


def test_the_xsrf_cookie_is_sent_back_as_a_header_on_every_later_call():
    fake = _WithCookies()

    appsmith_tests.tool(fake).version(appsmith_tests.target())

    paths = [path for path, _ in fake.sent]
    assert paths == ["/api/v1/users/me", "/api/v1/login", "/info"]
    first, *later = [headers for _, headers in fake.sent]
    assert "x-xsrf-token" not in first
    assert [headers["x-xsrf-token"] for headers in later] == ["token-value", "token-value"]


def test_no_other_cookie_becomes_a_header():
    fake = _WithCookies()

    appsmith_tests.tool(fake).version(appsmith_tests.target())

    for _, headers in fake.sent:
        assert "session-value" not in headers.values()
