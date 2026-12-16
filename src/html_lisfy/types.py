from __future__ import annotations

import pydantic


class LisfyError(Exception):
    pass


class ReaderError(LisfyError):
    pass


def _quote(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


class Value(pydantic.BaseModel):
    def lisfy(self, minify: bool = False) -> str:
        raise NotImplementedError


class ValueElement(Value):
    tag: str
    attr: dict[str, str] = pydantic.Field(default_factory=dict)
    value: list[str | Value] = pydantic.Field(default_factory=list)

    def lisfy(self, minify: bool = False) -> str:
        str_values = [
            val if isinstance(val, str) else val.lisfy(minify=minify)
            for val in self.value
        ]
        str_attrs = [f"({key} . {_quote(val)})" for key, val in self.attr.items()]
        str_attr = f"({' '.join(str_attrs)})" if str_attrs else "nil"
        body = " ".join([self.tag, str_attr, *str_values])
        return f"({body})"
