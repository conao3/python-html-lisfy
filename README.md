<p align="center"><img src="docs/assets/banner.png" alt="html-lisfy: Convert HTML into Lisp-style S-expressions" width="880"></p>

<p align="center"><strong>Convert HTML into Lisp-style S-expressions</strong></p>

<p align="center"><a href="LICENSE"><img src="https://img.shields.io/github/license/conao3/python-html-lisfy" alt="License"></a> <a href="https://github.com/conao3/python-html-lisfy/stargazers"><img src="https://img.shields.io/github/stars/conao3/python-html-lisfy?style=flat" alt="GitHub stars"></a></p>

<p align="center"><a href="#installation">Installation</a> | <a href="#usage">Usage</a> | <a href="#development">Development</a> | <a href="#license">License</a></p>

<h1>html-lisfy</h1>

A Python tool that converts HTML into S-expressions (Lisp-like syntax).

## Overview

html-lisfy parses HTML documents and transforms them into a readable S-expression format. Each HTML element becomes a list with the tag name, attributes, and children.

The output format follows this structure:
```
(tag attributes children...)
```

Where:
- `tag` - The HTML element name
- `attributes` - An alist of attributes, or `nil` if none
- `children` - Text content and nested elements

## Installation

```bash
pip install html-lisfy
```

Or with Poetry:

```bash
poetry add html-lisfy
```

## Usage

### Interactive Mode

Run the REPL for quick, single-line conversions:

```bash
html-lisfy
```

```
html-lisfy> <h1>Hello</h1>
(h1 nil Hello)

html-lisfy> <div class="container">content</div>
(div ((class . "container")) content)
```

Each line converts its first element. Blank lines are ignored, and a malformed
line reports an error without ending the session. You can also run the tool as
`python -m html_lisfy`.

### Batch conversion

Pass a UTF-8 file path or use `-` to read from stdin without a prompt:

```bash
html-lisfy fragment.html
printf '%s\n' '<h1>Title</h1>' '<p>Body</p>' | html-lisfy -
```

Batch mode handles multiline markup and any number of top-level elements,
separated by optional whitespace. It prints each expression followed by a newline
and writes no output if the fragment is malformed. Errors go to stderr and exit
with a nonzero status.

From Python, use `rep.rep(html)` to convert only the first element or
`rep.convert_all(html)` to return a list of all converted expressions:

```python
from html_lisfy import rep

rep.convert_all("<h1>Title</h1>\n<p>Body</p>")
# ['(h1 nil Title)', '(p nil Body)']
```

### Examples

Simple elements:

```
<h1>Title</h1>
=> (h1 nil Title)
```

Nested elements:

```
<body><div>content</div></body>
=> (body nil (div nil content))
```

Mixed content:

```
<p>Line 1<br />Line 2</p>
=> (p nil Line 1 (br nil) Line 2)
```

Elements with attributes:

```
<div class="container" id="main">content</div>
=> (div ((class . "container") (id . "main")) content)
```

Attribute values can be double-quoted, single-quoted, or unquoted. Boolean
attributes are represented by empty strings:

```
<details class='info' id=main open>More</details>
=> (details ((class . "info") (id . "main") (open . "")) More)
```

Attribute quotes and backslashes are escaped in the output. Text within elements
is copied as-is, including whitespace and entity references. Tag spelling in
the output follows the opening tag; closing tags are matched without regard to
case.

This is a fragment converter, not a browser parser. Pair your tags explicitly
or use `/>` for self-closing elements (for example, `<br />`). Leave a space
before `/>` after an unquoted attribute value because a slash can be part of that
value. The parser does not infer omitted end tags or handle comments, doctype
declarations, or special raw-text rules for tags such as `script`.

## Development

```bash
git clone https://github.com/conao3/python-html-lisfy.git
cd python-html-lisfy
poetry install
poetry run html-lisfy
poetry run python -m unittest discover -s tests -v
```

## License

Apache-2.0
