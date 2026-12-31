"""
Resolution of ``:numref:`` to figures, tables, code blocks and sections.

Sphinx numbers the project once, starting at ``root_doc``, and writes the number into
the reference. Typst counts the captions and headings of each PDF, so the number in the
reference has to come from Typst as well. The LaTeX builder does the same with ``\\ref``.
"""

from typing import Any, cast

from docutils import nodes
from sphinx import addnodes
from sphinx.domains.std import StandardDomain
from sphinx.transforms.post_transforms import SphinxPostTransform

#: Stands for the number while the text of a reference is formatted.
_NUMBER = "\0"


class caption_number(nodes.inline):  # noqa: N801
    """
    The text of a reference to a caption or a heading, with a place for the number.

    ``parts`` is the text around the number, split where the number goes.
    ``docname`` and ``target_id`` name the target. The children are the text for a PDF
    that has no number for the target.
    """


def _format(title: str, name: str, number: str) -> str:
    """Fill in ``title`` in the way of ``StandardDomain._resolve_numref_xref``."""
    if "{name}" in title or "number" in title:
        return title.format(name=name, number=number)
    return title % number


class CaptionNumberResolver(SphinxPostTransform):
    """
    Resolve ``:numref:`` to a caption or a section before Sphinx does.

    Sphinx replaces a reference by the raw label if it has no number for the target,
    although the target has one in the PDF: ``root_doc`` does not lead to a caption, or
    a section is not below a ``:numbered:`` toctree. What is no reference to a caption
    or a section, or is not valid, stays for Sphinx, which warns.
    """

    # ReferencesResolver has 10.
    default_priority = 9
    builders = ("typst", "typstpdf")

    def run(self, **kwargs: Any) -> None:
        """Replace the references that lead to a caption or a section."""
        for node in list(self.document.findall(addnodes.pending_xref)):
            if node.get("refdomain") == "std" and node.get("reftype") == "numref":
                reference = self._resolve(node)
                if reference is not None:
                    node.replace_self(reference)

    def _resolve(self, node: addnodes.pending_xref) -> nodes.reference | None:
        """Return the reference for ``node``, or None to leave it to Sphinx."""
        # As in ReferencesResolver: ``self.app`` is deprecated.
        builder = self.env._app.builder
        domain = cast(StandardDomain, self.env.get_domain("std"))
        docname, label_id, name = domain.labels.get(node["reftarget"], ("", "", ""))
        if not docname:
            return None
        target = self.env.get_doctree(docname).ids.get(label_id)
        if isinstance(target, nodes.section):
            # Like Sphinx, without a look at ``numfig``.
            figtype: str | None = "section"
        elif isinstance(target, nodes.figure | nodes.table | nodes.container):
            figtype = domain.get_enumerable_node_type(target)
            if not self.config.numfig or not domain.get_numfig_title(target):
                return None
        else:
            return None
        if figtype is None:
            return None

        if node["refexplicit"]:
            title = node.astext()
        else:
            title = self.config.numfig_format.get(figtype, "")
        try:
            parts = _format(title, name, _NUMBER).split(_NUMBER)
        except (KeyError, IndexError, TypeError, ValueError):
            return None

        number = None
        if figtype != "section":
            try:
                number = domain.get_fignumber(
                    self.env, builder, figtype, docname, target
                )
            except ValueError:
                pass
        # A section has no number from Sphinx, as in the LaTeX builder: where Typst has
        # none, it would be the number of another heading in the PDF.
        # Without any number, the caption or title says more than the label.
        text = name or node["reftarget"]
        if number or len(parts) == 1:
            text = ".".join(map(str, number or ())).join(parts)

        reference = domain.build_reference_node(
            node.get("refdoc", self.env.docname),
            builder,
            docname,
            label_id,
            text,
            "numref",
            node_class=addnodes.number_reference,
            title=title,
        )
        if len(parts) > 1:
            content = caption_number("", text)
            content["parts"] = parts
            content["docname"] = docname
            content["target_id"] = target["ids"][0]
            reference.children = []
            reference += content
        return reference
