"""The upload of a finished run to Langfuse, with the HTTP request replaced or on a local server."""

import base64
import io
import json
import re
import sys
import threading
import traceback
from collections.abc import Iterator
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters import langfuse_upload
from classifier.adapters.config_resolver import (
    Connection,
    MissingVariableError,
    langfuse_connection,
)
from classifier.adapters.finished_run import read_run
from classifier.adapters.gold_file import read_gold
from classifier.adapters.langfuse_upload import (
    DATASETS,
    ITEMS,
    SCORES,
    TRACES,
    UploadFailedError,
    UploadRefusedError,
    upload_run,
)
from classifier.entrypoints import cli
from classifier.services.gold import judge, score

FIX = Path(__file__).resolve().parent / "fixtures" / "concept_classification"
GOLD_FILE = FIX / "gold.yaml"
PUBLIC, SECRET = "pk-lf-invented", "sk-lf-invented"
TOKEN = base64.b64encode(f"{PUBLIC}:{SECRET}".encode()).decode()
HOST = "https://langfuse.example.org"
CONNECTION = Connection(HOST, PUBLIC, SECRET)
DATASET = "concept-classification: Lending library"

TAG_GOLD = """\
model: Lending library
model_version: "1.0"
labelled_by: invented
labelled_on: 2026-12-29
checked_by: invented
entries:
  - {class: BookCopy, framework: ontoclean, tag: rigidity, categories: [rigid]}
  - {class: BookCopy, framework: ontoclean, tag: identity, none_fits: true}
  - {class: CardStanding, framework: ontoclean, tag: unity, none_fits: true}
  - {class: BookCopy, framework: d3, categories: [feature]}
"""


class Langfuse:
    """Stands in for the request: it keeps every body sent, and replies as Langfuse does."""

    def __init__(self, **replies: tuple[int, bytes]) -> None:
        self.sent: list[tuple[str, dict]] = []
        self.requests: list[tuple[str, dict[str, str]]] = []
        self.replies = {
            DATASETS: (200, b'{"id": "ds-1"}'),
            ITEMS: (200, b'{"id": "item"}'),
            TRACES: (200, b"{}"),
            SCORES: (200, b'{"id": "score"}'),
        } | {globals()[name]: reply for name, reply in replies.items()}

    def __call__(self, url, body, headers) -> tuple[int, bytes]:
        path = "/api/" + url.partition("/api/")[2]
        self.requests.append((url, dict(headers)))
        self.sent.append((path, json.loads(body)))
        return self.replies[path]

    def bodies(self, path: str) -> list[dict]:
        return [body for sent_to, body in self.sent if sent_to == path]

    def spans(self) -> list[dict]:
        return [
            body["resourceSpans"][0]["scopeSpans"][0]["spans"][0] for body in self.bodies(TRACES)
        ]


def _make_run(folder: Path, framework: str = "d3", mode: str = "tree") -> Path:
    command = ["run", str(FIX / "model"), "--framework", framework, "--mode", mode]
    answers = FIX / f"answers-{framework}-{mode}.yaml"
    assert cli.main([*command, "--answers", str(answers), "--out", str(folder)]) == 0
    return folder


def _upload(run: Path, gold: Path = GOLD_FILE, send=None, connection=CONNECTION) -> str:
    finished, entries = read_run(run), read_gold(gold)
    judged = judge(finished.lines, finished.frameworks(), entries)
    return upload_run(connection, entries, finished, judged, send or Langfuse())


def _attributes(span: dict) -> dict[str, object]:
    """The attributes of a span; one that holds JSON is read."""
    values = {item["key"]: item["value"]["stringValue"] for item in span["attributes"]}
    return {k: json.loads(v) if v.startswith("{") else v for k, v in values.items()}


def _strings(value: object) -> Iterator[str]:
    """Every text in a body, the names of the fields too, and those inside a text that is JSON."""
    if isinstance(value, dict):
        for name, inner in value.items():
            yield name
            yield from _strings(inner)
    elif isinstance(value, list):
        for inner in value:
            yield from _strings(inner)
    elif isinstance(value, str) and value.startswith("{"):
        yield from _strings(json.loads(value))
    elif isinstance(value, str):
        yield value


def _content(folder: Path) -> dict[str, bytes | None]:
    return {
        str(path.relative_to(folder)): path.read_bytes() if path.is_file() else None
        for path in folder.rglob("*")
    }


def _assert_no_key(error: BaseException, output: str = "") -> None:
    """Neither in the error nor in one behind it, which a traceback would show."""
    assert (error.__cause__, error.__context__) == (None, None)
    shown = "".join(traceback.format_exception(error)) + repr(error) + repr(vars(error)) + output
    assert [key for key in (PUBLIC, SECRET, TOKEN) if key in shown] == []


@pytest.fixture(name="run", scope="module")
def _run_of_d3(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return _make_run(tmp_path_factory.mktemp("runs") / "first")


class TestJudge:
    def test_agrees_with_the_scores(self, run: Path) -> None:
        finished, gold = read_run(run), read_gold(GOLD_FILE)
        frameworks = finished.frameworks()

        judged = judge(finished.lines, frameworks, gold)

        scores = score(finished.lines, {}, frameworks, gold, finished.calls).gold
        assert [one.entry for one in judged] == gold.entries
        assert [one.is_right for one in judged].count(True) == scores.best_right.part == 5
        assert [one.is_right for one in judged].count(False) == 2
        assert [one.shows_doubt for one in judged].count(True) == scores.none_fits.part == 1
        assert [one.shows_doubt for one in judged].count(None) == 7


class TestConnection:
    def test_is_read_from_the_environment(self, monkeypatch) -> None:
        for name, value in zip(VARIABLES, (HOST, PUBLIC, SECRET), strict=True):
            monkeypatch.setenv(name, value)
        assert langfuse_connection() == CONNECTION

    def test_names_each_missing_or_empty_variable_and_no_value(self, monkeypatch) -> None:
        """Scenario: The upload is optional."""
        monkeypatch.delenv("LANGFUSE_BASE_URL", raising=False)
        monkeypatch.setenv("LANGFUSE_PUBLIC_KEY", PUBLIC)
        monkeypatch.setenv("LANGFUSE_SECRET_KEY", " ")
        with pytest.raises(MissingVariableError) as error:
            langfuse_connection()
        assert "LANGFUSE_BASE_URL, LANGFUSE_SECRET_KEY" in str(error.value)
        assert "LANGFUSE_PUBLIC_KEY" not in str(error.value)
        _assert_no_key(error.value)

    def test_shows_no_value_in_its_repr(self) -> None:
        assert repr(CONNECTION) == "Connection()"

    @pytest.mark.parametrize(
        "url",
        [
            "http://langfuse.example.org",
            "http://localhost.example.org",
            "http://127.0.0.2:3000",
            "https://someone:hidden@langfuse.example.org",
            "https://hidden@langfuse.example.org",
            "https://langfuse.example.org?hidden",
            "https://langfuse.example.org#hidden",
            "https://langfuse.example.org:hidden",
            "https://[hidden",
            "https://langfuse.example.org/\x1b[2J",
            "https://langfuse%2eexample.org",
            "https://langfuse.example.org%3A8443",
            "ftp://langfuse.example.org",
            "langfuse.example.org",
            "https://",
        ],
    )
    def test_with_an_unfit_url_is_refused_before_a_request_without_showing_it(
        self, run: Path, url: str
    ) -> None:
        langfuse = Langfuse()
        with pytest.raises(UploadRefusedError, match="LANGFUSE_BASE_URL") as error:
            _upload(run, send=langfuse, connection=Connection(url, PUBLIC, SECRET))
        assert "hidden" not in str(error.value)
        assert "example.org" not in str(error.value)
        assert langfuse.sent == []
        _assert_no_key(error.value)

    @pytest.mark.parametrize(
        ("url", "shown"),
        [
            ("http://localhost:3000", "http://localhost:3000"),
            ("http://127.0.0.1:3000/", "http://127.0.0.1:3000"),
            ("http://[::1]:3000", "http://[::1]:3000"),
            (f"{HOST}/tools/", HOST),
        ],
    )
    def test_shows_scheme_host_and_port_only(self, run: Path, url: str, shown: str) -> None:
        langfuse = Langfuse()
        line = _upload(run, send=langfuse, connection=Connection(url, PUBLIC, SECRET))
        assert f" to {shown}, " in line
        assert langfuse.requests[0][0] == f"{url.rstrip('/')}/api/public/datasets"


VARIABLES = ("LANGFUSE_BASE_URL", "LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY")


class TestPayload:
    def test_has_a_dataset_an_item_a_trace_and_a_score_for_each_entry(self, run: Path) -> None:
        langfuse = Langfuse()

        line = _upload(run, send=langfuse)

        assert line == (
            f"8 of 8 gold entries sent to {HOST}, dataset '{DATASET}', experiment 'first'; "
            "0 left out, because the run did not use their framework"
        )
        assert langfuse.bodies(DATASETS) == [
            {
                "name": DATASET,
                "metadata": {"model": "Lending library", "model_version": "1.0"},
            }
        ]
        items, spans, scores = langfuse.bodies(ITEMS), langfuse.spans(), langfuse.bodies(SCORES)
        assert (len(items), len(spans), len(scores)) == (8, 8, 8)
        item, span = items[1], spans[1]
        assert item == {
            "datasetName": DATASET,
            "id": item["id"],
            "input": {"class": "BookLoan", "framework": "d3"},
            "expectedOutput": {"categories": ["process", "accomplishment"]},
        }
        assert items[3]["expectedOutput"] == {"none_fits": True}
        started = read_run(run).info.started
        at = datetime.fromtimestamp(int(span["startTimeUnixNano"]) / 1e9, tz=started.tzinfo)
        assert abs((at - started).total_seconds()) < 0.001
        output = {
            "category": "accomplishment",
            "band": "leaning",
            "failed": False,
            "second_look": "none",
        }
        attributes = _attributes(span)
        assert attributes == {
            "langfuse.trace.name": "concept-classification BookLoan",
            "langfuse.trace.input": item["input"],
            "langfuse.trace.output": output,
            "langfuse.trace.metadata.model_version": "1.0",
            "langfuse.experiment.id": attributes["langfuse.experiment.id"],
            "langfuse.experiment.name": "first",
            "langfuse.experiment.metadata": {"bands_calibrated": False},
            "langfuse.experiment.dataset.id": "ds-1",
            "langfuse.experiment.item.id": item["id"],
            "langfuse.experiment.item.expected_output": item["expectedOutput"],
            "langfuse.experiment.item.root_observation_id": span["spanId"],
            "langfuse.observation.input": item["input"],
            "langfuse.observation.output": output,
        }
        assert scores[1] == {
            "id": f"{span['traceId']}-right",
            "traceId": span["traceId"],
            "observationId": span["spanId"],
            "name": "right",
            "value": 1,
            "dataType": "NUMERIC",
        }
        assert [(one["name"], one["value"]) for one in scores] == [
            ("right", 1),
            ("right", 1),
            ("right", 1),
            ("doubt-shown", 1),
            ("right", 0),
            ("right", 1),
            ("right", 1),
            ("right", 0),
        ]

    def test_holds_the_fields_of_the_contract_and_nothing_else(self, run: Path) -> None:
        """No definition, slot, parent, reason, path or name of a person."""
        langfuse = Langfuse()
        _upload(run, send=langfuse)

        texts = {text for _, body in langfuse.sent for text in _strings(body)}
        entries = read_gold(GOLD_FILE).entries
        labels = {entry.label for entry in entries}
        categories = {name for entry in entries for name in entry.categories or ()}
        fields = {
            *("name", "metadata", "model", "model_version", "datasetName", "id", "input"),
            *("expectedOutput", "class", "framework", "categories", "none_fits", "category"),
            *("band", "failed", "traceId", "observationId", "value", "dataType", "NUMERIC"),
            *("resourceSpans", "resource", "attributes", "key", "stringValue", "scopeSpans"),
            *("scope", "spans", "spanId", "kind", "startTimeUnixNano", "endTimeUnixNano"),
            *("service.name", "concept-classification", "right", "doubt-shown"),
            *("second_look", "none", "bands_calibrated"),
        }
        values = {
            *(DATASET, "Lending library", "1.0", "first", "d3", "ds-1"),
            *("firm", "leaning", "weak", "spatial-location", "feature", "social-object"),
            *(f"concept-classification {label}" for label in labels),
        }
        is_id = re.compile(r"[0-9a-f]{16}|[0-9a-f]{32}(-right|-doubt-shown)?|[0-9]{19}")
        unknown = {
            text
            for text in texts - fields - values - labels - categories
            if not text.startswith("langfuse.") and not is_id.fullmatch(text)
        }
        assert unknown == set()

    def test_has_the_same_ids_when_it_is_sent_again(self, run: Path) -> None:
        first, again = Langfuse(), Langfuse()
        _upload(run, send=first)
        _upload(run, send=again)
        assert first.sent == again.sent
        for ids in (
            [item["id"] for item in first.bodies(ITEMS)],
            [span["traceId"] for span in first.spans()],
            [one["id"] for one in first.bodies(SCORES)],
        ):
            assert len(set(ids)) == 8

    def test_of_another_run_with_the_same_name_shares_the_items_only(
        self, run: Path, tmp_path: Path
    ) -> None:
        first, other = Langfuse(), Langfuse()
        _upload(run, send=first)
        _upload(_make_run(tmp_path / "first"), send=other)

        assert first.bodies(ITEMS) == other.bodies(ITEMS)
        for name in ("traceId", "spanId"):
            assert {s[name] for s in first.spans()}.isdisjoint(s[name] for s in other.spans())
        experiments = [
            {_attributes(span)["langfuse.experiment.id"] for span in langfuse.spans()}
            for langfuse in (first, other)
        ]
        assert [len(ids) for ids in experiments] == [1, 1]
        assert experiments[0] != experiments[1]

    def test_of_tags_names_each_and_leaves_out_an_unused_framework(self, tmp_path: Path) -> None:
        gold = tmp_path / "gold.yaml"
        gold.write_text(TAG_GOLD, encoding="utf-8")
        langfuse = Langfuse()

        line = _upload(_make_run(tmp_path / "tags", "ontoclean"), gold, langfuse)

        assert line.startswith("3 of 4 gold entries sent")
        assert "; 1 left out" in line
        items = langfuse.bodies(ITEMS)
        assert [item["input"].get("tag") for item in items] == ["rigidity", "identity", "unity"]
        assert len({item["id"] for item in items}) == 3
        outputs = [_attributes(span)["langfuse.trace.output"] for span in langfuse.spans()]
        assert outputs[0] == {
            "category": "rigid",
            "band": "firm",
            "failed": False,
            "second_look": "none",
        }
        assert [(one["name"], one["value"]) for one in langfuse.bodies(SCORES)] == [
            ("right", 1),
            ("doubt-shown", 0),
            ("doubt-shown", 1),
        ]

    def test_tells_which_second_looks_are_still_to_be_made(self, tmp_path: Path) -> None:
        run, langfuse = _make_run(tmp_path / "first"), Langfuse()
        results = run / "results.jsonl"
        lines = [json.loads(text) for text in results.read_text(encoding="utf-8").splitlines()]
        for line in lines:
            line["second_look"] = "pending" if line["class"] == "BookLoan" else "none"
        results.write_text("".join(f"{json.dumps(line)}\n" for line in lines), encoding="utf-8")

        line = _upload(run, send=langfuse)

        assert line.endswith("; 1 rest on a first look whose second look is still to be made")
        looks = [
            _attributes(span)["langfuse.trace.output"]["second_look"] for span in langfuse.spans()
        ]
        assert looks == ["none", "pending", *["none"] * 6]

    @pytest.mark.parametrize(
        ("mode", "source", "calibrated"),
        [("tree", "gold.yaml", True), ("tree", None, False), ("walk", None, None)],
    )
    def test_says_whether_the_bands_are_calibrated(
        self, tmp_path: Path, mode: str, source: str | None, calibrated: bool | None
    ) -> None:
        """A walk has no bands."""
        run, langfuse = _make_run(tmp_path / "first", mode=mode), Langfuse()
        if source:
            (tmp_path / source).write_bytes(GOLD_FILE.read_bytes())
            settings = tmp_path / "settings.yaml"
            settings.write_text(f"calibrated_from: {source}\n", encoding="utf-8")
            assert cli.main(["rescore", str(run), "--settings", str(settings)]) == 0

        _upload(run, send=langfuse)

        for span in langfuse.spans():
            metadata = _attributes(span)["langfuse.experiment.metadata"]
            assert metadata == {"bands_calibrated": calibrated}


class TestRefusal:
    def test_when_no_entry_can_be_scored(self, run: Path, tmp_path: Path) -> None:
        gold, langfuse = tmp_path / "gold.yaml", Langfuse()
        gold.write_text(TAG_GOLD.rpartition("  - ")[0], encoding="utf-8")
        with pytest.raises(UploadRefusedError, match="nothing to send"):
            _upload(run, gold, langfuse)
        assert langfuse.sent == []


ECHO = json.dumps({"message": f"Basic {TOKEN} {PUBLIC} {SECRET} \x1b[2J"}).encode()


class TestFailure:
    @pytest.mark.parametrize(
        ("path", "reply", "message"),
        [
            ("DATASETS", (401, ECHO), "/api/public/datasets: the server answered 401"),
            ("ITEMS", (500, ECHO), "/api/public/dataset-items: the server answered 500"),
            ("SCORES", (429, ECHO), "/api/public/scores: the server answered 429"),
            ("DATASETS", (302, b""), "302, a redirect, which is never followed"),
            ("DATASETS", (200, b"<html>" + ECHO), "/datasets: .*200.* cannot be read"),
            ("DATASETS", (200, b"[" * 100_000), "cannot be read"),
            ("DATASETS", (200, b"\xff"), "cannot be read"),
            ("DATASETS", (200, ECHO), "cannot be read"),
            ("DATASETS", (200, b'{"id": 5}'), "cannot be read"),
            ("DATASETS", (200, b'["id"]'), "cannot be read"),
            ("ITEMS", (200, b"{}"), "cannot be read"),
            ("SCORES", (200, b"{}"), "cannot be read"),
            ("TRACES", (200, b""), "cannot be read"),
            ("TRACES", (200, b'{"partialSuccess": 1}'), "cannot be read"),
            ("TRACES", (200, b'{"partialSuccess": {"rejectedSpans": 1}}'), "refused the trace"),
            (
                "TRACES",
                (200, b'{"partialSuccess": {"rejectedSpans": "1", "errorMessage": "\\u001b"}}'),
                "/api/public/otel/v1/traces: .*refused the trace",
            ),
        ],
    )
    def test_gives_status_and_endpoint_and_nothing_of_the_reply(
        self, run: Path, capfd, path, reply, message
    ) -> None:
        with pytest.raises(UploadFailedError, match=message) as error:
            _upload(run, send=Langfuse(**{path: reply}))
        assert "part of the upload may have arrived" in str(error.value)
        assert "same command" in str(error.value)
        assert str(error.value).isprintable()
        _assert_no_key(error.value, "".join(capfd.readouterr()))

    @pytest.mark.parametrize("rejected", [b"0", b'"0"', b"null"])
    def test_is_not_a_warning_without_a_rejected_trace(self, run: Path, rejected: bytes) -> None:
        reply = b'{"partialSuccess": {"rejectedSpans": ' + rejected + b"}}"
        assert _upload(run, send=Langfuse(TRACES=(200, reply))).startswith("8 of 8 gold")

    @pytest.mark.parametrize("error_type", [OSError, TimeoutError, ValueError])
    def test_to_connect_gives_its_kind_and_not_its_text(self, run: Path, error_type) -> None:
        def send(*_: object) -> tuple[int, bytes]:
            raise error_type(f"Invalid header value Basic {TOKEN}")

        with pytest.raises(UploadFailedError, match=error_type.__name__) as error:
            _upload(run, send=send)
        _assert_no_key(error.value)


def test_a_control_character_of_the_gold_file_is_not_shown(run: Path, tmp_path: Path) -> None:
    gold = tmp_path / "gold.yaml"
    text = GOLD_FILE.read_text(encoding="utf-8")
    gold.write_text(text.replace("Lending library", '"Lib\\e[2J\\nrary"'), encoding="utf-8")
    assert _upload(run, gold).isprintable()


@pytest.mark.parametrize("reply", [(200, b'{"id": "ds-1"}'), (500, ECHO)], ids=["sent", "failed"])
def test_an_upload_changes_no_file_of_the_run_or_the_model(tmp_path: Path, reply) -> None:
    """Scenario: The upload is optional."""
    run = _make_run(tmp_path / "first", mode="walk")  # a run without bands
    before = _content(tmp_path), _content(FIX)
    try:
        _upload(run, send=Langfuse(DATASETS=reply))
    except UploadFailedError:
        assert reply[0] == 500
    assert (_content(tmp_path), _content(FIX)) == before


class Handler(BaseHTTPRequestHandler):
    """Answers each POST by what its server was told, and keeps what it got."""

    def do_POST(self) -> None:
        self.rfile.read(int(self.headers["Content-Length"]))
        self.server.got.append((self.path, self.headers["Authorization"]))
        self.server.answer(self)

    def do_GET(self) -> None:  # what a redirect that is followed becomes
        self.server.got.append((self.path, self.headers["Authorization"]))
        self.server.answer(self)

    def log_message(self, *_: object) -> None:
        pass


@pytest.fixture(name="serve")
def _serve(no_real_langfuse) -> Iterator[object]:
    """Starts a server on this machine, the only kind that a test may reach."""
    servers = []

    def start(answer) -> ThreadingHTTPServer:
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        server.got, server.answer = [], answer
        threading.Thread(target=server.serve_forever, daemon=True).start()
        servers.append(server)
        no_real_langfuse.allowed.add(_url(server))
        return server

    yield start
    for server in servers:
        server.shutdown()
        server.server_close()


def _url(server: ThreadingHTTPServer) -> str:
    return f"http://127.0.0.1:{server.server_port}"


def _answer(status: int, body: bytes = b"", **headers: str):
    def answer(handler: Handler) -> None:
        handler.send_response(status)
        for name, value in {"Content-Length": str(len(body)), **headers}.items():
            handler.send_header(name, value)
        handler.end_headers()
        handler.wfile.write(body)

    return answer


class TestRequest:
    @pytest.mark.parametrize("scheme", ["http", "HTTP"])
    def test_carries_the_keys_to_the_server_named_past_any_proxy(
        self, run: Path, serve, monkeypatch, scheme: str
    ) -> None:
        proxy = serve(_answer(200, b'{"id": "x"}'))
        for name in ("no_proxy", "NO_PROXY"):  # else the proxy may be passed by without our doing
            monkeypatch.delenv(name, raising=False)
        monkeypatch.setenv("http_proxy", _url(proxy))
        server = serve(_answer(200, b'{"id": "x"}'))
        url = _url(server).replace("http", scheme)

        _upload(run, send=langfuse_upload.send_request, connection=Connection(url, PUBLIC, SECRET))

        assert proxy.got == []
        assert len(server.got) == 1 + 3 * 8
        assert set(server.got) == {
            (path, f"Basic {TOKEN}") for path in (DATASETS, ITEMS, TRACES, SCORES)
        }

    @pytest.mark.parametrize("status", [301, 302, 303, 307, 308])
    def test_follows_no_redirect(self, run: Path, serve, status: int) -> None:
        other = serve(_answer(200, b'{"id": "x"}'))
        server = serve(_answer(status, Location=f"{_url(other)}/elsewhere"))
        with pytest.raises(UploadFailedError, match=f"{status}, a redirect") as error:
            _upload(run, send=langfuse_upload.send_request, connection=_to(server))
        assert (len(server.got), other.got) == (1, [])
        _assert_no_key(error.value)

    def test_gives_the_status_of_a_redirect_to_no_url(self, run: Path, serve) -> None:
        server = serve(_answer(302, Location=f"http://[{TOKEN}"))
        with pytest.raises(UploadFailedError, match="302, a redirect") as error:
            _upload(run, send=langfuse_upload.send_request, connection=_to(server))
        _assert_no_key(error.value)

    def test_leaves_out_what_the_server_echoes(self, run: Path, serve) -> None:
        server = serve(_answer(403, ECHO))
        with pytest.raises(UploadFailedError, match="answered 403") as error:
            _upload(run, send=langfuse_upload.send_request, connection=_to(server))
        _assert_no_key(error.value)

    def test_leaves_out_a_status_line_that_is_none(self, run: Path, serve) -> None:
        server = serve(lambda handler: handler.wfile.write(f"Basic {TOKEN}\r\n\r\n".encode()))
        with pytest.raises(UploadFailedError, match="BadStatusLine") as error:
            _upload(run, send=langfuse_upload.send_request, connection=_to(server))
        _assert_no_key(error.value)

    def test_ends_at_the_time_limit(self, run: Path, serve, monkeypatch) -> None:
        monkeypatch.setattr(langfuse_upload, "TIMEOUT_SECONDS", 0.1)
        release = threading.Event()
        server = serve(lambda _: release.wait(10))
        try:
            with pytest.raises(UploadFailedError, match="TimeoutError") as error:
                _upload(run, send=langfuse_upload.send_request, connection=_to(server))
        finally:
            release.set()
        _assert_no_key(error.value)

    def test_to_another_host_is_stopped_by_the_guard_of_the_tests(
        self, run: Path, no_real_langfuse
    ) -> None:
        with pytest.raises(pytest.fail.Exception, match="a test reached the network"):
            _upload(run, send=langfuse_upload.send_request)
        assert no_real_langfuse.reached == [f"{HOST}{DATASETS}"]
        no_real_langfuse.reached.clear()  # else the guard fails this test too


def _to(server: ThreadingHTTPServer) -> Connection:
    return Connection(_url(server), PUBLIC, SECRET)


class TestCommand:
    """`upload`, given as the user gives it."""

    @staticmethod
    def _set(monkeypatch, url: str) -> None:
        for name, value in zip(VARIABLES, (url, PUBLIC, SECRET), strict=True):
            monkeypatch.setenv(name, value)

    def test_without_the_variables_names_them_and_changes_nothing(
        self, tmp_path: Path, monkeypatch, capsys
    ) -> None:
        """Scenario: The upload is optional; the guard of the tests sees that nothing is sent."""
        for name in VARIABLES:
            monkeypatch.delenv(name, raising=False)
        run = _make_run(tmp_path / "first")
        before = _content(tmp_path)
        capsys.readouterr()

        assert cli.main(["upload", str(run), "--gold", str(GOLD_FILE)]) == 2

        shown = capsys.readouterr()
        assert shown.out == ""
        assert ", ".join(VARIABLES) in shown.err
        assert _content(tmp_path) == before

    def test_sends_the_run_and_prints_one_line(
        self, tmp_path: Path, serve, monkeypatch, capsys
    ) -> None:
        server = serve(_answer(200, b'{"id": "x"}'))
        self._set(monkeypatch, _url(server))
        run = _make_run(tmp_path / "first")
        before = _content(tmp_path)
        capsys.readouterr()

        assert cli.main(["upload", str(run), "--gold", str(GOLD_FILE)]) == 0

        assert capsys.readouterr() == (
            f"8 of 8 gold entries sent to {_url(server)}, dataset '{DATASET}', experiment "
            "'first'; 0 left out, because the run did not use their framework\n",
            "",
        )
        assert len(server.got) == 1 + 3 * 8
        assert _content(tmp_path) == before

    @pytest.mark.parametrize("is_reached", [True, False], ids=["refuses", "not-reached"])
    def test_that_the_server_fails_exits_with_3_and_shows_no_key(
        self, run: Path, serve, monkeypatch, capsys, is_reached: bool
    ) -> None:
        server = serve(_answer(401, ECHO))
        if not is_reached:
            server.shutdown()
            server.server_close()
        self._set(monkeypatch, _url(server))
        capsys.readouterr()

        assert cli.main(["upload", str(run), "--gold", str(GOLD_FILE)]) == 3

        shown = capsys.readouterr()
        assert shown.out == ""
        assert ("answered 401" if is_reached else "cannot be reached") in shown.err
        assert shown.err.count("\n") == 1  # no traceback
        assert [key for key in (PUBLIC, SECRET, TOKEN) if key in shown.err] == []

    def test_stopped_by_the_user_exits_with_130_and_one_line(
        self, run: Path, monkeypatch, capsys
    ) -> None:
        def stop(*_: object) -> None:
            raise KeyboardInterrupt

        monkeypatch.setattr(langfuse_upload, "build_opener", stop)
        self._set(monkeypatch, HOST)
        capsys.readouterr()

        assert cli.main(["upload", str(run), "--gold", str(GOLD_FILE)]) == 130

        assert capsys.readouterr() == (
            "",
            "classify: stopped on request; part of the upload may have arrived, and the same "
            "command can be given again\n",
        )

    def test_that_is_sent_ends_well_where_the_line_cannot_be_encoded(
        self, run: Path, tmp_path: Path, serve, monkeypatch
    ) -> None:
        gold = tmp_path / "gold.yaml"
        text = GOLD_FILE.read_text(encoding="utf-8")
        gold.write_text(text.replace("Lending library", "Книги"), encoding="utf-8")
        self._set(monkeypatch, _url(serve(_answer(200, b'{"id": "x"}'))))
        out = io.TextIOWrapper(io.BytesIO(), encoding="ascii")
        monkeypatch.setattr(sys, "stdout", out)

        assert cli.main(["upload", str(run), "--gold", str(gold)]) == 0

        assert rb"\u041a\u043d\u0438\u0433\u0438" in out.buffer.getvalue()

    @pytest.mark.skipif(not Path("/dev/full").exists(), reason="a device of Linux")
    def test_that_is_sent_gives_the_line_on_stderr_when_stdout_is_full(
        self, run: Path, serve, monkeypatch, capsys
    ) -> None:
        self._set(monkeypatch, _url(serve(_answer(200, b'{"id": "x"}'))))
        capsys.readouterr()
        with Path("/dev/full").open("w", encoding="utf-8") as full:
            monkeypatch.setattr(sys, "stdout", full)
            assert cli.main(["upload", str(run), "--gold", str(GOLD_FILE)]) == 0
        assert capsys.readouterr().err.startswith("classify: 8 of 8 gold entries sent")

    def test_names_the_gold_file_that_does_not_fit(
        self, run: Path, tmp_path: Path, monkeypatch, capsys
    ) -> None:
        gold = tmp_path / "gold.yaml"
        gold.write_text(TAG_GOLD.replace("CardStanding", "Bookshop"), encoding="utf-8")
        self._set(monkeypatch, HOST)
        capsys.readouterr()

        assert cli.main(["upload", str(run), "--gold", str(gold)]) == 2

        assert capsys.readouterr().err.startswith(f"classify: {gold}: entry ")

    def test_help_says_what_is_sent_and_where(self, capsys) -> None:
        with pytest.raises(SystemExit) as ended:
            cli.main(["upload", "--help"])
        assert ended.value.code == 0
        text = " ".join(capsys.readouterr().out.split())
        sent, _, not_sent = text.partition("Not sent:")
        parts = (
            *("class names", "labels", "band", "right or wrong", "name and version", "start"),
            *("second look", "calibrated", "whether the tool showed doubt"),
        )
        assert [part for part in parts if part not in sent] == []
        kept = ("definitions", "slots", "parents", "reasons", "descriptions", "paths", "persons")
        assert [part for part in (*kept, *VARIABLES) if part not in not_sent] == []
