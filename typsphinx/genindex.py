"""
The index of the PDF: ``<outdir>/_typsphinx/index.typ``.

Sphinx composes the index of the whole project, sorted and grouped as in the HTML output.
Typst knows the page numbers, and which documents are in a PDF. So the file holds all
entries together with ``typsphinx-index()``, which prints those that have a target in
the PDF. A template calls the function where the index belongs, like ``outline()``.
"""

from collections.abc import Iterable
from typing import Any, cast

from sphinx.builders import Builder
from sphinx.environment import BuildEnvironment
from sphinx.environment.adapters.indexentries import IndexEntries
from sphinx.locale import _
from sphinx.util.index_entries import split_index_msg

from typsphinx.translator import TypstTranslator, escape_typst_string

#: Basename of the generated file, next to ``deps.typ``.
INDEX_FILENAME = "index.typ"

#: Root-absolute Typst import path of the file (compile root = outdir).
INDEX_IMPORT_PATH = "/_typsphinx/index.typ"

#: Name of the function that prints the index.
INDEX_FUNCTION_NAME = "typsphinx-index"

# An entry has labels in `targets` and `main` (page number in bold). `see` has the parts of
# the text, of which the second is the other entry, and labels that only tell whether the
# reference is in this PDF.
#
# The layout follows the LaTeX output of Sphinx. Names of objects can be wider than a
# column, so they can break behind a separator, at a zero-width space.
#
# `level: 1` keeps the heading independent of `set heading(offset: ..)`.
_INDEX_FUNCTION = rf"""#let {INDEX_FUNCTION_NAME}(title: default-title, columns: 2) = context {{
  let locate(names) = names.map(name => query(label(name))).flatten().map(it => it.location())

  let breakable(string) = text(string.replace(
    regex("([\\p{{L}}\\p{{N}}][._:/]+)([\\p{{L}}\\p{{N}}])"),
    it => it.captures.join("\u{{200B}}"),
  ))

  // The explanation at the end, as in "f() (in module m)", is in italics.
  let name(string) = {{
    let parts = string.match(regex("^(.+) \\(([^()]*)\\)$"))
    if parts == none {{ return breakable(string) }}
    let (head, extra) = parts.captures
    breakable(head) + " (" + emph(breakable(extra)) + ")"
  }}

  // The text with its page numbers, or none if nothing of it is in this PDF.
  let line(item) = {{
    let main = locate(item.at("main", default: ()))
    let pages = main.map(it => it.page())
    let places = main + locate(item.at("targets", default: ()))
    places = places.dedup(key: it => it.page())
    let numbers = places.sorted(key: it => it.page()).map(it => {{
      let numbering = it.page-numbering()
      if numbering == none {{ numbering = "1" }}
      let number = counter(page).display(numbering, at: it)
      link(it, if it.page() in pages {{ strong(number) }} else {{ number }})
    }})
    let see = item.at("see", default: ()).filter(it => locate(it.labels).len() > 0)
    see = see.map(it => {{
      let (before, other, after) = it.text
      emph(before) + breakable(other) + emph(after)
    }})
    if numbers.len() + see.len() > 0 {{
      (name(item.text), ..numbers, ..see).join(", ")
    }}
  }}

  let row(indent, body) = block(
    above: 0.65em,
    below: 0.65em,
    inset: (left: indent),
    par(hanging-indent: 2em, first-line-indent: 0pt, justify: false, body),
  )

  let groups = ()
  for (letter, items) in entries {{
    let rows = ()
    for item in items {{
      let head = line(item)
      let subs = item.at("subs", default: ()).map(line).filter(it => it != none)
      if head == none and subs.len() == 0 {{ continue }}
      rows.push(row(0em, if head == none {{ name(item.text) }} else {{ head }}))
      rows += subs.map(row.with(1em))
    }}
    if rows.len() > 0 {{
      let heading = text(size: 1.2em, strong(letter))
      groups.push(block(above: 1.5em, below: 0.8em, sticky: true, heading) + rows.join())
    }}
  }}

  if groups.len() > 0 {{
    pagebreak(weak: true)
    if title != none {{ heading(level: 1, numbering: none, title) }}
    block(above: 1.2em, std.columns(columns, groups.join()))
  }}
}}
"""


class _DocumentNumbers:
    """
    Stands in for the builder in ``create_index()``, which only asks for URIs.

    The number of the document makes ``<number>#<id>`` safe to split, whatever
    characters the docname and the id have.
    """

    def __init__(self, docnames: list[str]) -> None:
        self.numbers = {docname: str(i) for i, docname in enumerate(docnames)}

    def get_relative_uri(self, from_: str, to: str, typ: str | None = None) -> str:
        """Return the number of the document ``to``."""
        return self.numbers[to]


def _string(text: str) -> str:
    return f'"{escape_typst_string(text)}"'


def _array(items: Iterable[str]) -> str:
    # The comma behind the last item makes one item an array as well.
    return f"({' '.join(f'{item},' for item in items)})"


def _label(docname: str, target_id: str) -> str:
    """Return the label of an id, as in ``TypstTranslator._namespace_label``."""
    return TypstTranslator._sanitize_label(f"{docname}:{target_id}")


def _see_references(env: BuildEnvironment) -> dict[str, dict[str, str]]:
    """
    Return ``see`` and ``seealso`` of each entry.

    ``create_index()`` makes them subentries without a target.

    Returns:
        For each entry, the text of the subentry and what is written instead.
    """
    found: dict[tuple[str, str], tuple[list[str], list[str]]] = {}
    for docname, entries in env.domains.index_domain.entries.items():
        for entry_type, value, target_id, _main, _key in entries:
            if entry_type not in ("see", "seealso"):
                continue
            try:
                word, other = split_index_msg(entry_type, value)
            except ValueError:
                # create_index() warns.
                continue
            text = _("see %s") if entry_type == "see" else _("see also %s")
            before, _sep, after = text.partition("%s")
            parts = [before, other, after]
            _parts, labels = found.setdefault((word, text % other), (parts, []))
            labels.append(_label(docname, target_id))

    references: dict[str, dict[str, str]] = {}
    for (word, text), (parts, labels) in found.items():
        item = f"(text: {_array(map(_string, parts))}, labels: {_array(map(_string, labels))})"
        references.setdefault(word, {})[text] = item
    return references


def render_index(env: BuildEnvironment) -> str:
    """
    Return the text of ``index.typ``.

    Args:
        env: The environment, after all documents are read.

    Returns:
        The entries of the project and the function that prints them.
    """
    docnames = list(env.domains.index_domain.entries)
    see_references = _see_references(env)

    def item(text: str, targets: list[Any], see: list[str], subs: list[str]) -> str:
        labels: dict[str, list[str]] = {"targets": [], "main": []}
        for main, uri in targets:
            number, target_id = uri.split("#", 1)
            label = _label(docnames[int(number)], target_id)
            labels["main" if main else "targets"].append(label)
        fields = [f"text: {_string(text)}"]
        for name, values in labels.items():
            if values:
                fields.append(f"{name}: {_array([_string(v) for v in values])}")
        if see:
            fields.append(f"see: {_array(see)}")
        if subs:
            fields.append(f"subs: {_array(subs)}")
        return f"({', '.join(fields)})"

    lines = [
        "// Generated by typsphinx: the index entries of the project, and the function",
        "// that prints those of one PDF.",
        f"#let default-title = {_string(_('Index'))}",
        "#let entries = (",
    ]
    # Without the grouping of `f() (in module a)` and `f() (in module b)`: Sphinx puts
    # the second below the first, which can be missing in a PDF.
    builder = cast(Builder, _DocumentNumbers(docnames))
    for letter, items in IndexEntries(env).create_index(builder, group_entries=False):
        lines.append(f"  ({_string(letter)}, (")
        for word, (targets, subs, _key) in items:
            references = see_references.get(word, {})
            see = []
            sub_items = []
            for text, sub_targets in subs:
                if text in references:
                    see.append(references[text])
                if sub_targets:
                    sub_items.append(item(text, sub_targets, [], []))
            lines.append(f"    {item(word, targets, see, sub_items)},")
        lines.append("  )),")
    lines += [")", ""]
    return "\n".join(lines) + "\n" + _INDEX_FUNCTION
