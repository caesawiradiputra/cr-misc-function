"""Endpoint identity, request and file names, collisions and the add-only plan.

The plan is pure: it takes discovered endpoints and the state of an existing
collection and says what may be added. It never overwrites, deletes or renames;
anything unclear (a collision, a changed endpoint, a disappeared one) is listed for
the user to decide. Names are compared case-folded, because the collection lives on
a Windows disk. Python 3.9 and newer, stdlib only.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from bruno_discover import Endpoint
from bruno_params import Source

NOISE = re.compile(r"^(api|v\d+)$", re.IGNORECASE)
INVALID = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
PARAM = re.compile(r"^\{([^}:]+)(?::[^}]*)?\}$")
RESERVED = {
    "CON",
    "PRN",
    "AUX",
    "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}


@dataclass
class DocEntry:
    """What `docs/requests/` recorded about one endpoint."""

    identity: str
    function: str
    signature: list[str]
    files: list[str]


@dataclass
class ExistingState:
    files: set[str]
    docs: dict[str, DocEntry]


@dataclass
class Planned:
    endpoint: Endpoint
    identity: str
    folder: str
    fixed_name: str
    random_name: str
    files: tuple[str, str]


@dataclass
class Collision:
    reason: str
    identities: list[str]
    sources: list[Source]
    files: list[str] = field(default_factory=list)


@dataclass
class Changed:
    identity: str
    before: list[str]
    now: list[str]


@dataclass
class Plan:
    add: list[Planned] = field(default_factory=list)
    collisions: list[Collision] = field(default_factory=list)
    conflicts: list[Collision] = field(default_factory=list)
    changed: list[Changed] = field(default_factory=list)
    unchanged: list[str] = field(default_factory=list)
    disappeared: list[str] = field(default_factory=list)
    possible_renames: list[tuple[str, str]] = field(default_factory=list)


def normalize_path(path: str) -> str:
    cleaned = re.sub(r"\{([^}:]+):[^}]*\}", r"{\1}", path)
    cleaned = re.sub(r"/{2,}", "/", cleaned)
    if not cleaned.startswith("/"):
        cleaned = "/" + cleaned
    return cleaned.rstrip("/") or "/"


def identity(ep: Endpoint) -> str:
    """Method plus the full resolved path; parameter names kept, converters dropped."""
    return f"{ep.method.upper()} {normalize_path(ep.path)}"


def signature(ep: Endpoint) -> list[str]:
    items = sorted(f"{p.name}:{p.location}" for p in ep.params)
    if ep.body is not None:
        items.append(f"body:{ep.body.name}")
    return items


def safe_name(text: str, limit: int = 80) -> str:
    cleaned = re.sub(r"\s+", " ", INVALID.sub(" ", text)).strip(" .")
    return cleaned[:limit].strip(" .") or "unnamed"


def windows_safe(name: str) -> str:
    """Prefix a name that Windows reserves (`CON`, `aux.txt`, `LPT1`)."""
    return "_" + name if name.split(".")[0].upper() in RESERVED else name


def _segments(path: str) -> list[str]:
    return [s for s in normalize_path(path).split("/") if s and not NOISE.match(s)]


def _words(text: str) -> list[str]:
    return [w for w in re.split(r"[\s\-_.]+", INVALID.sub(" ", text.lower())) if w]


def _resource(path: str) -> str:
    tokens: list[str] = []
    previous = ""
    for segment in _segments(path):
        match = PARAM.match(segment)
        if match:
            words = _words(match.group(1))
            if len(words) > 1 and words[0] == previous.removesuffix("s"):
                words = words[1:]
            tokens.extend(["by", *words])
        else:
            words = _words(segment)
            tokens.extend(words)
            previous = words[-1] if words else previous
    return " ".join(tokens) or "root"


VERBS = {
    "get", "list", "find", "search", "fetch", "create", "add", "update", "delete",
    "remove", "set", "check", "upload", "download", "export", "import", "send",
    "validate", "calculate", "generate",
}  # fmt: skip


def _action_name(ep: Endpoint) -> str | None:
    """`get_by_priority` under `/phone` -> `get phone by priority`, else None."""
    segments = _segments(ep.path)
    if not segments or PARAM.match(segments[-1]):
        return None
    words = _words(segments[-1])
    if not words or words[0] not in VERBS:
        return None
    resource = (
        _words(segments[-2])
        if len(segments) > 1 and not PARAM.match(segments[-2])
        else []
    )
    if resource and words[1 : 1 + len(resource)] != resource:
        words = [words[0], *resource, *words[1:]]
    return " ".join(words)


def request_names(ep: Endpoint) -> tuple[str, str]:
    """`<Action> <resource> (fixed)` and `(random)`; the file name equals the name.

    The method is not repeated (Bruno shows it). An action path such as
    `/phone/api/get_by_priority` becomes `Get phone by priority`; any other path
    keeps `<Method> <resource>`.
    """
    action = _action_name(ep)
    base = safe_name(
        action.capitalize()
        if action
        else f"{ep.method.capitalize()} {_resource(ep.path)}"
    )
    return f"{base} (fixed)", f"{base} (random)"


def folder_for(ep: Endpoint) -> str:
    if ep.tags:
        return windows_safe(safe_name(ep.tags[0]))
    for segment in _segments(ep.path):
        if not PARAM.match(segment):
            return windows_safe(safe_name(segment.lower()))
    return "root"


def group_folders(endpoints: list[Endpoint]) -> dict[str, str]:
    """Identity -> `<tag>/<last segment>` for routes of one tag that are siblings.

    Siblings share the parent path and the same set of (parameter name, location)
    pairs, and end in a static segment. When a sibling set has two or more different
    last segments, each of its endpoints gets its own sub-folder (a lower-case,
    Windows-safe segment). Computed over every discovered endpoint, so the folder of
    an endpoint does not depend on what the collection already holds.
    """
    by_tag: dict[str, list[Endpoint]] = {}
    for ep in endpoints:
        by_tag.setdefault(folder_for(ep).casefold(), []).append(ep)
    out: dict[str, str] = {}
    for eps in by_tag.values():
        siblings: dict[tuple, list[Endpoint]] = {}
        for ep in eps:
            segments = [s for s in normalize_path(ep.path).split("/") if s]
            if not segments or PARAM.match(segments[-1]):
                continue
            params = tuple(sorted({(p.name, p.location) for p in ep.params}))
            siblings.setdefault(("/".join(segments[:-1]), params), []).append(ep)
        for group in siblings.values():
            lasts = {normalize_path(e.path).rsplit("/", 1)[-1].lower() for e in group}
            if len(lasts) < 2:
                continue
            for e in group:
                last = normalize_path(e.path).rsplit("/", 1)[-1].lower()
                out[identity(e)] = f"{folder_for(e)}/{windows_safe(safe_name(last))}"
    return out


def _planned(ep: Endpoint, folder: str | None = None) -> Planned:
    folder = folder or folder_for(ep)
    fixed, random_ = request_names(ep)
    return Planned(
        ep,
        identity(ep),
        folder,
        fixed,
        random_,
        (f"{folder}/{fixed}.yml", f"{folder}/{random_}.yml"),
    )


def plan(
    endpoints: list[Endpoint], existing: ExistingState, group: bool = False
) -> Plan:
    result = Plan()
    grouped = group_folders(endpoints) if group else {}
    groups: dict[str, list[Endpoint]] = {}
    for ep in endpoints:
        groups.setdefault(identity(ep), []).append(ep)

    candidates: list[Planned] = []
    for ident, eps in groups.items():
        if len(eps) > 1:
            result.conflicts.append(
                Collision(
                    "the same method and path is declared more than once; "
                    "needs a naming decision",
                    [ident],
                    [e.source for e in eps],
                )
            )
        elif ident in existing.docs:
            before, now = existing.docs[ident].signature, signature(eps[0])
            if before != now:
                result.changed.append(Changed(ident, before, now))
            else:
                result.unchanged.append(ident)
        else:
            candidates.append(_planned(eps[0], grouped.get(ident)))

    by_file: dict[str, list[Planned]] = {}
    for cand in candidates:
        for path in cand.files:
            by_file.setdefault(path.casefold(), []).append(cand)
    clashed = {id(c) for same in by_file.values() if len(same) > 1 for c in same}
    seen: set[frozenset[int]] = set()
    for same in by_file.values():
        key = frozenset(id(c) for c in same)
        if len(same) > 1 and key not in seen:
            seen.add(key)
            result.collisions.append(
                Collision(
                    "two endpoints map to the same file name; needs a naming decision",
                    [c.identity for c in same],
                    [c.endpoint.source for c in same],
                    sorted({p for c in same for p in c.files}),
                )
            )

    present = {path.casefold(): path for path in existing.files}
    for cand in candidates:
        if id(cand) in clashed:
            continue
        hits = [present[p.casefold()] for p in cand.files if p.casefold() in present]
        if hits:
            result.collisions.append(
                Collision(
                    "a file with this name already exists and is not overwritten; "
                    "needs a naming decision",
                    [cand.identity],
                    [cand.endpoint.source],
                    hits,
                )
            )
        else:
            result.add.append(cand)

    result.disappeared = [i for i in existing.docs if i not in groups]
    for old in result.disappeared:
        doc = existing.docs[old]
        for cand in result.add:
            if (
                cand.endpoint.function == doc.function
                and signature(cand.endpoint) == doc.signature
            ):
                result.possible_renames.append((old, cand.identity))
    return result
