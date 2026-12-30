"""Text of the fixes of the change head-to-tail-flow, compared with whitespace collapsed."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DISCOVERY = "skills/product-discovery/SKILL.md"
INDEX_PAGE = "skills/architecture/references/architecture-index-page.md"
PAGE_TEMPLATE = (
    "skills/project-setup/assets/templates/architecture/modules/architecture/pages/index.adoc"
)
SHAPING = "skills/epic-planning/SKILL.md"
ARCHITECTURE = "skills/architecture/SKILL.md"
CHECKLIST = "skills/clarity-gate/references/clarity-gate-checklist.md"
CONVERSATION = "skills/live-conversation/SKILL.md"
GUARDRAILS = "skills/project-setup/references/architecture-guardrails.md"


def _collapsed(path):
    return " ".join((ROOT / path).read_text(encoding="utf-8").split())


def test_what_is_out_of_scope_is_not_offered_again():
    text = _collapsed("skills/architecture/references/business-requirements-to-architecture.md")

    assert (
        "## Questions to ask Ask only what no story file, planned or present record row, or message "
        "answers. What the person put out of scope holds as they said it: never add a limit they did "
        'not state ("for the trial"), ask it again or offer it as an option; what they postponed '
        "stays closed until then. Where it leaves a gap, state the gap and ask how to fill it within "
        "the scope. | Area |"
    ) in text


def test_a_told_topic_is_not_asked_in_the_round():
    text = _collapsed(DISCOVERY)

    assert (
        "send one message, asked and worded as `live-conversation` says, with only what neither they "
        "nor the person's messages so far answer. Before you write the round, list for yourself the "
        "claims those messages give and strike every question, or part of one, that a claim answers; "
        'the claim goes into the read-back. With "what hurts" told, ask how it is done today but '
        "not where it goes wrong; the other open topics stay:"
    ) in text
    assert "how it is done today; what hurts;" in text
    assert "today and what hurts" not in text
    assert "with only what they do not answer" not in text


def test_a_confirmed_claim_is_not_asked_again_before_the_fate_question():
    text = _collapsed(DISCOVERY)

    assert (
        "1. Show what each row records (screen row, use case text, ADR text) as "
        "`living-specification`'s *Read-back* says. A row whose content the read-back or an accepted "
        "screen, with the choices made on it, confirmed is agreed: do not ask again. Ask only "
        "about what a text says that neither confirmed. Rows and questions go in step 2's message; "
        "its answer counts as the reading, except of a row whose question stays open."
    ) in text
    assert "note which rows they read and agree with" not in text


def test_the_architecture_page_does_not_write_a_recorded_fact_again():
    text = _collapsed(INDEX_PAGE)

    assert (
        "1. **Summary.** The use cases delivered, by id, not the purpose again; what changed from the "
        "earlier plan, each change linked to its ADR. 2. **Scope.** In scope as a table: service, what "
        "the user can do, use cases. Out of scope: one line naming the change whose story file or "
        "No-gos lists it, then only what no record holds yet; a postponed item says where it goes."
    ) in text
    assert "Out of scope as a short list" not in text


def test_a_scaffolded_architecture_page_asks_for_no_recorded_fact_again():
    text = _collapsed(PAGE_TEMPLATE)

    assert (
        "// The use cases delivered, by id, not the purpose again; what changed from the earlier "
        "plan, each // change linked to its decision record."
    ) in text
    assert (
        "*Out of scope*: one line naming the change whose story file or No-gos lists it, then only "
        "what no record holds yet; a postponed item says where it goes."
    ) in text
    assert "what this iteration delivers" not in text
    assert "capabilities deliberately left out" not in text


def test_shaping_does_not_ask_what_is_already_answered():
    assert (
        "Ask nothing that a message, seed, story file or planned or present record row already "
        "answers: take it and name its source. A draft row is no answer yet."
    ) in _collapsed(CONVERSATION)
    assert (
        "Never ask what is already answered (`live-conversation`, *A message that waits*)."
        in _collapsed(SHAPING)
    )


def test_a_recorded_no_go_is_cited():
    text = _collapsed(SHAPING)

    assert (
        "one already recorded is cited by the change whose story file or No-gos lists it, not rewritten"
    ) in text


def test_a_waiting_message_says_what_comes_next():
    """One home, `live-conversation`; shaping and discovery cite it and do not restate it."""
    rule = "says where the work stands, what comes next and the options"

    assert f"Every message that waits for the person {rule}" in _collapsed(CONVERSATION)
    assert ("in the form of `live-conversation`, *A message that waits* included.") in _collapsed(
        SHAPING
    )
    assert (
        "**Every message that waits for the person** follows `live-conversation`, *A message that "
        "waits*: the round, the read-back, a blocking question, a screen, the approval, the fate "
        "question and a resume."
    ) in _collapsed(DISCOVERY)
    for owner in (SHAPING, DISCOVERY):
        assert "stands, what comes next and the options" not in _collapsed(owner), owner


def test_a_question_can_be_answered_from_itself():
    """Issue 1149. One home, `live-conversation`; planning cites it for its rounds."""
    conversation = _collapsed(CONVERSATION)
    shaping = _collapsed(SHAPING)

    assert "## A question that stands alone" in conversation
    assert "what the choice changes, and what happens on each answer" in conversation
    assert "blob/<commit>/<file>?plain=1#L<from>-L<to>" in conversation
    assert "**Nothing to link to.**" in conversation
    assert "**Relaying a round.**" in conversation
    assert shaping.count("*A question that stands alone*") == 2
    assert "permalink" not in shaping


def test_every_module_and_http_server_has_a_row():
    text = _collapsed(INDEX_PAGE)

    assert (
        "**Rows.** A change plans each missing row. `components.csv`: list the product package's "
        "folder, then one row per module or package directly in it (not `__init__.py`), an empty one too. "
        "The start command `__main__.py` gets a row with no `package`. `contracts.csv`: one "
        "per HTTP server (no specification: `file` empty, `guarded_by` still due)."
    ) in text


def test_the_walkthrough_checks_each_driver_against_the_decisions():
    text = _collapsed(INDEX_PAGE)

    assert "Then check that each driver is met by a decision." in text


def test_the_records_rule_points_to_the_rows_a_change_plans():
    lines = (ROOT / ARCHITECTURE).read_text(encoding="utf-8").splitlines()
    records = next(line for line in lines if line.startswith("**Records.**"))

    assert (
        "Read `references/architecture-index-page.md` when adding a module or server: it adds the "
        "*Rows* rule."
    ) in records


def test_planning_lists_the_architecture_rows_and_the_gate_looks_for_them():
    step = _collapsed(SHAPING).split("6. **Derive the PLAN**", 1)[1].split("7. **Attack", 1)[0]
    item = next(
        line
        for line in (ROOT / CHECKLIST).read_text(encoding="utf-8").splitlines()
        if line.startswith("14. ")
    )

    assert (
        "**Architecture rows.** With `components.csv` in `architecture/`, read *Rows* (`architecture`, "
        "`references/architecture-index-page.md`), then name under *Records touched* each component and "
        "interface the change adds, changes or removes, with its row's id, or what writes or deletes "
        "the row: a task, or an architecture change if this one is `development` (`make check-fit`)."
    ) in step
    assert (
        "with a `components.csv`, a touched component or interface (`architecture`, *Rows*) with no "
        "row or row writer under *Records touched*."
    ) in item


def test_a_refused_hand_written_importlinter_is_replaced_in_the_same_change():
    assert (
        "Once a planned or present row has a `package`, the layer check refuses a hand-written "
        "`.importlinter`: `project-setup`, `references/architecture-guardrails.md`, says how to replace it "
        "in the same change."
    ) in _collapsed(INDEX_PAGE)
    assert (
        "A hand-written file is refused: in one change move its rules to the table, run with "
        "`OVERWRITE=1` and name `.importlinter` in a decision line. Ask before a rule the table "
        "cannot hold is lost."
    ) in _collapsed(GUARDRAILS)


def test_the_seed_of_a_promotion_asks_nothing_already_confirmed():
    text = _collapsed(DISCOVERY)

    assert (
        "[the seed form](assets/prototype-seed.md), then delete the rest of `prototype/`, never "
        "`prototype/model/`. Say in the next message what the seed holds: what is confirmed, and what "
        "you derived and nobody has read, the domain interfaces. Ask the business user only about the "
        "derived part and a new point; only their explicit yes fills the seed's `## Approval`."
    ) in text
    assert "read it back, then delete" not in text
    assert "all of it is confirmed" not in text


def test_shaping_states_a_known_check_and_does_not_ask_about_it():
    text = _collapsed(SHAPING)

    assert (
        "This holds for the interviews below too: list the known checks and invariants as taken, with "
        'no question on them, never "what is wrong or missing?"; beside each list ask one open '
        "question, in the same message, for what you do not know. Rounds"
    ) in text
