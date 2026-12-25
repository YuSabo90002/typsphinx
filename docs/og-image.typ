// Source of the share image (Open Graph) of the documentation site.
//
// Regenerate the PNG after an edit, from the repository root:
//
//   python -c "import typst; typst.compile('docs/og-image.typ', output='docs/source/_static/og-image.png', format='png', ppi=72, ignore_system_fonts=True)"
//
// Only fonts embedded in Typst are used, so the result does not depend on the
// fonts installed on the machine.

// 1200x630 px at 72 ppi
#set page(width: 1200pt, height: 630pt, margin: 0pt, fill: white)
#set text(font: "New Computer Modern", fill: rgb("#14213d"))
#let blue = rgb("#0a4bff")
#place(left + top, rect(width: 100%, height: 14pt, fill: blue))
#place(left + top, dx: 80pt, dy: 92pt, text(font: "DejaVu Sans Mono", size: 104pt, weight: "bold")[typ#text(fill: blue)[sphinx]])
#place(left + top, dx: 84pt, dy: 232pt, text(font: "Libertinus Serif", size: 42pt, fill: rgb("#4a5568"))[Sphinx documentation to PDF, through Typst])
#let card(title, body) = box(width: 400pt, height: 210pt, radius: 14pt, fill: rgb("#f3f6ff"), stroke: 2pt + rgb("#c9d6ff"), inset: 26pt)[
  #set align(left + top)
  #text(font: "DejaVu Sans Mono", size: 20pt, fill: blue, weight: "bold", title)
  #v(4pt)
  #body]
#place(left + top, dx: 84pt, dy: 340pt, grid(columns: (400pt, 232pt, 400pt), align: horizon + center,
  card("index.rst", {
    set text(font: "DejaVu Sans Mono", size: 24pt)
    set par(leading: 9pt)
    show raw: set text(font: "DejaVu Sans Mono", size: 24pt)
    raw("Euler\n=====\n\n:math:`e^{i\\pi}+1=0`", block: true)
  }),
  text(font: "DejaVu Sans Mono", size: 72pt, fill: blue)[→],
  card("index.pdf", {
    text(font: "Libertinus Serif", size: 34pt, weight: "bold")[1 #h(8pt) Euler]
    v(-8pt)
    text(size: 42pt, $e^(i pi) + 1 = 0$)
  })))
