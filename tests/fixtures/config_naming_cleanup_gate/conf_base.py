# Shared base configuration for tests/test_config_naming_cleanup_gate.py.
#
# The gate assembles each case's conf.py as this file's text followed by one
# case-specific tail (the template-package name under test, or a removed
# value), so every case builds the SAME project and only the line under test
# differs. No Typst package is ever downloaded: the gate drives `-b typst`
# and asserts on the emitted .typ files and the build's warning lines.

project = "Config Naming Cleanup Gate"
author = "Test Author"
release = "1.0.0"
copyright = "2026, Test Author"

extensions = ["typsphinx"]

typst_documents = [
    ("index", "manual", "Config Naming Cleanup Gate", "Test Author"),
]
