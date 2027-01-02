"""
The numbers of captions, as ``numfig_secnum_depth`` and ``numfig_format`` say.

With ``numfig = True``, :func:`render_caption_rules` adds a numbering and a supplement for
figures to ``style.typ``. Every wrapper applies that file before the template, so a
template that sets ``figure.numbering`` or ``figure.supplement`` keeps control.

This module is a leaf: it imports nothing from the rest of typsphinx.
"""

import json
from typing import Any, NamedTuple

#: The kinds of figures that Sphinx numbers: figtype -> ``figure.kind`` in Typst.
FIGURE_KINDS = {"figure": "image", "table": "table", "code-block": "raw"}

#: Name of the show function in ``style.typ``.
CAPTION_FUNCTION_NAME = "typsphinx-captions"


class CaptionFormat(NamedTuple):
    """
    The text around the number of a caption, from ``numfig_format``.

    Typst puts a space between the supplement and the number. So a text that touches
    the number, and everything behind the number, is a part of the numbering.
    """

    supplement: str
    before: str
    after: str


def caption_format(config: Any, figtype: str) -> CaptionFormat:
    """
    Split the format of ``figtype`` at the number.

    Args:
        config: The configuration of Sphinx.
        figtype: ``"figure"``, ``"table"`` or ``"code-block"``.

    Returns:
        The parts. A format without a number is the text in front of it, as in the
        LaTeX builder.
    """
    text = str(config.numfig_format.get(figtype) or "")
    try:
        text = text % "\0"
    except (TypeError, ValueError):
        pass
    before, _, after = text.partition("\0")
    before, after = (" ".join(part.split("\n")) for part in (before, after))
    if before.strip() and before[-1].isspace():
        return CaptionFormat(before.strip(), "", after.rstrip())
    return CaptionFormat("", before.lstrip(), after.rstrip())


# How the rules find out what they number:
#
# - Typst gives the numbering only the number. The figure is the one at `here()`, which is
#   its place for the caption, for references, for outlines and for `typsphinx-number`. In
#   a rule of a template for `figure.caption` it is the place of the caption. Then the
#   figure is the last one in front with this number and, if known, this kind.
# - Typst gives the supplement only a part of the body, but with the styles of the figure.
#   So a rule for each kind notes the kind in a style. It uses the title of a
#   bibliography, an element that is never inside of a figure. Rules that set the
#   supplement for each kind would be stronger than `set figure(supplement: ..)` in a
#   template.
#
# The counters are not reset at the headings: a rule for headings in a template can
# replace ours, and `typsphinx-repeated` and `typsphinx-ordered` add to the counters. What
# the counter had at the heading is subtracted instead.
_RULES = """\
// The captions of figures, tables and code blocks, from numfig_secnum_depth and
// numfig_format in conf.py.
#let caption-formats = (
@FORMATS@
)
// Headings down to this level start the numbers again, and their number is in front.
// The title of the document is the heading of level 1.
#let caption-levels = @LEVELS@

// Typst leaves out the space behind an empty supplement only for `[]`.
#let caption-content(string) = if string == "" { [] } else { [#string] }

#let caption-kind() = {
  let title = bibliography.title
  if type(title) == content and title.func() == text {
    caption-formats.keys().find(kind => "typsphinx-" + kind == title.text)
  }
}

// The number of a heading, without words and punctuation: "1.2" for "Chapter 1.2:".
#let caption-heading-number(heading) = {
  let source = counter(std.heading)
  let place = heading.location()
  let shown = source.display(heading.numbering, at: place)
  if shown in (none, "", []) { return "" }
  if type(shown) == str {
    let numbers = shown.matches(regex("[0-9A-Za-z]+([.–-][0-9A-Za-z]+)*"))
    if numbers.len() > 0 { return numbers.last().text }
  }
  source.at(place).map(str).join(".")
}

// The heading that starts the numbers at this place, or none.
#let caption-chapter() = {
  if caption-levels == 0 { return none }
  let headings = selector(heading)
  if caption-levels != calc.inf {
    headings = selector.or(
      ..range(1, caption-levels + 1).map(level => heading.where(level: level))
    )
  }
  query(headings.before(here())).rev().find(it => it.numbering != none)
}

// The figure whose number is shown at this place, or none while Typst measures it.
#let caption-figure(number) = {
  let figures = query(selector(figure).before(here()))
  if figures.len() == 0 { return none }
  if figures.last().location() == here() { return figures.last() }
  let kind = caption-kind()
  figures.rev().find(it => (
    it.numbering != none
      and kind in (none, repr(it.kind))
      and it.counter.at(it.location()).first() == number
  ))
}

#let caption-numbering(..numbers) = {
  let number = numbers.pos().last()
  let current = caption-figure(number)
  let kind = if current != none { repr(current.kind) } else { caption-kind() }
  if kind not in caption-formats { return str(number) }

  let result = str(number)
  let chapter = caption-chapter()
  if chapter != none {
    if current != none {
      let (source, place) = (current.counter, chapter.location())
      let before = source.at(place).first()
      // A template can reset the counters at the headings itself.
      let same = selector(figure.where(kind: current.kind)).after(place)
      let first = query(same.before(current.location())).find(it => it.numbering != none)
      if first != none and source.at(first.location()).first() <= before { before = 0 }
      result = str(number - before)
    }
    let prefix = caption-heading-number(chapter)
    if prefix != "" { result = prefix + "." + result }
  }
  let format = caption-formats.at(kind)
  // Not with the supplement of a template.
  if current != none and current.supplement != caption-content(format.supplement) {
    return result
  }
  format.before + result + format.after
}

#let caption-supplement(..) = {
  let kind = caption-kind()
  if kind == none { return [] }
  let format = caption-formats.at(kind)
  // A numbering of a template does not add the text in front of the number.
  let glued = if figure.numbering == caption-numbering { "" } else { format.before }
  caption-content(format.supplement + glued)
}

#let typsphinx-captions(body) = {
  show figure.where(kind: image): set bibliography(title: [typsphinx-image])
  show figure.where(kind: table): set bibliography(title: [typsphinx-table])
  show figure.where(kind: raw): set bibliography(title: [typsphinx-raw])
  set figure(numbering: caption-numbering, supplement: caption-supplement)
  body
}
"""


def render_caption_rules(config: Any) -> str:
    """
    Return the definitions for ``style.typ``, ending with ``typsphinx-captions``.

    Args:
        config: The configuration of Sphinx.

    Returns:
        The Typst code, or an empty string without ``numfig``.
    """
    if not config.numfig:
        return ""
    formats = []
    for figtype, kind in FIGURE_KINDS.items():
        parts = caption_format(config, figtype)._asdict().items()
        # Typst reads the escapes of JSON for quotes, backslashes and tabs.
        fields = (
            f"{key}: {json.dumps(text, ensure_ascii=False)}" for key, text in parts
        )
        formats.append(f'  "{kind}": ({", ".join(fields)}),')
    depth = config.numfig_secnum_depth
    # Sphinx counts per section of any depth with None.
    levels = "calc.inf" if depth is None else str(depth + 1 if depth > 0 else 0)
    return _RULES.replace("@FORMATS@", "\n".join(formats)).replace("@LEVELS@", levels)
