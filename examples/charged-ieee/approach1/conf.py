# Configuration file for charged-ieee example (Approach 1)
# Approach 1: Use the typst_template_function dict's "params" route for the
# complete, exclusive parameter set (D-B) -- including rich author structure.


# -- Project information -----------------------------------------------------
project = "Machine Learning Applications in Computer Vision"
copyright = "2025, John Doe"
author = "John Doe"
release = "1.0"

# -- General configuration ---------------------------------------------------
extensions = ["typsphinx"]

# -- Typst output options ----------------------------------------------------
typst_documents = [
    ("index", "paper", project, author, "typst"),
]

# -- Typst Universe package configuration ------------------------------------
# Use charged-ieee template from Typst Universe
typst_template_package = "@preview/charged-ieee:0.1.4"

# -- Author details configuration (params route) -----------------------------
# IEEE専用の設定変数
# One logical paragraph with no embedded newlines: a Typst string renders a
# newline as a hard line break, whereas approach2's content block collapses
# its source line breaks into spaces. Implicit concatenation keeps the text
# on one line so both approaches render the same abstract.
ieee_abstract = (
    "This paper presents novel approaches to machine learning "
    "applications in computer vision. We demonstrate state-of-the-art "
    "results on benchmark datasets and provide comprehensive analysis "
    "of our methodology."
)

ieee_keywords = [
    "Machine Learning",
    "Computer Vision",
    "Deep Learning",
    "Neural Networks",
]

# 著者の詳細情報（辞書形式） -- now declared directly inside
# typst_template_function["params"]["authors"] below, since CONF-10/D-F
# removed the dedicated author-details config value this example used to set
# here. A user who has named both the template function and its arguments
# has already made a more specific decision than either (D-B), so rich
# author structure lives on this route now.
ieee_authors = [
    {
        "name": "John Doe",
        "department": "Computer Science",
        "organization": "Massachusetts Institute of Technology",
        "location": "Cambridge, MA",
        "email": "john.doe@mit.edu",
    },
]

# テンプレート関数とパラメータの統合設定（辞書形式）
# 通常のPython変数参照で他の設定値を再利用
#
# NOTE: no citation-source ("refs.bib"-style) parameter here. The package-only
# path (typst_template_package, no typst_template) has no asset-copying mechanism to
# place a supporting file next to the emitted .typ -- the bundle copy that
# ships every used registry key's template directory wholesale to the output
# tree skips any key whose entry carries a package and no template, so a
# parameter naming such a file would point at a path that never resolves. A
# template parameter naming a file path must refer to a file the build
# itself produces in the output directory.
typst_template_function = {
    "name": "ieee",
    "params": {
        "title": project,
        "abstract": ieee_abstract,
        "index-terms": ieee_keywords,
        "paper-size": "a4",
        "authors": ieee_authors,
    },
}
