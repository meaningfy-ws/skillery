"""Sends a finished run, with the gold entries it is scored on, to a Langfuse server.

No error here is raised while another is handled, and none quotes a reply or the text of another
error: a server may echo the key, and a traceback shows the errors behind an error.
"""

import json
from base64 import b64encode
from collections.abc import Callable, Mapping, Sequence
from contextlib import suppress
from datetime import datetime
from hashlib import sha256
from http.client import HTTPException
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

from classifier.adapters.config_resolver import Connection
from classifier.adapters.finished_run import FinishedRun
from classifier.adapters.plain_text import one_line
from classifier.domain.results import PENDING
from classifier.domain.types import ClassifierError
from classifier.services.gold import GoldSet, JudgedEntry

DATASETS = "/api/public/datasets"
ITEMS = "/api/public/dataset-items"
TRACES = "/api/public/otel/v1/traces"
SCORES = "/api/public/scores"
NAME = "concept-classification"

TIMEOUT_SECONDS = 30
REPLY_LIMIT = 1_000_000  # bytes read of a reply
HTTP, HTTPS = "http", "https"
LOOPBACK = ("localhost", "127.0.0.1", "::1")
ESCAPE = "%"  # one in the host is undone for the request, which goes to another host than shown
SUCCESS = range(200, 300)
REDIRECT = range(300, 400)
NONE_REJECTED = (None, 0, "0")  # JSON may hold the count as a text
MAY_HAVE_ARRIVED = "part of the upload may have arrived, and the same command can be given again"

Send = Callable[[str, bytes, Mapping[str, str]], tuple[int, bytes]]  # gives the status and the body


class UploadRefusedError(ClassifierError):
    """Nothing was sent, because something does not fit."""


class UploadFailedError(ClassifierError):
    """The server cannot be reached or refuses; part of the upload may have arrived."""

    def __init__(self, path: str, problem: str) -> None:
        super().__init__(f"{path}: {problem}; {MAY_HAVE_ARRIVED}")


class _NoRedirect(HTTPRedirectHandler):
    """A redirect would carry the key to another place; where it points to is not even read."""

    def http_error_302(self, *_: object, **__: object) -> None:
        return None

    http_error_301 = http_error_303 = http_error_307 = http_error_308 = http_error_302


def send_request(url: str, body: bytes, headers: Mapping[str, str]) -> tuple[int, bytes]:
    """Post the body; the one place that reaches the network."""
    request = Request(url, body, dict(headers), method="POST")
    # Without TLS a proxy would read the key; plain HTTP goes to this machine only
    proxies = {} if request.type == HTTP else None  # None: those of the environment
    opener = build_opener(_NoRedirect, ProxyHandler(proxies))
    try:
        with opener.open(request, timeout=TIMEOUT_SECONDS) as reply:
            return reply.status, reply.read(REPLY_LIMIT)
    except HTTPError as error:
        with error:  # its body is not read
            return error.code, b""


def upload_run(
    connection: Connection,
    gold: GoldSet,
    run: FinishedRun,
    judged: Sequence[JudgedEntry],
    send: Send = send_request,
) -> str:
    """Send the run, and say in one line what went where; all is checked before the first request."""
    shown = _shown_host(connection.base_url)
    if not judged:
        raise UploadRefusedError("nothing to send: no gold entry is for a framework of the run")
    dataset, name = f"{NAME}: {gold.model}", run.facts.name
    server = _Server(connection, send)
    about = {"model": gold.model, "model_version": gold.model_version}
    dataset_id = server.create(DATASETS, {"name": dataset, "metadata": about})
    # The start tells apart two runs of one name, of two projects
    experiment_id = _id("experiment", dataset, name, run.info.started.isoformat())
    calibrated = run.calibrated if any(one.result.band for one in judged) else None  # a walk: none
    experiment = {
        "langfuse.trace.metadata.model_version": gold.model_version,
        "langfuse.experiment.id": experiment_id[:16],
        "langfuse.experiment.name": name,
        "langfuse.experiment.metadata": json.dumps({"bands_calibrated": calibrated}),
        "langfuse.experiment.dataset.id": dataset_id,
    }
    for one in judged:
        _send_entry(server, dataset, experiment, run.info.started, one)
    left_out = len(gold.entries) - len(judged)
    pending = [one.line.second_look for one in judged].count(PENDING)
    first_looks = f"; {pending} rest on a first look whose second look is still to be made"
    return one_line(
        f"{len(judged)} of {len(gold.entries)} gold entries sent to {shown}, dataset '{dataset}', "
        f"experiment '{name}'; {left_out} left out, because the run did not use their framework"
        f"{first_looks if pending else ''}"
    )


def _shown_host(url: str) -> str:
    """The scheme, host and port of a URL that the key may be sent to."""
    parts = None
    with suppress(ValueError):  # of a wrong host or port; it would quote the URL
        given = urlsplit(url)
        parts = None if given.port == 0 or ESCAPE in given.netloc else given
    is_plain = url.isascii() and url.isprintable() and not any(char in url for char in "@?# \\")
    if parts is None or not is_plain or not parts.hostname or parts.netloc.endswith(":"):
        raise UploadRefusedError(
            "LANGFUSE_BASE_URL needs the form https://host or https://host:port, without a user, "
            "a password, a query or a fragment"
        )
    if parts.scheme != HTTPS and (parts.scheme != HTTP or parts.hostname not in LOOPBACK):
        raise UploadRefusedError(
            "LANGFUSE_BASE_URL needs https; http is for localhost, 127.0.0.1 and [::1] only"
        )
    return f"{parts.scheme}://{parts.netloc}"  # a URL with a user is refused above


class _Server:
    """The server the variables name, and the key it is asked with."""

    def __init__(self, connection: Connection, send: Send) -> None:
        pair = f"{connection.public_key}:{connection.secret_key}"
        # "replace": the error of a character that cannot be encoded would hold the key
        token = b64encode(pair.encode(errors="replace")).decode()
        self._base = connection.base_url.rstrip("/")
        self._headers = {"Authorization": f"Basic {token}", "Content-Type": "application/json"}
        self._send = send

    def create(self, path: str, body: Mapping[str, object]) -> str:
        """Create or overwrite one thing; gives its id."""
        given = self._post(path, body).get("id")
        if not given or not isinstance(given, str):
            raise UploadFailedError(path, "the reply of the server cannot be read: it has no id")
        return given

    def add_span(self, span: Mapping[str, object]) -> None:
        scope = {"scope": {"name": NAME}, "spans": [span]}
        resource = {"attributes": [_attribute("service.name", NAME)]}
        body = {"resourceSpans": [{"resource": resource, "scopeSpans": [scope]}]}
        partial = self._post(TRACES, body).get("partialSuccess") or {}
        if not isinstance(partial, dict):
            raise UploadFailedError(TRACES, "the reply of the server cannot be read")
        if partial.get("rejectedSpans") not in NONE_REJECTED:
            raise UploadFailedError(TRACES, "the server refused the trace of an entry")

    def _post(self, path: str, body: Mapping[str, object]) -> Mapping[str, object]:
        status, reply, failure = 0, b"", ""
        try:
            status, reply = self._send(self._base + path, json.dumps(body).encode(), self._headers)
        except (OSError, HTTPException, ValueError) as error:
            reason = error.reason if isinstance(error, URLError) else error
            failure = type(reason if isinstance(reason, Exception) else error).__name__
        if failure:
            raise UploadFailedError(path, f"the server cannot be reached ({failure})")
        if status not in SUCCESS:
            more = ", a redirect, which is never followed" if status in REDIRECT else ""
            raise UploadFailedError(path, f"the server answered {status}{more}")
        content = None
        with suppress(ValueError, RecursionError):
            content = json.loads(reply)
        if not isinstance(content, dict):
            raise UploadFailedError(path, f"the server answered {status}, but it cannot be read")
        return content


def _send_entry(
    server: _Server,
    dataset: str,
    experiment: Mapping[str, str],
    started: datetime,
    judged: JudgedEntry,
) -> None:
    """The item of an entry, and its trace and score in the experiment."""
    entry, result = judged.entry, judged.result
    about = {"class": entry.label, "framework": entry.framework}
    if entry.tag:
        about["tag"] = entry.tag
    expected = {"categories": entry.categories} if entry.categories else {"none_fits": True}
    output = {
        "category": result.best,
        "band": result.band,
        "failed": result.failed,
        "second_look": judged.line.second_look,  # a tag has none of its own
    }
    item_id = _id("item", dataset, *about.values())
    trace_id = _id("trace", experiment["langfuse.experiment.id"], item_id)
    span_id = trace_id[:16]
    server.create(
        ITEMS,
        {"datasetName": dataset, "id": item_id, "input": about, "expectedOutput": expected},
    )
    attributes = {
        "langfuse.trace.name": f"{NAME} {entry.label}",
        "langfuse.trace.input": about,
        "langfuse.trace.output": output,
        **experiment,
        "langfuse.experiment.item.id": item_id,
        "langfuse.experiment.item.expected_output": expected,
        "langfuse.experiment.item.root_observation_id": span_id,
        "langfuse.observation.input": about,
        "langfuse.observation.output": output,
    }
    at = str(int(started.timestamp() * 1_000_000) * 1000)  # the same when it is sent again
    server.add_span(
        {
            "traceId": trace_id,
            "spanId": span_id,
            "name": NAME,
            "kind": 1,
            "startTimeUnixNano": at,
            "endTimeUnixNano": at,
            "attributes": [_attribute(name, value) for name, value in attributes.items()],
        }
    )
    name, holds = (
        ("doubt-shown", judged.shows_doubt)
        if judged.is_right is None
        else ("right", judged.is_right)
    )
    server.create(
        SCORES,
        {
            "id": f"{trace_id}-{name}",
            "traceId": trace_id,
            "observationId": span_id,
            "name": name,
            "value": int(bool(holds)),
            "dataType": "NUMERIC",
        },
    )


def _id(*parts: str) -> str:
    """An id that is the same for the same parts, so that a repeat overwrites."""
    return sha256(json.dumps(parts).encode()).hexdigest()[:32]


def _attribute(name: str, value: object) -> dict[str, object]:
    text = value if isinstance(value, str) else json.dumps(value)
    return {"key": name, "value": {"stringValue": text}}
