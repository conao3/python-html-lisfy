import typing

import more_itertools

from . import reader, types


def read(x: str) -> types.Value | None:
    """Read the first element, or return None for empty input."""
    stream = more_itertools.peekable(x)
    eof = types.ValueElement(tag="EOF")
    res = reader.read(stream, eof_error_p=False, eof_value=eof)
    return None if res is eof else res


def eval(x: types.Value | None) -> types.Value | None:
    return x


@typing.overload
def print(x: types.Value) -> str: ...


@typing.overload
def print(x: None) -> None: ...


def print(x: types.Value | None) -> str | None:
    if x is None:
        return None

    try:
        return x.lisfy()
    except RecursionError as exc:
        raise types.ReaderError("Element nesting is too deep") from exc


def rep(x: str) -> str | None:
    """Convert the first element, preserving the REPL's original behavior."""
    return print(eval(read(x)))


def convert_all(html: str) -> list[str]:
    """Convert every element in a fragment, rejecting malformed trailing input."""
    stream = more_itertools.peekable(html)
    eof = types.ValueElement(tag="EOF")
    results = []
    while (value := reader.read(stream, eof_error_p=False, eof_value=eof)) is not eof:
        results.append(print(value))
    return results
