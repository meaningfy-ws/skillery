"""Check the constraints of the frameworks between each class and its direct parents."""

from collections import defaultdict
from collections.abc import Mapping, Sequence

from classifier.domain.framework import Constraint, ConstraintKind, Framework
from classifier.domain.results import (
    WEAK,
    ConstraintCheck,
    Finding,
    NotChecked,
    ResultKey,
    ResultLine,
    TagLine,
)
from classifier.domain.settings import ClassInfo


def check_constraints(
    lines: Sequence[ResultLine], classes: Sequence[ClassInfo], frameworks: Sequence[Framework]
) -> tuple[ConstraintCheck, ...]:
    """One check per framework that has constraints; it changes no result.

    `classes` are those of the run, with the parents it recorded. The mode `walk` gives no band, and
    its results are not checked.
    """
    judged = {line.key: line for line in lines if line.band}
    if not judged:
        return ()
    return tuple(
        _check(framework, judged, classes) for framework in frameworks if framework.constraints
    )


def _check(
    framework: Framework, lines: Mapping[ResultKey, ResultLine], classes: Sequence[ClassInfo]
) -> ConstraintCheck:
    modules = defaultdict(list)
    for about in classes:
        modules[about.name].append(about.module)
    checked, findings, not_checked = 0, [], []
    for about in classes:
        line = lines[about.name, about.module, framework.id]
        for parent in dict.fromkeys(about.parents):
            found = _nearest(about.module, modules.get(parent, []))
            if len(found) == 1:
                above = lines[parent, found[0], framework.id]
                findings += _findings(framework, line, above)
                reason = _unanswered(framework, line, above)
            else:
                reason = _reason(found)
            if reason:
                not_checked.append(NotChecked(about.name, about.module, parent, reason))
            else:
                checked += 1
    return ConstraintCheck(framework.id, checked, tuple(findings), tuple(not_checked))


def _nearest(module: str, defined_in: Sequence[str]) -> Sequence[str]:
    """The modules a parent may be of: that of the class itself wins over every other."""
    return [module] if module in defined_in else defined_in


def _reason(defined_in: Sequence[str]) -> str:
    if defined_in:
        return f"several modules define the parent: {', '.join(sorted(defined_in))}"
    return "the parent is not among the classes of the run"


def _unanswered(framework: Framework, line: ResultLine, parent: ResultLine) -> str:
    """Names each result that a constraint looks at and no answer is behind; empty without one."""
    parts = []
    for tag in dict.fromkeys(map(_tag, framework.constraints)):
        results = {"the class": _result(line, tag), "the parent": _result(parent, tag)}
        failed = [whose for whose, result in results.items() if result.failed]
        if failed:
            parts.append(f"{tag or 'the category'} of {' and '.join(failed)}")
    return f"no answer is behind {', '.join(parts)}" if parts else ""


def _findings(framework: Framework, line: ResultLine, parent: ResultLine) -> list[Finding]:
    groups = {category.id: category.group for category in framework.categories}
    findings = []
    for rule in framework.constraints:
        tag = _tag(rule)
        own, above = _result(line, tag), _result(parent, tag)
        if own.failed or above.failed:
            continue
        # the mode `tree` always gives a best value; only a framework without a tree has no category
        if own.best and above.best and _is_broken(rule, groups, own.best, above.best):
            findings.append(
                Finding(
                    label=line.label,
                    module=line.module,
                    parent=parent.label,
                    parent_module=parent.module,
                    tag=tag,
                    best=own.best,
                    parent_best=above.best,
                    message=rule.message,
                    mistake_type=rule.mistake_type,
                    in_doubt=WEAK in (own.band, above.band),
                )
            )
    return findings


def _tag(rule: Constraint) -> str | None:
    """The tag that the constraint is over; None: over the categories."""
    return None if rule.kind == ConstraintKind.BRANCH_CONFLICT else rule.tag


def _result(line: ResultLine, tag: str | None) -> ResultLine | TagLine:
    """What a constraint looks at: the tag it is over, or the whole line."""
    return line.tags[tag] if tag else line


def _is_broken(rule: Constraint, groups: Mapping[str, str], own: str, above: str) -> bool:
    """`own` and `above` are category ids, or values of the tag the constraint is over."""
    if rule.kind == ConstraintKind.BRANCH_CONFLICT:
        return groups[own] != groups[above]
    if rule.kind == ConstraintKind.INHERITED:
        return above in rule.parent_values and own != above
    parents, children = (
        (rule.parent_values, rule.child_values)
        if rule.tag
        else (rule.parent_categories, rule.child_categories)
    )
    return above in parents and own in children
