"""
Gate pinning where the test suite runs: `ci.yml` and `macos.yml`.

GitHub often assigns no runner to a hosted macOS job. Such a job is cancelled, and
the run ends as `failure` even when the job is `continue-on-error`. macOS therefore
has its own workflow, which runs once a week and on manual dispatch, so that a
missing runner never turns a CI run red. Everything in `ci.yml` is blocking.

This module asserts:

- `ci.yml`: the `test` matrix (product of `os` x `python-version`, minus `exclude`,
  with `include` applied) renders exactly the six ubuntu/windows x Python 3.12-3.14
  job names, and every combination resolves its `tox-env`. No job runs on macOS, no
  job or step is `continue-on-error`, no step swallows failure via `|| true`, and
  the `test` job carries no job-level `if:`.
- `ci.yml` produces the six required-check names of `main` byte-identically.
- `macos.yml`: the triggers are exactly one weekly schedule, at another time than
  `drift.yml`, and `workflow_dispatch`. Its one job runs the steps of the CI `test`
  job on `macos-latest` with Python 3.14, read-only and not `continue-on-error`.

Implementation: PyYAML (available transitively in the dev env) parses the workflows.
It reads the bare `on:` key as boolean True. The only `${{ }}` expressions evaluated
are `matrix.<key>` substitutions; any other expression form fails loudly rather than
being guessed. Vacuous-pass guards assert each file exists, parses and the matrix is
non-empty.
"""

import itertools
import re
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS_DIR = REPO_ROOT / ".github" / "workflows"

EXPECTED_TEST_JOB_NAMES = {
    "Test Python 3.12 on ubuntu-latest",
    "Test Python 3.13 on ubuntu-latest",
    "Test Python 3.14 on ubuntu-latest",
    "Test Python 3.12 on windows-latest",
    "Test Python 3.13 on windows-latest",
    "Test Python 3.14 on windows-latest",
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


def _load_workflow(filename: str) -> dict[Any, Any]:
    path = WORKFLOWS_DIR / filename
    assert path.is_file(), f"{path} is missing — the test lanes it runs are gone."
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict) and isinstance(data.get("jobs"), dict), (
        f"{filename} did not parse to a mapping with a `jobs` table — GitHub Actions "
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


def _render_all(value: Any, combo: dict[str, Any]) -> Any:
    """Render every string inside a parsed YAML value."""
    if isinstance(value, dict):
        return {k: _render_all(v, combo) for k, v in value.items()}
    if isinstance(value, list):
        return [_render_all(v, combo) for v in value]
    return _render(value, combo) if isinstance(value, str) else value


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


def test_test_matrix_renders_exactly_six_ubuntu_and_windows_lanes() -> None:
    job = _test_job(_load_workflow("ci.yml"))
    combos = _test_combos(job)
    names = [_render(job["name"], c) for c in combos]
    assert len(names) == len(set(names)), (
        f"duplicate test job names {sorted(names)} — two lanes would collide on one "
        "check name."
    )
    assert set(names) == EXPECTED_TEST_JOB_NAMES, (
        "the test matrix no longer yields exactly ubuntu/windows x py3.12-3.14; got "
        f"{sorted(names)}, expected {sorted(EXPECTED_TEST_JOB_NAMES)}. macOS belongs "
        "in macos.yml; missing lanes drop coverage."
    )
    for c in combos:
        assert c.get("tox-env") == f"py{str(c['python-version']).replace('.', '')}", (
            f"matrix combination {c} does not resolve the matching tox-env — that "
            "lane would run the wrong tox environment or none."
        )
        assert (
            _render(job["runs-on"], c) == c["os"]
        ), f"runs-on for {c} does not resolve to its os label."


def test_no_ci_job_runs_on_macos() -> None:
    for name, job in _load_workflow("ci.yml")["jobs"].items():
        matrix = (job.get("strategy") or {}).get("matrix")
        for c in _expand_matrix(matrix) if matrix else [{}]:
            runs_on = str(_render_all(job.get("runs-on"), c))
            assert "macos" not in runs_on.lower(), (
                f"job {name!r} runs on {runs_on} — a macOS job that never gets a "
                "runner fails the whole CI run; it belongs in macos.yml."
            )


def test_every_ci_job_is_blocking() -> None:
    workflow = _load_workflow("ci.yml")
    assert "if" not in _test_job(workflow), (
        "the `test` job carries a job-level `if:` — a skipped lane reports success "
        "without running the tests."
    )
    for name, job in workflow["jobs"].items():
        assert not job.get("continue-on-error"), (
            f"job {name!r} is continue-on-error — its failures would no longer "
            "fail the run."
        )
        for step in job.get("steps") or []:
            assert "continue-on-error" not in step, (
                f"a step in job {name!r} sets continue-on-error — step-level "
                "suppression turns a failing job green and hides the failure."
            )
            assert "|| true" not in str(
                step.get("run", "")
            ), f"a step in job {name!r} swallows its exit status with `|| true`."


def test_required_check_names_are_unchanged() -> None:
    workflow = _load_workflow("ci.yml")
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


def test_macos_workflow_runs_only_weekly_and_on_dispatch() -> None:
    triggers = _load_workflow("macos.yml")[True]
    assert isinstance(triggers, dict) and set(triggers) == {
        "schedule",
        "workflow_dispatch",
    }, (
        f"macos.yml triggers are {triggers!r}; on any event but schedule and "
        "workflow_dispatch a missing macOS runner marks pushes or pull requests red."
    )
    crons = [entry["cron"] for entry in triggers["schedule"]]
    assert len(crons) == 1 and re.fullmatch(
        r"\d+ \d+ \* \* [0-6]", crons[0]
    ), f"macos.yml schedule {crons} is not one run a week."
    drift_schedule = _load_workflow("drift.yml")[True]["schedule"]
    assert crons[0] not in [
        entry["cron"] for entry in drift_schedule
    ], "macos.yml and drift.yml start at the same minute."


def test_macos_workflow_runs_the_ci_test_steps_on_python_314() -> None:
    workflow = _load_workflow("macos.yml")
    assert workflow.get("permissions") == {
        "contents": "read"
    }, "macos.yml only checks out and tests; it needs no other permission."
    assert len(workflow["jobs"]) == 1, "macos.yml must have exactly one job."
    (job,) = workflow["jobs"].values()
    assert job["runs-on"] == "macos-latest"
    assert job["name"] == "Test Python 3.14 on macos-latest"
    assert not {"if", "strategy", "continue-on-error", "permissions"} & set(job), (
        "the macOS job must be one plain lane that always runs, shows its failures "
        "and gets no extra permissions."
    )
    commands = [step.get("run") for step in job["steps"]]
    assert "uv python install 3.14" in commands
    assert "uv run tox -e py314" in commands
    lane = {"os": "macos-latest", "python-version": "3.14", "tox-env": "py314"}
    ci_steps = _test_job(_load_workflow("ci.yml"))["steps"]
    assert job["steps"] == _render_all(
        ci_steps, lane
    ), "the macos.yml steps differ from the ci.yml `test` steps; change both."
