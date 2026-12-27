# Synthesis

<!-- Quick lane: research and decide skipped (INTENT.md Lane: quick). Settled-only synthesis written by plan. -->

## Settled

- Versions — mitex 0.2.8, diagraph 0.3.8, gentle-clues 1.3.3; codly and codly-languages are the latest (evidence-codebase.md, "Part A changes very little in the output").
- Tests — versions come from `DEFAULT_PACKAGES`; names, order, import lines and the documentation table stay written out (evidence-codebase.md, "Which places name a version").
- Renovate — two regex managers, `enabledManagers` limited to them, no `extends`, one pull request per package; Dependabot unchanged (INTENT.md SC4 and Scope: out; evidence-codebase.md, "The Renovate config is small and proven locally").
- Windows — a fetch in `pytest_sessionstart`, one package after another, with retries; not a workflow step, lock or cache action (evidence-codebase.md, "The fix is a fetch before the workers start").
- Windows proof — run 52081651553 with the prototype: without the fetch about 20 of 18,300 simultaneous builds failed, and one of two repeat jobs; with it 50 of 50 repeats passed, and in all four shard runs the package lists before and after the tests were equal. Its only failures were tests about `ci.yml`, which the probe had replaced.
- Changelog gate — `[Unreleased]` must keep the planned items and may hold more (INTENT.md SC8).

## For the planner

- **Walking skeleton**: one task; the updates, the version-free tests, Renovate and the fetch share files and tests.
- **Pitfalls → tasks**: derived versions must not make a gate compare the module with itself (T001); the prototype has no PDF test for the norms and `gather*` (T001); old pins in fixtures are intended (T001); the final code needs its own Windows run, which the orchestrator starts (T001).
