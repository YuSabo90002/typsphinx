"""Test-only Sphinx extension: a body node type with no Typst visitor.

``warn_block`` registers only an HTML visitor, so the Typst translator reaches
``unknown_visit`` for it. Two instances reach the writer:

- ``.. warnline:: <word>`` creates one carrying its source and line, so the
  warning is located at ``index.rst:<line>``;
- a ``doctree-resolved`` handler appends one to the end of the document root
  with neither source nor line (docutils parsing would otherwise stamp a line
  on directive output), so the location lookup falls back to the document's
  source: the file only, no line number.
"""

from docutils import nodes
from docutils.parsers.rst import Directive


class warn_block(nodes.General, nodes.TextElement):  # noqa: N801
    """Body-level node type deliberately left without a Typst visitor."""


def _visit_html(self, node):
    pass


def _depart_html(self, node):
    pass


class WarnLineDirective(Directive):
    required_arguments = 1

    def run(self):
        node = warn_block()
        node += nodes.Text(f"{self.arguments[0]}-text")
        node.source, node.line = self.state_machine.get_source_and_line(self.lineno)
        return [node]


def _append_lineless(app, doctree, docname):
    node = warn_block()
    node += nodes.Text("unlocated-text")
    assert node.source is None and node.line is None
    doctree.append(node)


def setup(app):
    app.add_node(warn_block, html=(_visit_html, _depart_html))
    app.add_directive("warnline", WarnLineDirective)
    app.connect("doctree-resolved", _append_lineless)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
