from __future__ import annotations

import more_itertools

from . import subr, types


def _read_name(input_stream: more_itertools.peekable[str], kind: str) -> str:
    name = "".join(
        subr.itertools.takewhile_inclusive(
            lambda char: not char.isspace() and char not in "/<>=\"'",
            input_stream,
        )
    )
    if not name:
        raise types.ReaderError(f"Expected {kind} name")
    return name


def _read_attribute_value(input_stream: more_itertools.peekable[str]) -> str:
    quote = subr.reader.peek_char(True, input_stream)
    if quote in "\"'":
        next(input_stream)
        value = "".join(
            subr.itertools.takewhile_inclusive(lambda char: char != quote, input_stream)
        )
        if next(input_stream, None) is None:
            raise types.ReaderError("Unterminated quoted attribute value")
        return value

    value = "".join(
        subr.itertools.takewhile_inclusive(
            lambda char: not char.isspace() and char not in "<>=\"'\x60",
            input_stream,
        )
    )
    if not value:
        raise types.ReaderError("Expected attribute value")
    if input_stream.peek(">") in "<=\"'\x60":
        raise types.ReaderError("Invalid character in unquoted attribute value")
    return value


def read_element(input_stream: more_itertools.peekable[str]) -> types.ValueElement:
    first = subr.reader.peek_char(True, input_stream)
    if first in "!?":
        raise types.ReaderError(
            "Only elements are supported; declarations and comments are not"
        )
    tag = _read_name(input_stream, "element")
    attr: dict[str, str] = {}
    child: list[str | types.Value] = []

    while True:
        peek = subr.reader.peek_char(True, input_stream)
        if peek == "/":
            next(input_stream)
            subr.reader.ensure_char(">", input_stream)
            return types.ValueElement(tag=tag, attr=attr)
        if peek == ">":
            next(input_stream)
            break

        name = _read_name(input_stream, "attribute")
        subr.reader.skip_whitespace(input_stream)
        if input_stream.peek(None) == "=":
            next(input_stream)
            attr[name] = _read_attribute_value(input_stream)
        else:
            attr[name] = ""

    while True:
        body = "".join(
            subr.itertools.takewhile_inclusive(lambda char: char != "<", input_stream)
        )
        if body:
            child.append(body)
        if next(input_stream, None) is None:
            raise types.ReaderError(f"Unexpected EOF: missing closing tag </{tag}>")

        if subr.reader.peek_char(True, input_stream) == "/":
            next(input_stream)
            subr.reader.peek_char(True, input_stream)
            closing_tag = _read_name(input_stream, "closing tag")
            if closing_tag.lower() != tag.lower():
                raise types.ReaderError(
                    f"Expected closing tag </{tag}>, but got </{closing_tag}>"
                )
            subr.reader.ensure_char(">", input_stream)
            return types.ValueElement(tag=tag, attr=attr, value=child)

        child.append(read_element(input_stream))


def read(
    input_stream: more_itertools.peekable[str],
    eof_error_p: bool = True,
    eof_value: types.Value | None = None,
    recursive_p: bool = False,
) -> types.Value:
    peek = subr.reader.peek_char(
        True, input_stream, False, "EOF", recursive_p=recursive_p
    )

    if peek == "EOF":
        if eof_error_p:
            raise types.ReaderError("Unexpected EOF")
        if eof_value is None:
            raise ValueError("eof_value must be provided if eof_error_p is False")
        return eof_value

    if peek == "<":
        next(input_stream)
        try:
            return read_element(input_stream)
        except RecursionError as exc:
            raise types.ReaderError("Element nesting is too deep") from exc

    raise types.ReaderError(f"Unexpected token: {peek}")
