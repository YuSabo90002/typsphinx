"""
Gate pinning the shape of `.github/workflows/ci.yml`'s test matrix (M014).

GitHub-hosted macOS arm64 runners are frequently never acquired, which turned whole
CI runs red although macOS never caught a unique defect. The owner ruled that the
`test` job keeps exactly one macOS lane, `Test Python 3.14 on macos-latest`, inside
the existing matrix, and that this lane alone is job-level `continue-on-error` — so a
failed or cancelled macOS job still shows its own status on the run page while the
run conclusion stays green. Every required check on `main` must keep its exact name.

This module asserts:

- **SC1:** the `test` matrix (product of `os` x `python-version`, minus `exclude`,
  with `include` applied) renders exactly the seven expected job names, and every
  combination resolves a `tox-env`.
- **SC2:** `continue-on-error` evaluates true only for the macOS combination and is
  absent or false on every other job and on every step in the workflow; no step
  swallows failure via `|| true` and the `test` job carries no job-level `if:`.
- **SC3:** the six required-check names are produced byte-identically.

Implementation: PyYAML (available transitively in the dev env) parses the workflow.
PyYAML reads the bare `on:` key as boolean True, which this gate never needs. The
only `${{ }}` expressions evaluated are `matrix.<key>` substitutions and the
`matrix.<key> == '<literal>'` comparison; any other expression form fails loudly
rather than being guessed. Vacuous-pass guards assert the file exists, parses and
the matrix is non-empty.
"""

import itertools
import re
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
CI_YML_PATH = REPO_ROOT / ".github" / "workflows" / "ci.yml"

EXPECTED_TEST_JOB_NAMES = {
    "Test Python 3.12 on ubuntu-latest",
    "Test Python 3.13 on ubuntu-latest",
    "Test Python 3.14 on ubuntu-latest",
    "Test Python 3.12 on windows-latest",
    "Test Python 3.13 on windows-latest",
    "Test Python 3.14 on windows-latest",
    "Test Python 3.14 on macos-latest",
}

REQUIRED_CHECK_NAMES = {
    "Test Python 3.12 on ubuntu-latest",
    "Test Python 3.13 on ubuntu-latest",
    "Lint and Format Check",
    "Type Check",
    "Code Coverage",
    "Build Package",
}

_SUBST_RE = re.compile(r"\$\{\{\s*matrix\.([A-Za-z0-9_-]+)\s*\}\}")
_EQ_RE = re.compile(r"^\$\{\{\s*matrix\.([A-Za-z0-9_-]+)\s*==\s*'([^']*)'\s*\}\}$")


def _load_workflow() -> dict[str, Any]:
    assert CI_YML_PATH.is_file(), (
        f"{CI_YML_PATH} is missing — the CI matrix gate would pass vacuously "
        "while no CI workflow pins the test lanes at all."
    )
    data = yaml.safe_load(CI_YML_PATH.read_text(encoding="utf-8"))
    assert isinstance(data, dict) and isinstance(data.get("jobs"), dict), (
        "ci.yml did not parse to a mapping with a `jobs` table — GitHub Actions "
        "would reject the workflow and no check would run."
    )
    return data


def _expand_matrix(matrix: dict[str, Any]) -> list[dict[str, Any]]:
    """Expand a GitHub Actions matrix the way the runner does."""
    axes = {
        key: value
        for key, value in matrix.items()
        if key not in ("include", "exclude") and isinstance(value, list)
    }
    assert axes, "test matrix declares no axes — no test job would be generated."
    keys = list(axes)
    combos = [
        dict(zip(keys, values, strict=True))
        for values in itertools.product(*(axes[k] for k in keys))
    ]
    for excl in matrix.get("exclude") or []:
        combos = [c for c in combos if not all(c.get(k) == v for k, v in excl.items())]
    for inc in matrix.get("include") or []:
        base_keys = {k: v for k, v in inc.items() if k in axes}
        extra = {k: v for k, v in inc.items() if k not in axes}
        matched = False
        for c in combos:
            if all(c.get(k) == v for k, v in base_keys.items()):
                # include never overwrites an original matrix value
                for k, v in extra.items():
                    c.setdefault(k, v)
                matched = True
        if not matched:
            combos.append(dict(inc))
    return combos


def _render(template: str, combo: dict[str, Any]) -> str:
    rendered = _SUBST_RE.sub(lambda m: str(combo[m.group(1)]), template)
    assert "${{" not in rendered, (
        f"unsupported expression in {template!r}; this gate cannot tell which "
        "check name GitHub would produce."
    )
    return rendered


def _eval_continue_on_error(value: Any, combo: dict[str, Any]) -> bool:
    if value is None or isinstance(value, bool):
        return bool(value)
    match = _EQ_RE.match(str(value).strip())
    assert match, (
        f"unsupported continue-on-error expression {value!r}; extend this gate "
        "before changing which jobs may fail without failing the run."
    )
    return str(combo.get(match.group(1))) == match.group(2)


def _test_job(workflow: dict[str, Any]) -> dict[str, Any]:
    job = workflow["jobs"].get("test")
    assert isinstance(job, dict), "ci.yml has no `test` job — no test lane runs."
    return job


def _test_combos(job: dict[str, Any]) -> list[dict[str, Any]]:
    matrix = (job.get("strategy") or {}).get("matrix")
    assert isinstance(matrix, dict), "the `test` job has no strategy.matrix."
    combos = _expand_matrix(matrix)
    assert combos, "the `test` matrix expands to zero jobs — nothing would be tested."
    return combos


def test_test_matrix_renders_exactly_seven_lanes_with_one_macos() -> None:
    job = _test_job(_load_workflow())
    combos = _test_combos(job)
    names = [_render(job["name"], c) for c in combos]
    assert len(names) == len(set(names)), (
        f"duplicate test job names {sorted(names)} — two lanes would collide on one "
        "check name."
    )
    assert set(names) == EXPECTED_TEST_JOB_NAMES, (
        "the test matrix no longer yields ubuntu/windows x py3.12-3.14 plus exactly "
        f"one macOS py3.14 lane; got {sorted(names)}, expected "
        f"{sorted(EXPECTED_TEST_JOB_NAMES)}. Extra macOS lanes reintroduce the "
        "runner-acquisition red runs; missing lanes drop coverage."
    )
    for c in combos:
        assert c.get("tox-env") == f"py{str(c['python-version']).replace('.', '')}", (
            f"matrix combination {c} does not resolve the matching tox-env — that "
            "lane would run the wrong tox environment or none."
        )
        assert (
            _render(job["runs-on"], c) == c["os"]
        ), f"runs-on for {c} does not resolve to its os label."
    for name, other in _load_workflow()["jobs"].items():
        if name == "test":
            continue
        assert "macos" not in str(other.get("runs-on", "")).lower(), (
            f"job {name!r} runs on macOS outside the test matrix — the single macOS "
            "lane must stay matrix-generated."
        )


def test_continue_on_error_is_job_level_and_macos_only() -> None:
    workflow = _load_workflow()
    job = _test_job(workflow)
    combos = _test_combos(job)
    for c in combos:
        coe = _eval_continue_on_error(job.get("continue-on-error"), c)
        expected = c["os"] == "macos-latest"
        assert coe is expected, (
            f"continue-on-error evaluates {coe} for {c}; only the macOS lane may be "
            "non-blocking — a non-blocking ubuntu/windows lane hides real failures, "
            "a blocking macOS lane turns runs red on runner shortages."
        )
    assert "if" not in job, (
        "the `test` job carries a job-level `if:` — the macOS lane must run and show "
        "its own status, not be skipped."
    )
    for name, other in workflow["jobs"].items():
        if name != "test":
            assert not other.get("continue-on-error"), (
                f"job {name!r} is continue-on-error — its failures would no longer "
                "fail the run."
            )
        for step in other.get("steps") or []:
            assert "continue-on-error" not in step, (
                f"a step in job {name!r} sets continue-on-error — step-level "
                "suppression turns a failing job green and hides the failure."
            )
            assert "|| true" not in str(
                step.get("run", "")
            ), f"a step in job {name!r} swallows its exit status with `|| true`."


def test_required_check_names_are_unchanged() -> None:
    workflow = _load_workflow()
    produced: set[str] = set()
    for name, job in workflow["jobs"].items():
        if name == "test":
            produced.update(_render(job["name"], c) for c in _test_combos(job))
        elif isinstance(job.get("name"), str) and "${{" not in job["name"]:
            produced.add(job["name"])
    missing = REQUIRED_CHECK_NAMES - produced
    assert not missing, (
        f"required checks {sorted(missing)} are no longer produced by ci.yml — "
        "branch protection on main would wait on them forever and block every merge."
    )
