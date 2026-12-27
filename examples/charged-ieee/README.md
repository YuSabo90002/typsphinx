# charged-ieee Template Example

This example demonstrates two approaches for using the charged-ieee Typst Universe template with typsphinx.

## Overview

The [charged-ieee](https://typst.app/universe/package/charged-ieee/) template from Typst Universe provides IEEE-style formatting for academic papers. This example shows how to use it with typsphinx in two different ways.

## Approach 1: Configuration-Based (Recommended)

**Location**: `approach1/`

**Pros**:
- Simple and concise
- All configuration in `conf.py`
- No Typst code required
- Easy to maintain

**Cons**:
- Less flexible for complex transformations
- Limited to what the configuration options support

**Use when**:
- Standard template usage is sufficient
- You want minimal configuration
- You don't need complex author information transformations

### Configuration Example

```python
project = "Machine Learning Applications in Computer Vision"

# Use the charged-ieee template from Typst Universe
typst_template_package = "@preview/charged-ieee:0.1.4"

ieee_abstract = "This paper presents novel approaches to machine learning."
ieee_keywords = ["Machine Learning", "Computer Vision"]

# Author details, as a list of per-author dicts
ieee_authors = [
    {
        "name": "John Doe",
        "department": "Computer Science",
        "organization": "MIT",
        "email": "john.doe@mit.edu"
    }
]

# Template function with parameters -- the complete, exclusive parameter set
# (including "title" and "authors") lives here on the params route; omit
# "title" and charged-ieee prints its own "Paper Title" default
typst_template_function = {
    "name": "ieee",
    "params": {
        "title": project,
        "abstract": ieee_abstract,
        "index-terms": ieee_keywords,
        "paper-size": "a4",
        "authors": ieee_authors,
    }
}
```

## Approach 2: Custom Template (Flexible)

**Location**: `approach2/`

**Pros**:
- Full flexibility with Typst code
- Can implement complex transformations
- Complete control over template behavior
- Can add custom styling and logic

**Cons**:
- Requires Typst knowledge
- More code to maintain
- Slightly more complex setup

**Use when**:
- You need complex author transformations
- You want custom styling or behavior
- Configuration-based approach is too limiting
- You're comfortable writing Typst code

### Custom Template Example

`conf.py`:

```python
typst_template = "_typst/ieee.typ"
```

`_typst/ieee.typ` in the source directory:

```typst
#import "@preview/charged-ieee:0.1.4": ieee

// typsphinx passes these arguments, so the function must declare all of them
#let project(
  title: "",
  authors: (),
  date: none,
  toctree_maxdepth: 2,
  toctree_numbered: false,
  toctree_caption: "Contents",
  papersize: "a4",
  fontsize: 11pt,
  lang: "en",
  body
) = {
  // Transform author strings to IEEE format
  let ieee_authors = authors.map(name => (
    name: name,
    department: "Computer Science",
    organization: "MIT",
  ))

  show: ieee.with(
    title: title,
    authors: ieee_authors,
    abstract: [...],
    index-terms: ("AI", "ML"),
  )

  body
}
```

## Building the Examples

### Approach 1

```bash
cd approach1
sphinx-build -b typst -c . source build/typst
cd build/typst
typst compile paper.typ output.pdf
```

### Approach 2

```bash
cd approach2
sphinx-build -b typst -c . source build/typst
cd build/typst
typst compile paper.typ output.pdf
```

## Comparison

| Feature | Approach 1 | Approach 2 |
|---------|-----------|-----------|
| Setup Complexity | ✅ Simple | ⚠️ Moderate |
| Flexibility | ⚠️ Limited | ✅ Full |
| Typst Knowledge Required | ❌ No | ✅ Yes |
| Maintenance | ✅ Easy | ⚠️ Moderate |
| Custom Transformations | ❌ No | ✅ Yes |
| Recommended For | Most users | Advanced users |

## When to Choose Which Approach

### Choose Approach 1 if:
- You're new to Typst
- You want the simplest setup
- Standard template features are sufficient
- You prefer configuration over code

### Choose Approach 2 if:
- You need custom author transformations
- You want to add custom styling
- You need complex parameter calculations
- You're comfortable with Typst syntax

## Additional Resources

- [charged-ieee on Typst Universe](https://typst.app/universe/package/charged-ieee/)
- [Typst Documentation](https://typst.app/docs)
- [typsphinx Documentation](https://typsphinx.readthedocs.io/)

## Notes

- Both approaches produce identical output when configured correctly
- Approach 1 is recommended for most use cases
- Approach 2 provides an escape hatch for complex requirements
- Rich author details (department/organization/location/email) are declared
  through `typst_template_function["params"]["authors"]` in Approach 1 only.
  Approach 2 does not pass them through configuration: its custom Typst
  template in `approach2/source/_typst/` hardcodes the department,
  organization and location for every author and derives each email from
  the author's name
- Setting both `typst_template_package` and `typst_template` is unsupported: the build
  warns and ignores `typst_template_package`, honouring `typst_template`
