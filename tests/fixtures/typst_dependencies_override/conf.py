# typst_dependencies override: deps/my-deps.typ (srcdir-relative) is copied
# byte-identical to <outdir>/_typsphinx/deps.typ in place of the generated
# default. It pins older versions on purpose.
project = "Deps Override"
author = "Test Author"
extensions = ["typsphinx"]
typst_dependencies = "deps/my-deps.typ"
