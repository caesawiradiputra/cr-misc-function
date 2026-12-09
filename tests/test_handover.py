"""Tests for the ticket handover helper (CLAUDE/skills/handover/handover.py)."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "CLAUDE/skills/handover/handover.py"


@pytest.fixture
def ho() -> ModuleType:
    spec = importlib.util.spec_from_file_location("handover_under_test", SRC)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    path = tmp_path / "repo"
    path.mkdir()
    subprocess.run(["git", "init", "-q", str(path)], check=True)
    return path


T = "PROJ-1234"


@pytest.mark.parametrize("ticket", ["PROJ-1234", "my_slug.1", "a-b", "X"])
def test_valid_tickets(ho: ModuleType, ticket: str) -> None:
    assert ho.validate_ticket(ticket) == ticket


@pytest.mark.parametrize(
    "ticket", ["", "../x", "a/b", "a..b", " x", "a b", ".hidden", "x\\y"]
)
def test_invalid_tickets_are_refused(ho: ModuleType, ticket: str) -> None:
    with pytest.raises(ho.HandoverError):
        ho.validate_ticket(ticket)


def test_find_repo_from_a_subdirectory_and_an_explicit_path(
    ho, repo, monkeypatch
) -> None:
    sub = repo / "a" / "b"
    sub.mkdir(parents=True)
    monkeypatch.chdir(sub)
    assert ho.find_repo(None).resolve() == repo.resolve()
    monkeypatch.chdir(repo.parent)  # the umbrella folder above the repository
    assert ho.find_repo(str(repo)).resolve() == repo.resolve()


def test_find_repo_refuses_outside_a_repository(ho, tmp_path, monkeypatch) -> None:
    outside = tmp_path / "plain"
    outside.mkdir()
    monkeypatch.chdir(outside)
    with pytest.raises(ho.HandoverError, match="not inside a git repository"):
        ho.find_repo(None)
    with pytest.raises(ho.HandoverError):
        ho.find_repo(str(tmp_path / "missing"))


def test_paths(ho: ModuleType, tmp_path: Path) -> None:
    assert (
        ho.inventory_path(tmp_path, T)
        == tmp_path / "release" / T / "docs" / "HANDOVER.md"
    )
    with pytest.raises(ho.HandoverError):
        ho.inventory_path(tmp_path, "../x")


@pytest.mark.parametrize(
    "value",
    ["password=hunter2", "PWD: abc", "token=abc", "Token: xyz", "secret=1", "api_key=zz",
     "api-key: zz", "access_key=1", "https://user:pass@host/db"],
)  # fmt: skip
def test_credentials_are_refused(ho: ModuleType, value: str) -> None:
    with pytest.raises(ho.HandoverError, match="credential"):
        ho.check_value(value, "locator")


@pytest.mark.parametrize(
    "value",
    ["token_log", "password_reset", "secret_santa", "node N", "host H / database D"],
)
def test_ordinary_names_are_accepted(ho: ModuleType, value: str) -> None:
    assert ho.check_value(value, "object") == value


def test_secret_override_and_newline_rule(ho: ModuleType) -> None:
    assert ho.check_value("token=abc", "note", allow_secret_like=True) == "token=abc"
    with pytest.raises(ho.HandoverError, match="single line"):
        ho.check_value("a\nb", "note", allow_secret_like=True)


def test_row_split_and_join_escape_pipes(ho: ModuleType) -> None:
    cells = ["DataWorks", "ws W / flow F", "node a|b", "dev", "touched", "-"]
    line = ho.join_row(cells)
    assert "a\\|b" in line
    assert ho.split_row(line) == cells


def test_init_creates_the_file_and_refuses_twice(ho, repo) -> None:
    path = ho.cmd_init(repo, T, "fea/PROJ-1234-x")
    text = path.read_text()
    assert "# Handover: PROJ-1234" in text and "- Branch: `fea/PROJ-1234-x`" in text
    assert "| Platform | Locator | Object | Env | State | Source |" in text
    assert "## Notes" in text
    with pytest.raises(ho.HandoverError, match="already exists"):
        ho.cmd_init(repo, T, "fea/PROJ-1234-x")
    with pytest.raises(ho.HandoverError):
        ho.cmd_init(repo, "../x", "b")


def test_inventory_roundtrip_keeps_unknown_lines_malformed_rows_and_crlf(
    ho: ModuleType,
) -> None:
    text = (
        "# Handover: PROJ-1234\r\n\r\n- Branch: `b`\r\nan unknown line\r\n\r\n"
        "## Objects\r\n\r\n"
        "| Platform | Locator | Object | Env | State | Source |\r\n"
        "| --- | --- | --- | --- | --- | --- |\r\n"
        "| DataWorks | w / f | node N | dev | touched | - |\r\n"
        "| broken | row |\r\n\r\n## Notes\r\n\r\n- a note\r\n"
    )
    inv = ho.Inventory(text)
    assert inv.eol == "\r\n"
    rows, problems = inv.rows()
    assert len(rows) == 1 and rows[0][1][2] == "node N"
    assert len(problems) == 1 and "malformed" in problems[0]
    assert inv.dump() == text


def add(ho, repo, **kw):
    base = {"platform": "DataWorks", "locator": "workspace-w / workflow-f", "obj": "node N",
            "env": "dev", "state": "touched"}  # fmt: skip
    base.update(kw)
    return ho.cmd_add(repo, T, **base)


def table_rows(ho, repo):
    rows, problems = ho.load_inventory(repo, T).rows()
    return [cells for _, cells in rows], problems


@pytest.fixture
def inited(ho: ModuleType, repo: Path) -> Path:
    ho.cmd_init(repo, T, "fea/PROJ-1234-x")
    return repo


def test_add_inserts_a_row_and_upserts_by_normalised_key(ho, inited) -> None:
    assert add(ho, inited) == "added"
    assert (
        add(
            ho,
            inited,
            platform="dataworks",
            locator="workspace-w  /  workflow-f",
            obj="NODE n",
        )
        == "updated"
    )
    rows, _ = table_rows(ho, inited)
    assert len(rows) == 1
    assert rows[0][:5] == [
        "DataWorks",
        "workspace-w / workflow-f",
        "node N",
        "dev",
        "touched",
    ]


def test_same_object_in_another_env_is_another_row(ho, inited) -> None:
    add(ho, inited)
    add(ho, inited, env="prod")
    rows, _ = table_rows(ho, inited)
    assert [r[3] for r in rows] == ["dev", "prod"]


def test_planned_never_downgrades_touched_and_touched_upgrades(ho, inited) -> None:
    add(ho, inited, state="planned")
    assert table_rows(ho, inited)[0][0][4] == "planned"
    add(ho, inited, state="touched")
    assert table_rows(ho, inited)[0][0][4] == "touched"
    add(ho, inited, state="planned")
    assert table_rows(ho, inited)[0][0][4] == "touched"


def test_sources_append_normalised_and_deduplicated(ho, inited) -> None:
    add(ho, inited, source="./scratch//PROJ-1234\\dataworks/N")
    add(ho, inited, source="release/PROJ-1234/ddl/001_x.sql")
    add(ho, inited, source="scratch/PROJ-1234/dataworks/N")
    cell = table_rows(ho, inited)[0][0][5]
    assert ho.split_list(cell) == [
        "scratch/PROJ-1234/dataworks/N",
        "release/PROJ-1234/ddl/001_x.sql",
    ]


@pytest.mark.parametrize("source", ["../outside", "a/../../b", "/etc/passwd"])
def test_sources_outside_the_repository_are_refused(ho, inited, source) -> None:
    with pytest.raises(ho.HandoverError):
        add(ho, inited, source=source)


def test_an_absolute_path_inside_the_repository_becomes_relative(ho, inited) -> None:
    add(ho, inited, source=str(inited / "scratch" / T / "x.sql"))
    assert ho.split_list(table_rows(ho, inited)[0][0][5]) == ["scratch/PROJ-1234/x.sql"]


@pytest.mark.parametrize(
    ("field", "value"),
    [("platform", "Nope"), ("env", "stage"), ("state", "applied"), ("locator", ""), ("obj", ""),
     ("locator", "a\nb"), ("obj", "password=x")],
)  # fmt: skip
def test_add_validates_every_field(ho, inited, field, value) -> None:
    with pytest.raises(ho.HandoverError):
        add(ho, inited, **{field: value})
    assert table_rows(ho, inited)[0] == []


def test_a_name_with_a_pipe_is_escaped_and_survives(ho, inited) -> None:
    add(ho, inited, obj="node a|b")
    assert table_rows(ho, inited)[0][0][2] == "node a|b"


def test_remove_deletes_only_the_matching_row(ho, inited) -> None:
    add(ho, inited)
    add(ho, inited, obj="node M")
    assert (
        ho.cmd_remove(
            inited, T, "DataWorks", "workspace-w / workflow-f", "NODE n", "dev"
        )
        is True
    )
    assert [r[2] for r in table_rows(ho, inited)[0]] == ["node M"]
    assert ho.cmd_remove(inited, T, "DataWorks", "x", "y", "dev") is False


def test_note_appends_in_the_notes_section_with_the_credential_check(
    ho, inited
) -> None:
    ho.cmd_note(inited, T, "ask the data owner first")
    ho.cmd_note(inited, T, "blocked on access")
    text = ho.cmd_show(inited, T)
    assert (
        text.index("## Notes")
        < text.index("- ask the data owner first")
        < text.index("- blocked on access")
    )
    with pytest.raises(ho.HandoverError):
        ho.cmd_note(inited, T, "password=abc")
    with pytest.raises(ho.HandoverError):
        ho.cmd_note(inited, T, "two\nlines")


def test_set_branch_replaces_the_branch_line(ho, inited) -> None:
    ho.cmd_set_branch(inited, T, "fix/PROJ-1234-y")
    assert "- Branch: `fix/PROJ-1234-y`" in ho.cmd_show(inited, T)
    assert ho.cmd_show(inited, T).count("- Branch:") == 1


def test_writes_preserve_unknown_lines_malformed_rows_notes_and_crlf(
    ho, inited
) -> None:
    path = ho.inventory_path(inited, T)
    original = (
        "# Handover: PROJ-1234\r\n\r\n- Branch: `b`\r\nan unknown line\r\n\r\n## Objects\r\n\r\n"
        + ho.HEADER_LINE + "\r\n" + ho.SEPARATOR_LINE + "\r\n"
        "| broken | row |\r\n\r\n## Notes\r\n\r\n- keep me\r\n"
    )  # fmt: skip
    path.write_bytes(original.encode())
    add(ho, inited)
    ho.cmd_note(inited, T, "another")
    ho.cmd_set_branch(inited, T, "c")
    text = path.read_bytes().decode()
    assert text.count("\r\n") == text.count("\n")  # still CRLF everywhere
    for kept in (
        "an unknown line",
        "| broken | row |",
        "- keep me",
        "- another",
        "- Branch: `c`",
    ):
        assert kept in text
    assert "node N" in text
    rows, problems = ho.load_inventory(inited, T).rows()
    assert len(rows) == 1 and len(problems) == 1


def test_missing_file_is_a_clear_error(ho, repo) -> None:
    with pytest.raises(ho.HandoverError, match="run init"):
        ho.load_inventory(repo, T)


def render(ho, repo, status="Data Development", date="2026-10-16"):
    return ho.render(repo, T, status, date)


@pytest.fixture
def two(ho: ModuleType, inited: Path) -> Path:
    add(ho, inited)
    add(
        ho,
        inited,
        platform="Hologres",
        locator="host-h / db / schema-s",
        obj="table T",
        state="planned",
    )
    return inited


def test_render_has_marker_status_groups_branch_notes_and_details(ho, two) -> None:
    ho.cmd_note(two, T, "ask the data owner")
    text = render(ho, two)
    lines = text.splitlines()
    assert lines[0] == "Handover inventory for PROJ-1234 (edited in place)"
    assert "Updated: 2026-10-16" in lines
    assert "Status: Data Development | planned: 1 | touched: 1" in lines
    assert lines.index("DataWorks") < lines.index("Hologres")
    assert "- node N | workspace-w / workflow-f | dev | touched" in lines
    for want in (
        "Branch: fea/PROJ-1234-x",
        "- ask the data owner",
        "Details: release/PROJ-1234/docs/HANDOVER.md",
    ):
        assert want in text
    assert "Fingerprint" not in text


def touch(repo: Path, rel: str) -> None:
    p = repo / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("x")


def test_check_lists_files_with_no_source_and_names_the_scanned_directories(
    ho, inited
) -> None:
    touch(inited, "release/PROJ-1234/ddl/001_a.sql")
    touch(inited, "release/PROJ-1234/ddl/002_b.sql")
    touch(inited, "scratch/PROJ-1234/dataworks/N/node.json")
    touch(inited, "scratch/PROJ-1234/CONTEXT.md")
    touch(inited, "scratch/PROJ-1234/docs/sample.csv")
    add(ho, inited, source="release/PROJ-1234/ddl/001_a.sql")
    add(
        ho, inited, obj="node M", source="scratch/PROJ-1234/dataworks/N"
    )  # a directory source
    scanned, unmatched = ho.cmd_check(inited, T)
    assert scanned == ["release/PROJ-1234/ddl", "scratch/PROJ-1234"]
    assert unmatched == ["release/PROJ-1234/ddl/002_b.sql"]


def test_check_with_no_folders_scans_nothing(ho, inited) -> None:
    assert ho.cmd_check(inited, T) == ([], [])


def run_cli(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SRC), *args], capture_output=True, text=True, cwd=cwd
    )


def test_the_cli_reports_errors_without_a_traceback(ho, repo, tmp_path) -> None:
    r = run_cli("show", "--ticket", T, "--repo", str(repo), cwd=tmp_path)
    assert r.returncode != 0 and "run init" in r.stderr and "Traceback" not in r.stderr
    r = run_cli("show", "--ticket", "../x", "--repo", str(repo), cwd=tmp_path)
    assert r.returncode != 0 and "invalid ticket" in r.stderr
    r = run_cli(
        "show", "--ticket", T, cwd=tmp_path
    )  # the umbrella folder is not a repository
    assert r.returncode != 0 and "not inside a git repository" in r.stderr


def test_the_cli_check_and_remove_report_their_result(ho, repo, tmp_path) -> None:
    base = ["--repo", str(repo)]
    run_cli("init", "--ticket", T, "--branch", "b", *base, cwd=tmp_path)
    touch(repo, "release/PROJ-1234/ddl/001_a.sql")
    r = run_cli("check", "--ticket", T, *base, cwd=tmp_path)
    assert "release/PROJ-1234/ddl" in r.stdout and "001_a.sql" in r.stdout
    r = run_cli("remove", "--ticket", T, "--platform", "Hive", "--locator", "x", "--object", "y",
                "--env", "dev", *base, cwd=tmp_path)  # fmt: skip
    assert r.returncode == 1 and "no such row" in r.stdout


def text(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def test_the_cli_round_trip(ho, repo, tmp_path) -> None:
    base = ["--repo", str(repo)]
    assert (
        run_cli("init", "--ticket", T, "--branch", "b", *base, cwd=tmp_path).returncode
        == 0
    )
    r = run_cli("add", "--ticket", T, "--platform", "dataworks", "--locator", "w / f", "--object",
                "node N", "--env", "dev", "--state", "touched", *base, cwd=tmp_path)  # fmt: skip
    assert r.returncode == 0 and "added" in r.stdout
    assert (
        run_cli(
            "note", "--ticket", T, "--text", "ask the owner", *base, cwd=tmp_path
        ).returncode
        == 0
    )
    r = run_cli("render", "--ticket", T, "--jira-status", "Testing", "--date", "2026-10-16", *base, cwd=tmp_path)  # fmt: skip
    assert r.returncode == 0 and "Status: Testing | planned: 0 | touched: 1" in r.stdout
    assert run_cli("show", "--ticket", T, *base, cwd=tmp_path).stdout.startswith(
        "# Handover: PROJ-1234"
    )
    assert not (repo / "scratch").exists()


def test_removed_commands_are_gone(ho) -> None:
    for word in (
        "plan-sync",
        "begin-post",
        "mark-posted",
        "adopt",
        "close",
        "reopen",
        "changed",
    ):
        r = run_cli(word, "--ticket", T)
        assert r.returncode != 0 and "invalid choice" in r.stderr


def test_handover_command_and_skill_exist() -> None:
    cmd = text("CLAUDE/commands/handover.md")
    assert cmd.startswith("---\ndescription:") and "handover.py" in cmd
    assert "handover.py init" in text("CLAUDE/skills/handover/SKILL.md")


def test_no_automatic_hooks_in_other_commands() -> None:
    for name in (
        "CLAUDE/commands/commit.md",
        "CLAUDE/commands/generate-pr-message.md",
        "CLAUDE/skills/jira-ticket-kickoff/SKILL.md",
        "CLAUDE/CLAUDE.md",
    ):
        assert "handover.py" not in text(name), name
