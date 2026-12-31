#let project(title: "", authors: (), date: none, body, ..rest) = {
  show <typsphinx-stub>: it => {
    set text(weight: "regular", style: "italic")
    it
  }
  body
}
