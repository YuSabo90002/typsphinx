# Synthesis

<!-- Quick lane: research and decide skipped (INTENT.md Lane: quick). Settled-only synthesis written by plan. -->

## Settled

- Tool — `sphinxext-opengraph`, tried at 0.13.0 on the real docs: correct absolute URLs per language, no new warnings, PDF text unchanged, no matplotlib needed (evidence-codebase.md trial T1; INTENT.md Scope in).
- Site URL — `ogp_site_url` stays unset, so the extension takes `READTHEDOCS_CANONICAL_URL`; no language or version is written into `conf.py` (INTENT.md Constraints).
- Image — one static PNG, white draft "a", reached through `html_static_path`, for all pages and both languages (INTENT.md SC3).
- X card — `ogp_custom_meta_tags` carries `twitter:card`, because the extension writes it only for generated cards (INTENT.md SC1; evidence-codebase.md).
- Descriptions — the extension's automatic ones (INTENT.md Scope out).
- Doc fix — `typsphinx/templates/README.md`, DOCS-AUDIT queue 5 (INTENT.md SC5).

## For the planner

- **Walking skeleton**: one task adds the dependency, the settings, the image with its source, a gate, and the README correction.
- **Pitfalls → tasks**: a missing image or static path gives no warning, so only a test catches it (T001); builds without the Read the Docs variables emit relative URLs, so the gate must set them (T001); four gates that build the real docs must skip where the new module is missing (T001).
