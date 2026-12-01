"""Fixed sample values and the random-value constraint contract.

Fixed mode takes literal values from the code (docstring example, declared example,
default, enum), never invented ones. Random mode emits Bruno JavaScript that builds
values at send time. A random value either satisfies every constraint this module
supports, or the field gets a visible `TODO` and an `Incomplete` entry: a value that
may violate a declared constraint is never emitted. Python 3.9 and newer, stdlib only.
"""

from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field
from datetime import date, datetime, timezone

from bruno_discover import Endpoint
from bruno_fake import FAKE_JS, fake_expr, float_expr, int_expr
from bruno_params import UNRESOLVED, FieldSpec, ModelSpec, Param

UTC = timezone.utc  # noqa: UP017 - the helper must also run on Python 3.9
MARKER = "TEST_"
PRELUDE = (
    "const rnd = (a, b) => Math.floor(Math.random() * (b - a + 1)) + a;\n"
    "const pick = (xs) => xs[rnd(0, xs.length - 1)];\n"
    "const chars = (n, set) =>"
    ' Array.from({ length: n }, () => set[rnd(0, set.length - 1)]).join("");\n'
    'const ALNUM = "abcdefghijklmnopqrstuvwxyz0123456789";\n'
)
SIZE_KEYS = ("min_items", "max_items", "min_length", "max_length")
KINDS = {
    "": "str",
    "str": "str",
    "string": "str",
    "int": "int",
    "float": "float",
    "decimal": "float",
    "bool": "bool",
    "uuid": "uuid",
    "date": "date",
    "datetime": "datetime",
    "emailstr": "email",
    "httpurl": "url",
    "anyurl": "url",
    "dict": "dict",
    "any": "str",
}


# ---------------------------------------------------------------------- fixed


@dataclass
class FixedResult:
    value: object
    origin: str  # docstring | example | default | enum | none | todo
    todo: bool = False
    enabled: bool = True
    reason: str = ""


def docstring_examples(doc: str | None) -> dict[str, str]:
    """Read the `Example input parameter` block of a route docstring."""
    if not doc:
        return {}
    lines = doc.splitlines()
    start = next(
        (
            i
            for i, line in enumerate(lines)
            if "example" in line.lower() and "param" in line.lower()
        ),
        None,
    )
    found: dict[str, str] = {}
    for line in lines[start + 1 :] if start is not None else []:
        match = re.match(r"^\s*[-*]?\s*([A-Za-z_][\w.]*)\s*:\s*(.+?)\s*$", line)
        if match:
            found[match.group(1)] = match.group(2)
        elif found:
            break
    return found


def _convert(raw: str, type_name: str) -> object:
    inner = re.fullmatch(r"list\[(.*)\]", type_name)
    if inner:
        return [_convert(part.strip(), inner.group(1)) for part in raw.split(",")]
    try:
        if type_name == "int":
            return int(raw)
        if type_name == "float":
            return float(raw)
    except ValueError:
        return raw
    if type_name == "bool" and raw.lower() in ("true", "false"):
        return raw.lower() == "true"
    return raw


def _known(value: object) -> bool:
    return value is not None and value != UNRESOLVED


def _checked(value: object, origin: str) -> FixedResult:
    if "{{" in json.dumps(value, default=str):
        return FixedResult(
            "TODO",
            "todo",
            True,
            True,
            f"sample value from the {origin} contains '{{{{' which Bruno cannot escape",
        )
    return FixedResult(value, origin)


def fixed_value(
    item: Param | FieldSpec,
    endpoint: Endpoint,
    model_example: dict[str, object] | None = None,
) -> FixedResult:
    """First of: docstring example, declared example, model example, default, enum."""
    raw = docstring_examples(endpoint.docstring).get(item.name)
    if raw is not None:
        return _checked(_convert(raw, item.type_name), "docstring")
    if _known(item.example):
        return _checked(item.example, "example")
    if model_example and _known(model_example.get(item.name)):
        return _checked(model_example[item.name], "model example")
    if _known(item.default):
        return _checked(item.default, "default")
    enum = item.constraints.get("enum")
    if isinstance(enum, list) and enum and _known(enum[0]):
        return _checked(enum[0], "enum")
    if not item.required:
        return FixedResult("", "none", False, enabled=False)
    return FixedResult(
        "TODO", "todo", True, True, "no example, default or enum in the code"
    )


def fixed_body(model: ModelSpec, endpoint: Endpoint) -> tuple[object, list[str]]:
    todos: list[str] = []
    value = _fixed_model(model, endpoint, (), todos)
    return ([value] if model.is_list else value), todos


def _fixed_model(
    model: ModelSpec, endpoint: Endpoint, path: tuple[str, ...], todos: list[str]
) -> dict[str, object]:
    example = model.example if isinstance(model.example, dict) else None
    out: dict[str, object] = {}
    for f in model.fields:
        here = ".".join((*path, f.name))
        if f.children is not None:
            inner = _fixed_model(f.children, endpoint, (*path, f.name), todos)
            out[f.name] = [inner] if f.is_list else inner
        elif f.unexpanded:
            out[f.name] = "TODO"
            todos.append(here)
        else:
            result = fixed_value(f, endpoint, example)
            if result.todo:
                out[f.name] = "TODO"
                todos.append(here)
            elif result.enabled:
                out[f.name] = result.value
    return out


# --------------------------------------------------------------------- random


@dataclass
class Incomplete:
    field: str
    reason: str


@dataclass
class RandomResult:
    script: str
    vars: list[str] = field(default_factory=list)
    incomplete: list[Incomplete] = field(default_factory=list)
    # JSON for the Body tab that refers to the random_<field> variables; None when
    # the body is built by req.setBody (a list body, or a model plus embedded fields).
    body_template: str | None = None


def _regex_expr(pattern: str) -> str | None:
    """JS for a string matching `pattern`, for a small safe subset; else None."""
    body = pattern
    if body.startswith("^"):
        body = body[1:]
    if body.endswith("$") and not body.endswith("\\$"):
        body = body[:-1]
    parts: list[str] = []
    i = 0
    while i < len(body):
        ch = body[i]
        if ch == "[":
            end = body.find("]", i + 1)
            if end == -1 or body[i + 1 : i + 2] == "^":
                return None
            charset = _class_chars(body[i + 1 : end])
            i = end + 1
        elif ch == "\\":
            if i + 1 >= len(body):
                return None
            esc = body[i + 1]
            named = {
                "d": "0123456789",
                "w": "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_",
            }.get(esc)
            if named is not None:
                charset = named
            elif esc.isalnum():
                return None
            else:
                charset = esc
            i += 2
        elif ch == ".":
            charset, i = "abcdefghijklmnopqrstuvwxyz0123456789", i + 1
        elif ch in "()|^$*+?{}]":
            return None
        else:
            charset, i = ch, i + 1
        if not charset:
            return None
        quant, i = _quantifier(body, i)
        if quant is None:
            return None
        low, high = quant
        count = str(low) if low == high else f"rnd({low}, {high})"
        parts.append(f"chars({count}, {json.dumps(charset)})")
    return " + ".join(parts) if parts else None


def _class_chars(spec: str) -> str:
    chars: list[str] = []
    i = 0
    while i < len(spec):
        ch = spec[i]
        if ch == "\\" and i + 1 < len(spec):
            esc = spec[i + 1]
            chars.extend("0123456789" if esc == "d" else esc)
            i += 2
        elif i + 2 < len(spec) and spec[i + 1] == "-":
            lo, hi = ord(ch), ord(spec[i + 2])
            if hi < lo or hi - lo > 255:
                return ""
            chars.extend(chr(c) for c in range(lo, hi + 1))
            i += 3
        else:
            chars.append(ch)
            i += 1
    return "".join(dict.fromkeys(chars))


def _quantifier(body: str, i: int) -> tuple[tuple[int, int] | None, int]:
    if i >= len(body):
        return (1, 1), i
    ch = body[i]
    simple = {"*": (0, 5), "+": (1, 5), "?": (0, 1)}
    if ch in simple:
        if body[i + 1 : i + 2] in ("?", "+"):
            return None, i
        return simple[ch], i + 1
    if ch == "{":
        end = body.find("}", i)
        match = (
            re.fullmatch(r"(\d+)(,(\d*))?", body[i + 1 : end]) if end != -1 else None
        )
        if not match:
            return None, i
        low = int(match.group(1))
        high = (
            low
            if match.group(2) is None
            else (int(match.group(3)) if match.group(3) else low + 5)
        )
        return ((low, high) if low <= high <= 50 else None), end + 1
    return (1, 1), i


def _ms(value: object, as_datetime: bool) -> int | None:
    if not isinstance(value, str):
        return None
    try:
        if as_datetime:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=UTC)
            return int(parsed.timestamp() * 1000)
        day = date.fromisoformat(value)
    except ValueError:
        return None
    return int(datetime(day.year, day.month, day.day, tzinfo=UTC).timestamp() * 1000)


class _Gen:
    def __init__(self) -> None:
        self.incomplete: list[Incomplete] = []

    def todo(self, path: str, reason: str) -> str:
        self.incomplete.append(Incomplete(path, reason))
        return '"TODO"'

    def field_expr(self, f: FieldSpec, path: str) -> str | None:
        """A realistic value (the `fake` library) for a plain string or integer field.

        Only when the field has no pattern, enum or size limit of its own; those keep
        the constraint-driven value."""
        c = f.constraints
        if f.is_list or f.children is not None or f.unexpanded:
            return None
        if any(k in c for k in ("pattern", "enum", "min_length", "max_length")):
            return None
        kind = KINDS.get(f.type_name.lower())
        if kind == "str":
            return fake_expr(path, f.example)
        if kind == "float" and not any(k in c for k in ("ge", "gt", "le", "lt")):
            return float_expr(path)
        if kind == "int" and not any(
            k in c for k in ("ge", "gt", "le", "lt", "multiple_of")
        ):
            return int_expr(path, f.example)
        return None

    def model(self, spec: ModelSpec, prefix: str = "") -> str:
        items = [
            f"{json.dumps(f.name)}: "
            + (
                self.field_expr(f, prefix + f.name)
                or self.value(
                    prefix + f.name,
                    _date_kind(f),
                    f.constraints,
                    f.is_list,
                    f.children,
                    f.unexpanded,
                )
            )
            for f in spec.fields
        ]
        return "{ " + ", ".join(items) + " }" if items else "{}"

    def value(
        self,
        path: str,
        type_name: str,
        constraints: dict[str, object],
        is_list: bool = False,
        children: ModelSpec | None = None,
        unexpanded: bool = False,
    ) -> str:
        match = re.fullmatch(r"list\[(.*)\]", type_name)
        if match:
            type_name, is_list = match.group(1), True
        if is_list:
            return self._list(path, type_name, constraints, children, unexpanded)
        return self._item(path, type_name, constraints, children, unexpanded)

    def _list(self, path, type_name, c, children, unexpanded) -> str:
        bad = next((k for k in SIZE_KEYS if k in c and not isinstance(c[k], int)), None)
        if bad:
            return self.todo(path, f"constraint {bad} is not statically resolvable")
        low = c.get("min_items", c.get("min_length", 1))
        high = c.get("max_items", c.get("max_length", int(low) + 2))
        if int(low) > int(high):
            return self.todo(
                path, f"contradictory list size: minimum {low} above maximum {high}"
            )
        item_c = {k: v for k, v in c.items() if k not in SIZE_KEYS}
        if (
            "max_length" in c
            and "max_items" not in c
            and KINDS.get(type_name.lower()) == "str"
        ):
            item_c["max_length"] = c["max_length"]
        item = self._item(path, type_name, item_c, children, unexpanded)
        return f"Array.from({{ length: rnd({low}, {high}) }}, () => ({item}))"

    def _item(self, path, type_name, c, children, unexpanded) -> str:
        if children is not None:
            return self.model(children, path + ".")
        if unexpanded:
            return self.todo(
                path, "model nesting stops here (depth limit or recursion)"
            )
        bad = next((k for k, v in c.items() if v == UNRESOLVED), None)
        if bad:
            return self.todo(path, f"constraint {bad} is not statically resolvable")
        enum = c.get("enum")
        if isinstance(enum, list) and enum:
            if "{{" in json.dumps(enum, default=str):
                return self.todo(
                    path, "an enum member contains '{{' which Bruno cannot escape"
                )
            return f"pick({json.dumps(enum)})"
        kind = KINDS.get(type_name.lower())
        if kind is None:
            return self.todo(path, f"unsupported type {type_name}")
        name = path.rsplit(".", 1)[-1]
        method = getattr(self, f"_{kind}")
        return str(method(path, name, c))

    # -- scalar kinds
    def _str(self, path: str, name: str, c: dict[str, object]) -> str:
        if "pattern" in c:
            if "min_length" in c or "max_length" in c:
                return self.todo(
                    path, "a pattern together with a length limit is not supported"
                )
            expr = _regex_expr(str(c["pattern"]))
            return expr or self.todo(path, f"unsupported pattern {c['pattern']!r}")
        low = c.get("min_length", 1)
        high = c.get("max_length")
        if not isinstance(low, int) or (high is not None and not isinstance(high, int)):
            return self.todo(path, "length limit is not an integer")
        if high is not None and low > high:
            return self.todo(
                path, f"contradictory length: minimum {low} above maximum {high}"
            )
        prefix = MARKER if high is None else MARKER[:high]
        low_len = max(low, len(prefix))
        high_len = high if high is not None else low_len + 8
        count = f"rnd({low_len - len(prefix)}, {high_len - len(prefix)})"
        return f"{json.dumps(prefix)} + chars({count}, ALNUM)"

    def _bounds(
        self, c: dict[str, object]
    ) -> tuple[float | None, float | None, bool, bool] | None:
        """(low, high, low_strict, high_strict), or None if a bound is not a number."""
        keys = [
            "ge"
            if c.get("ge") is not None
            else ("gt" if c.get("gt") is not None else None),
            "le"
            if c.get("le") is not None
            else ("lt" if c.get("lt") is not None else None),
        ]
        numbers: list[float | None] = []
        for key in keys:
            if key is None:
                numbers.append(None)
                continue
            value = c[key]
            if not isinstance(value, (int, float)) or isinstance(value, bool):
                return None
            numbers.append(float(value))
        return numbers[0], numbers[1], keys[0] == "gt", keys[1] == "lt"

    def _int(self, path: str, name: str, c: dict[str, object]) -> str:
        bounds = self._bounds(c)
        if bounds is None:
            return self.todo(path, "bound is not a number")
        low, high, low_strict, high_strict = bounds
        lo = (
            None
            if low is None
            else (math.floor(low) + 1 if low_strict else math.ceil(low))
        )
        hi = (
            None
            if high is None
            else (math.ceil(high) - 1 if high_strict else math.floor(high))
        )
        if lo is None and hi is None:
            idlike = name == "id" or name.endswith("_id")
            lo, hi = (999001, 999999) if idlike else (1, 1000)
        elif lo is None:
            assert hi is not None
            lo = hi - 1000
        elif hi is None:
            hi = lo + 1000
        assert lo is not None and hi is not None
        step = c.get("multiple_of")
        if step is not None:
            if not isinstance(step, int) or step <= 0:
                return self.todo(path, "multiple_of must be a positive integer")
            first, last = math.ceil(lo / step), math.floor(hi / step)
            if first > last:
                return self.todo(path, f"no multiple of {step} between {lo} and {hi}")
            return f"rnd({first}, {last}) * {step}"
        if lo > hi:
            return self.todo(path, f"contradictory bounds: {lo} above {hi}")
        return f"rnd({lo}, {hi})"

    def _float(self, path: str, name: str, c: dict[str, object]) -> str:
        if "multiple_of" in c:
            return self.todo(path, "multiple_of on a float is not supported")
        bounds = self._bounds(c)
        if bounds is None:
            return self.todo(path, "bound is not a number")
        low, high, _, _ = bounds
        if low is None and high is None:
            low, high = 0.0, 1000.0
        elif low is None:
            assert high is not None
            low = high - 1000
        elif high is None:
            high = low + 1000
        assert low is not None and high is not None
        if high - low < 0.2:
            return self.todo(
                path, f"range {low} to {high} is too narrow for a random float"
            )
        return f"Math.round(({low} + ({high} - {low}) * (0.1 + 0.8 * Math.random())) * 100) / 100"

    def _bool(self, path: str, name: str, c: dict[str, object]) -> str:
        return "pick([true, false])"

    def _uuid(self, path: str, name: str, c: dict[str, object]) -> str:
        return '[8, 4, 4, 4, 12].map((n) => chars(n, "0123456789abcdef")).join("-")'

    def _email(self, path: str, name: str, c: dict[str, object]) -> str:
        return '"test_" + chars(rnd(4, 8), ALNUM) + "@example.test"'

    def _url(self, path: str, name: str, c: dict[str, object]) -> str:
        return '"https://example.test/" + chars(rnd(3, 8), ALNUM)'

    def _dict(self, path: str, name: str, c: dict[str, object]) -> str:
        return "{}"

    def _date(
        self, path: str, name: str, c: dict[str, object], full: bool = False
    ) -> str:
        low_key = "ge" if "ge" in c else ("gt" if "gt" in c else None)
        high_key = "le" if "le" in c else ("lt" if "lt" in c else None)
        low_strict, high_strict = low_key == "gt", high_key == "lt"
        day = 0 if full else 86_400_000
        lo = _ms("2020-01-01", full) if low_key is None else _ms(c[low_key], full)
        hi = _ms("2025-12-31", full) if high_key is None else _ms(c[high_key], full)
        if lo is None or hi is None:
            return self.todo(path, "date bound could not be read as an ISO date")
        lo += (1000 if full else day) if low_strict else 0
        hi -= (1000 if full else day) if high_strict else 0
        if lo > hi:
            return self.todo(path, "contradictory date bounds")
        text = "toISOString()" if full else "toISOString().slice(0, 10)"
        return f"new Date(rnd({lo}, {hi})).{text}"

    def _datetime(self, path: str, name: str, c: dict[str, object]) -> str:
        return self._date(path, name, c, full=True)


_ISO_DATETIME = re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}")
_ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def _date_kind(f: FieldSpec) -> str:
    """Type name for random values: a plain `str` whose declared example is an ISO
    date or datetime is generated as one, because the service usually parses or stores
    it as a date (a `TEST_` string fails there). Any other field keeps its own type."""
    if (
        KINDS.get(f.type_name.lower()) == "str"
        and not f.is_list
        and f.children is None
        and not any(
            k in f.constraints for k in ("pattern", "enum", "min_length", "max_length")
        )
        and isinstance(f.example, str)
    ):
        if _ISO_DATETIME.match(f.example):
            return "datetime"
        if _ISO_DATE.fullmatch(f.example):
            return "date"
    return f.type_name


def _var(prefix: str, name: str) -> str:
    return prefix + re.sub(r"\W", "_", name)


# The helpers can live in the collection-level script (one copy for the whole collection):
# Bruno 4.3.0 shares `globalThis` between that script and a request script, while a plain
# function declared there is not visible (checked with a probe, 2026-11-03).
HELPERS_REF = "const { rnd, pick, chars, ALNUM, fake } = globalThis.__lib;\n"
HELPERS_SCRIPT = (
    "{\n"
    + PRELUDE
    + FAKE_JS
    + "globalThis.__lib = { rnd, pick, chars, ALNUM, fake };\n}\n"
)


def _wrap(
    lines: list[str],
    central: bool = False,
    consts: list[tuple[str, str]] | None = None,
) -> str:
    body = "\n".join(lines)
    inline = PRELUDE + (FAKE_JS if "fake." in body else "")
    declared = ""
    if consts:
        declared = (
            "// Edit these lists and ranges: one value is picked at random for each request.\n"
            + "".join(f"const {name} = {literal};\n" for name, literal in consts)
        )
    return "{\n" + (HELPERS_REF if central else inline) + declared + body + "\n}\n"


def compose(
    consts: list[tuple[str, str]], lines: list[str], central: bool = False
) -> str:
    """One wrapped script: helpers, the constants (lists and ranges), then the lines."""
    return _wrap(lines, central, consts)


def random_js(
    spec: Param | ModelSpec, name_prefix: str = "random_", central: bool = False
) -> RandomResult:
    """Script for one query/path/header parameter, or for a whole request body."""
    gen = _Gen()
    if isinstance(spec, ModelSpec):
        expr = gen.model(spec)
        if spec.is_list:
            expr = f"Array.from({{ length: rnd(1, 2) }}, () => ({expr}))"
        return RandomResult(
            _wrap([f"req.setBody({expr});"], central), [], gen.incomplete
        )
    expr = gen.value(spec.name, spec.type_name, spec.constraints)
    var = _var(name_prefix, spec.name)
    return RandomResult(
        _wrap([f"bru.setVar({json.dumps(var)}, {expr});"], central),
        [var],
        gen.incomplete,
    )


TEXT_KINDS = {"str", "uuid", "date", "datetime", "email", "url"}
RANGE_BLOCKERS = ("ge", "gt", "le", "lt", "multiple_of")
COUNT_SUFFIXES = ("count", "qty", "quantity", "limit", "size")


@dataclass
class Setter:
    """One `bru.setVar` statement and the constants (lists, ranges) it needs."""

    var: str
    code: str
    consts: tuple[tuple[str, str], ...] = ()


@dataclass
class RandomParts:
    """The pieces of a random request script, before they are placed.

    `setters` only call `bru.setVar`, so they may run in a folder script, which also
    runs before the fixed request. `request_lines` (`req.setBody`) must stay in the
    request itself. `filters` are the variables of the optional query parameters when
    there are two or more (one is sent at a time); `filter_names` are their real names.
    """

    setters: list[Setter] = field(default_factory=list)
    request_lines: list[str] = field(default_factory=list)
    filters: list[str] = field(default_factory=list)
    filter_names: list[str] = field(default_factory=list)
    incomplete: list[Incomplete] = field(default_factory=list)
    body_template: str | None = None


def _const_base(var: str) -> str:
    base = re.sub(r"^random_", "", var).upper()
    return base if re.match(r"[A-Z_]", base) else "V_" + base


def list_const_name(var: str) -> str:
    """`random_asset_code` -> `ASSET_CODES`; a name ending in S gets `_VALUES`."""
    base = _const_base(var)
    return base + "_VALUES" if base.endswith("S") else base + "S"


def range_const_names(var: str) -> tuple[str, str] | None:
    """`(<FIELD>_MIN, <FIELD>_MAX)` for a year or a count field, else None."""
    base = _const_base(var)
    lower = base.lower()
    if "year" in lower or lower.endswith(COUNT_SUFFIXES):
        return f"{base}_MIN", f"{base}_MAX"
    return None


def unique_consts(setters: list[Setter]) -> list[Setter]:
    """Give every constant of a script its own name.

    Two fields can map to one name (`status` and `status_value` both give
    `STATUS_VALUES`); a clash gets `_2`, `_3`, ... in the setter that comes later, in its
    statement and in the constants that refer to it.
    """
    taken: dict[str, str] = {}
    out: list[Setter] = []
    for setter in setters:
        renames: dict[str, str] = {}
        for name, literal in setter.consts:
            new, n = name, 2
            while new in taken and taken[new] != literal:
                new, n = f"{name}_{n}", n + 1
            renames[name] = new
            taken[new] = literal
        code, consts = setter.code, []
        for name, literal in setter.consts:
            for old, new in renames.items():
                if old != new:
                    pattern = rf"\b{re.escape(old)}\b"
                    code = re.sub(pattern, new, code)
                    literal = re.sub(pattern, new, literal)
            consts.append((renames[name], literal))
        out.append(Setter(setter.var, code, tuple(consts)))
    return out


def _list_seed(var: str, values: list[object]) -> tuple[str, tuple]:
    unique = list(dict.fromkeys(json.dumps(v, ensure_ascii=True) for v in values))
    name = list_const_name(var)
    return f"pick({name})", ((name, "[" + ", ".join(unique) + "]"),)


def _seed(
    var: str,
    item: Param | FieldSpec,
    endpoint: Endpoint,
    type_name: str,
    allow_example: bool,
    model_example: dict[str, object] | None = None,
) -> tuple[str, tuple] | None:
    """A value picked from a constant list or range the code supports, else None.

    Precedence: every enum member, then a year or count range, then the one value
    the code shows (docstring example, declared example, default). No value, no list.
    """
    if re.fullmatch(r"list\[.*\]", type_name):
        return None
    c = item.constraints
    enum = c.get("enum")
    if isinstance(enum, list) and enum:  # also a field typed as an Enum class
        values = [v for v in enum if _known(v)]
        if not values or "{{" in json.dumps(values, default=str):
            return None
        return _list_seed(var, values)
    kind = KINDS.get(type_name.lower())
    if kind not in ("str", "int"):
        return None
    names = range_const_names(var)
    if kind == "int" and names and not any(k in c for k in ("enum", *RANGE_BLOCKERS)):
        low, high = names
        if "year" in low.lower():
            consts = ((high, "new Date().getFullYear()"), (low, f"{high} - 20"))
        else:
            consts = ((low, "1"), (high, "10"))
        return f"rnd({low}, {high})", consts
    if not allow_example:
        return None
    res = fixed_value(item, endpoint, model_example)
    right_type = (
        isinstance(res.value, int) and not isinstance(res.value, bool)
        if kind == "int"
        else isinstance(res.value, str)
    )
    if (
        res.origin in ("docstring", "example", "model example", "default")
        and not res.todo
        and right_type
    ):
        return _list_seed(var, [res.value])
    return None


def _body_vars(
    gen: _Gen,
    fields: list,
    prefix: str,
    setters: list[Setter],
    names: list[str],
    seeding: tuple[Endpoint, dict[str, object] | None] | None = None,
) -> str:
    """One variable per body field; returns the Body tab JSON that refers to them.

    A plain text field is `"name": "{{var}}"`; a number, bool, list or object is
    `"name": {{var}}` with the variable holding JSON text, so the sent body keeps
    the field's real type. A variable is never shared with a query, path or header
    parameter of the same name (it would overwrite that value with a value that
    breaks its constraints): a clash gets the prefix `random_body_`.
    """
    rows: list[str] = []
    for name, type_name, c, is_list, children, unexpanded, *rest in fields:
        var = _var(prefix, name)
        if var in names:
            var = _var(prefix + "body_", name)
        override = rest[0] if rest else None
        item = rest[1] if len(rest) > 1 else None
        seed = None
        if seeding is not None and item is not None and not is_list:
            allow = (
                override is None
                and not any(k in c for k in ("pattern", "min_length", "max_length"))
            ) or (isinstance(override, str) and override.startswith('"'))
            seed = _seed(var, item, seeding[0], type_name, allow, seeding[1])
        expr = (seed[0] if seed else override) or gen.value(
            name, type_name, c, is_list, children, unexpanded
        )
        enum = c.get("enum")
        text = (
            not is_list
            and children is None
            and not unexpanded
            and not (isinstance(enum, list) and enum)
            and not re.fullmatch(r"list\[.*\]", type_name)
            and KINDS.get(type_name.lower()) in TEXT_KINDS
        )
        value = expr if text else f"JSON.stringify({expr})"
        setters.append(
            Setter(
                var,
                f"bru.setVar({json.dumps(var)}, {value});",
                seed[1] if seed else (),
            )
        )
        names.append(var)
        ref = "{{" + var + "}}"
        rows.append(f"  {json.dumps(name)}: " + (f'"{ref}"' if text else ref))
    return "{\n" + ",\n".join(rows) + "\n}" if rows else "{}"


def filter_code(filters: list[str], names: list[str] | None = None) -> str:
    """JS that picks one optional filter: sets `random_filter_name` and `_value`."""
    real = names or [re.sub(r"^random_", "", v) for v in filters]
    pairs = ", ".join(
        f"[{json.dumps(n)}, bru.getVar({json.dumps(v)})]" for n, v in zip(real, filters)
    )
    return (
        f"const [filterName, filterValue] = pick([{pairs}]);\n"
        'bru.setVar("random_filter_name", filterName);\n'
        'bru.setVar("random_filter_value", String(filterValue));'
    )


def param_setter(
    spec: Param,
    endpoint: Endpoint,
    name_prefix: str = "random_",
    seed_lists: bool = False,
    gen: _Gen | None = None,
) -> tuple[Setter, list[Incomplete]]:
    """The `bru.setVar` statement for one query, path, header or form parameter."""
    gen = gen or _Gen()
    var = _var(name_prefix, spec.name)
    seed = _seed(var, spec, endpoint, spec.type_name, True) if seed_lists else None
    expr = seed[0] if seed else gen.value(spec.name, spec.type_name, spec.constraints)
    setter = Setter(
        var, f"bru.setVar({json.dumps(var)}, {expr});", seed[1] if seed else ()
    )
    return setter, gen.incomplete


def random_parts(
    endpoint: Endpoint, name_prefix: str = "random_", seed_lists: bool = False
) -> RandomParts:
    """Setter statements, request-only lines and filters for one random request."""
    gen = _Gen()
    setters: list[Setter] = []
    lines: list[str] = []
    names: list[str] = []
    scalars = [p for p in endpoint.params if p.location == "body"]
    model_example = (
        endpoint.body.example
        if endpoint.body is not None and isinstance(endpoint.body.example, dict)
        else None
    )
    for p in endpoint.params:
        if p.location in ("form", "body"):
            continue
        setter, _ = param_setter(p, endpoint, name_prefix, seed_lists, gen)
        setters.append(setter)
        names.append(setter.var)
    optional = [p for p in endpoint.params if p.location == "query" and not p.required]
    filters = [_var(name_prefix, p.name) for p in optional] if len(optional) > 1 else []
    filter_names = [p.name for p in optional] if len(optional) > 1 else []
    template: str | None = None
    seeding = (endpoint, model_example) if seed_lists else None
    if endpoint.body is not None and not endpoint.body.is_list and not scalars:
        fields: list[tuple] = [
            (
                f.name,
                f.type_name,
                f.constraints,
                f.is_list,
                f.children,
                f.unexpanded,
                gen.field_expr(f, f.name),
                f,
            )
            for f in endpoint.body.fields
        ]
        template = _body_vars(gen, fields, name_prefix, setters, names, seeding)
    elif endpoint.body is not None:
        expr = gen.model(endpoint.body)
        if endpoint.body.is_list:
            expr = f"Array.from({{ length: rnd(1, 2) }}, () => ({expr}))"
        lines.append(f"req.setBody({expr});")
        if scalars:
            gen.incomplete.append(
                Incomplete(
                    "body",
                    "embedded body parameters together with a model body are not supported",
                )
            )
    elif scalars:
        scalar_fields: list[tuple] = [
            (p.name, p.type_name, p.constraints, False, None, False, None, p)
            for p in scalars
        ]
        template = _body_vars(gen, scalar_fields, name_prefix, setters, names, seeding)
    return RandomParts(
        unique_consts(setters), lines, filters, filter_names, gen.incomplete, template
    )


def random_request(
    endpoint: Endpoint, name_prefix: str = "random_", central: bool = False
) -> RandomResult:
    """One script for the whole request: parameter variables and the body object."""
    parts = random_parts(endpoint, name_prefix)
    lines = [s.code for s in parts.setters] + parts.request_lines
    return RandomResult(
        _wrap(lines, central),
        [s.var for s in parts.setters],
        parts.incomplete,
        parts.body_template,
    )
