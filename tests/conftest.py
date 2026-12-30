import shutil
import sys
from importlib import import_module
from pathlib import Path
from types import SimpleNamespace

import pytest
from hypothesis import settings

# The tester's profile (`epic-delivery` team-and-briefs), as the scaffold's conftest defines it.
settings.register_profile("tester", max_examples=1000, deadline=None)

# Make the repo root importable so `import tools.repo_lint` works from anywhere.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# A scenario input with its own `tests` package is another project's suite, and its name shadows ours.
collect_ignore = ["scenarios/meaningfy-building/epic-delivery/tester-survivor-rows/input"]

# On sys.path only once a test of concept-classification is collected.
CLASSIFIER_SCRIPTS = str(Path(__file__).parents[1] / "skills/concept-classification/scripts")


@pytest.fixture(autouse=True)
def no_real_claude():
    """Fail a test that reaches the real `claude` command, which would spend the subscription.

    Only the name `subprocess` inside the one module that starts it is replaced, so no other test
    is changed. It fails at the end too, for a refusal that a thread or the code has swallowed.
    """
    if CLASSIFIER_SCRIPTS not in sys.path:
        yield []
        return
    module = import_module("classifier.adapters.claude_cli_answerer")
    started = []

    def refuse(args, **_):
        started.append(args[0])
        pytest.fail("a test reached the real `claude`: replace the starter function")

    real = module.subprocess
    module.subprocess = SimpleNamespace(**{**vars(real), "run": refuse, "Popen": refuse})
    try:
        yield started
    finally:
        module.subprocess = real
    assert not started, "a test reached the real `claude`: replace the starter function"


@pytest.fixture(autouse=True)
def no_real_langfuse():
    """Fail a test whose upload reaches a server that the test itself has not started.

    Only the name `build_opener` inside the one module that sends is replaced. A test puts the
    `scheme://host:port` of its own server in `allowed`.
    """
    guard = SimpleNamespace(allowed=set(), reached=[])
    if CLASSIFIER_SCRIPTS not in sys.path:
        yield guard
        return
    module = import_module("classifier.adapters.langfuse_upload")
    real = module.build_opener

    def build_guarded(*handlers):
        def open_allowed(request, **options):
            if f"{request.type}://{request.host}" not in guard.allowed:
                guard.reached.append(request.full_url)
                pytest.fail("a test reached the network: replace the function that sends")
            return real(*handlers).open(request, **options)

        return SimpleNamespace(open=open_allowed)

    module.build_opener = build_guarded
    try:
        yield guard
    finally:
        module.build_opener = real
    assert not guard.reached, "a test reached the network: replace the function that sends"


@pytest.fixture(scope="session")
def roadmap_site(tmp_path_factory):
    """A folder with `skillery_roadmap` laid out as the wheel does (CI installs no wheel)."""
    root = Path(__file__).resolve().parents[1]
    site = tmp_path_factory.mktemp("site")
    shutil.copytree(
        root / "tools" / "roadmap",
        site / "skillery_roadmap",
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    shutil.copytree(root / "openspec" / "schemas", site / "skillery_roadmap" / "schemas")
    return site
