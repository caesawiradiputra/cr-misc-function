"""Task 6: render the collection files and write them add-only."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent / "support"))

from bruno_fixtures import write_app  # noqa: E402
from bruno_loader import load  # noqa: E402
from bruno_node import needs_node, run_pipeline  # noqa: E402


@pytest.fixture()
def disc():
    return load("bruno_discover")


@pytest.fixture()
def ren():
    return load("bruno_render")


@pytest.fixture()
def launch():
    return load("bruno_launch")


def ep(disc, method="GET", path="/items", params=None, body=None, doc=None, tags=None):
    return disc.Endpoint(
        method,
        path,
        tags or [],
        "handler",
        doc,
        disc.Source("app/x.py", 3),
        params or [],
        body,
    )


def result(disc, endpoints, auth=None, token=None, skipped=None):
    return disc.DiscoveryResult(True, endpoints, skipped or [], auth, token)


def local(launch, url="http://localhost:5000"):
    return launch.LaunchResult(url, None, [])


def scalar(text, key):
    """Value of the first `key: "..."` line, decoded from its JSON-style quoting."""
    for line in text.splitlines():
        stripped = line.strip().lstrip("- ")
        if stripped.startswith(key + ": "):
            return json.loads(stripped[len(key) + 2 :])
    raise AssertionError(f"{key} not found in:\n{text}")


def app_result(tmp_path, disc):
    write_app(tmp_path)
    return disc.discover(tmp_path)


def test_layout_matches_spec(tmp_path, disc, ren, launch):
    r = ren.render_collection(app_result(tmp_path, disc), "orders", local(launch))
    files = r.files
    assert {"opencollection.yml", ".gitignore"} <= set(files)
    assert {f"environments/{e}.yml" for e in ("LOCAL", "DEV", "PROD")} <= set(files)
    assert "orders/folder.yml" in files
    assert "orders/Get orders by id (fixed).yml" in files
    assert "orders/Get orders by id (random).yml" in files
    assert not any(p.startswith("auth/") for p in files)
    root = files["opencollection.yml"]
    assert "- docs" in root and "- node_modules" in root and "- .git" in root
    ignore = files[".gitignore"].splitlines()
    assert ".env*" in ignore and "node_modules/" in ignore and ".DS_Store" in ignore


def test_environments_identical_variable_names_secrets_empty(disc, ren, launch):
    auth = disc.AuthFinding("api_key_header", "apikey", disc.Source("m.py", 1))
    r = ren.render_collection(result(disc, [ep(disc)], auth), "svc", local(launch))
    names = {}
    for env in ("LOCAL", "DEV", "PROD"):
        text = r.files[f"environments/{env}.yml"]
        lines = [x.strip() for x in text.splitlines()]
        names[env] = [x for x in lines if x.startswith(("- name:", "name:"))][1:]
        assert "- secret: true" in lines
        secret_block = text.split("- secret: true")[1].split("- name:")[0]
        assert "value:" not in secret_block
    assert names["LOCAL"] == names["DEV"] == names["PROD"]
    assert any("apiKey" in n for n in names["DEV"])


def test_local_base_url_comes_from_launch_settings_and_dev_prod_are_placeholders(
    disc, ren, launch
):
    r = ren.render_collection(
        result(disc, [ep(disc)]), "svc", local(launch, "http://localhost:5123")
    )
    assert scalar(r.files["environments/LOCAL.yml"], "value") == (
        "http://localhost:5123"
    )
    assert scalar(r.files["environments/DEV.yml"], "value") == "https://<dev-host>"
    assert scalar(r.files["environments/PROD.yml"], "value") == "https://<prod-host>"
    joined = " ".join(r.placeholders)
    assert "DEV" in joined and "PROD" in joined


def test_base_url_description_mentions_proxy_prefix(disc, ren, launch):
    r = ren.render_collection(result(disc, [ep(disc)]), "svc", local(launch))
    for env in ("DEV", "PROD"):
        text = r.files[f"environments/{env}.yml"].lower()
        assert "proxy" in text and "prefix" in text
    assert any("proxy" in p.lower() for p in r.placeholders)


def test_request_urls_use_baseUrl_and_prefix(tmp_path, disc, ren, launch):
    r = ren.render_collection(app_result(tmp_path, disc), "orders", local(launch))
    text = r.files["orders/Get orders by id (fixed).yml"]
    assert scalar(text, "url") == "{{baseUrl}}/api/v1/orders/:order_id"
    assert "type: path" in text


def test_fixed_has_no_script_random_has_before_request_script(disc, ren, launch):
    p = disc.Param("limit", "query", "int", True, None, {"ge": 1, "le": 5})
    r = ren.render_collection(
        result(disc, [ep(disc, params=[p], doc="Example input parameter:\nlimit: 3")]),
        "svc",
        local(launch),
    )
    fixed = next(t for k, t in r.files.items() if k.endswith("(fixed).yml"))
    rand = next(t for k, t in r.files.items() if k.endswith("(random).yml"))
    assert "scripts" not in fixed
    # the folder holds the setup (one endpoint in it); the request stays thin
    folder = r.files["items/folder.yml"]
    assert "type: before-request" in folder
    assert 'bru.setVar("random_limit"' in folder and "runtime:" not in rand
    assert "{{random_limit}}" in rand
    assert '"3"' in fixed


def test_auth_header_value_is_a_variable(disc, ren, launch):
    auth = disc.AuthFinding("api_key_header", "apikey", disc.Source("m.py", 1))
    r = ren.render_collection(result(disc, [ep(disc)], auth), "svc", local(launch))
    for key, text in r.files.items():
        if key.startswith("items/") and key.endswith(").yml"):
            assert "name: apikey" in text
            assert 'value: "{{apiKey}}"' in text
    bearer = disc.AuthFinding("bearer", None, disc.Source("m.py", 1))
    r2 = ren.render_collection(result(disc, [ep(disc)], bearer), "svc", local(launch))
    text = next(t for k, t in r2.files.items() if k.endswith("(fixed).yml"))
    assert "name: Authorization" in text
    assert 'value: "Bearer {{bearerToken}}"' in text
    assert "token:" not in text
    assert "bearerToken" in r2.files["environments/DEV.yml"]


def test_api_key_query_adds_a_query_parameter(disc, ren, launch):
    auth = disc.AuthFinding("api_key_query", "api_key", disc.Source("m.py", 1))
    r = ren.render_collection(result(disc, [ep(disc)], auth), "svc", local(launch))
    text = next(t for k, t in r.files.items() if k.endswith("(fixed).yml"))
    assert "name: api_key" in text and 'value: "{{apiKey}}"' in text
    assert "?api_key={{apiKey}}" in scalar(text, "url")


@pytest.mark.parametrize(
    "sample",
    ["a: b", 'say "hi"', "line1\nline2", "# not a comment", "- leading dash", "x #y"],
)
def test_yaml_unsafe_sample_values_quoted(sample, disc, ren, launch):
    p = disc.Param("q", "query", "str", True, sample)
    r = ren.render_collection(
        result(disc, [ep(disc, params=[p])]), "svc", local(launch)
    )
    text = next(t for k, t in r.files.items() if k.endswith("(fixed).yml"))
    assert scalar(text.split("params:")[1], "value") == sample


def test_double_brace_sample_becomes_todo_and_is_reported(disc, ren, launch):
    p = disc.Param("q", "query", "str", True, "{{secret}}")
    r = ren.render_collection(
        result(disc, [ep(disc, params=[p])]), "svc", local(launch)
    )
    text = next(t for k, t in r.files.items() if k.endswith("(fixed).yml"))
    assert "{{secret}}" not in text
    assert scalar(text.split("params:")[1], "value") == "TODO"
    assert any("q" in t for t in r.todos)


def test_name_safety(tmp_path, disc, ren, launch):
    for bad in ("my repo", "..", "a/b", 'x:y*z?"<>|', "con", ""):
        name = ren.collection_dir_name(bad)
        assert name and "/" not in name and "\\" not in name
        assert not set('<>:"|?*').intersection(name)
        assert name not in {".", ".."} and name.upper() != "CON"
        assert (tmp_path / name).resolve().parent == tmp_path.resolve()
    r = ren.render_collection(result(disc, [ep(disc)]), 'we"ird: name', local(launch))
    assert scalar(r.files["opencollection.yml"], "name") == 'we"ird: name'


def test_optional_param_without_example_disabled_in_fixed_filled_in_random(
    disc, ren, launch
):
    p = disc.Param("tag", "query", "str", False, None, {})
    r = ren.render_collection(
        result(disc, [ep(disc, params=[p])]), "svc", local(launch)
    )
    fixed = next(t for k, t in r.files.items() if k.endswith("(fixed).yml"))
    rand = next(t for k, t in r.files.items() if k.endswith("(random).yml"))
    block = fixed.split("name: tag")[1].split("auth:")[0]
    assert "disabled: true" in block
    assert "disabled" not in rand
    assert "{{random_tag}}" in rand
    assert "tag=" not in scalar(fixed, "url")


def test_json_body_fixed_and_random(disc, ren, launch):
    f = disc.FieldSpec("name", "str", True, "Ann")
    model = disc.ModelSpec("C", [f], disc.Source("m.py", 1))
    r = ren.render_collection(
        result(disc, [ep(disc, "POST", "/c", body=model)]), "svc", local(launch)
    )
    fixed = next(t for k, t in r.files.items() if k.endswith("(fixed).yml"))
    rand = next(t for k, t in r.files.items() if k.endswith("(random).yml"))
    assert "type: json" in fixed and '"name": "Ann"' in fixed
    # an object body is written in the Body tab with the random variables
    assert '"name": "{{random_name}}"' in rand and "req.setBody(" not in rand
    assert 'bru.setVar("random_name"' in r.files["c/folder.yml"]


def test_list_body_keeps_set_body_and_shows_a_shape_preview(disc, ren, launch):
    f = disc.FieldSpec("name", "str", True, "Ann")
    model = disc.ModelSpec("C", [f], disc.Source("m.py", 1), None, True)
    r = ren.render_collection(
        result(disc, [ep(disc, "POST", "/c", body=model)]), "svc", local(launch)
    )
    rand = next(t for k, t in r.files.items() if k.endswith("(random).yml"))
    assert "req.setBody(" in rand
    assert "<random: set by the before-request script>" in rand
    assert "{}" not in rand.split("data:")[1].split("auth:")[0]


def test_every_request_gets_a_docs_section_from_the_code_only(disc, ren, launch):
    f = disc.FieldSpec("mode", "str", False, None, {"enum": ["a", "b"]})
    model = disc.ModelSpec("C", [f], disc.Source("m.py", 1))
    p = disc.Param("q", "query", "int", True)
    e = ep(disc, "POST", "/c", params=[p], body=model, doc="Makes a thing.\n\nDetails.")
    e.return_keys = ["result", "total"]
    r = ren.render_collection(result(disc, [e]), "svc", local(launch))
    for key, text in r.files.items():
        if not key.endswith(").yml"):
            continue
        docs = text.split("\ndocs: |-\n", 1)[1]
        assert "Makes a thing." in docs and "Details." not in docs
        assert "Handler `handler` (`app/x.py:3`)." in docs
        assert "| `q` | query | `int` | required |" in docs
        assert "| `mode` | `str` | optional |" in docs
        assert "### Allowed values" in docs and "`a`, `b`" in docs
        assert "Fields: `result`, `total`." in docs
        assert "TODO" not in docs.split("### About this request")[0]
    fixed = next(t for k, t in r.files.items() if k.endswith("(fixed).yml"))
    assert "Fixed values." in fixed


def test_form_params_become_form_body(disc, ren, launch):
    p = disc.Param("user", "form", "str", True, "ann")
    r = ren.render_collection(
        result(disc, [ep(disc, "POST", "/f", params=[p])]), "svc", local(launch)
    )
    fixed = next(t for k, t in r.files.items() if k.endswith("(fixed).yml"))
    rand = next(t for k, t in r.files.items() if k.endswith("(random).yml"))
    assert "type: form-urlencoded" in fixed
    assert "{{random_user}}" in rand
    assert 'bru.setVar("random_user"' in r.files["f/folder.yml"]


def test_settings_defaults_and_flat_layout(disc, ren, launch):
    r = ren.render_collection(result(disc, [ep(disc)]), "svc", local(launch))
    text = next(t for k, t in r.files.items() if k.endswith("(fixed).yml"))
    for line in (
        "timeout: 0",
        "followRedirects: true",
        "maxRedirects: 5",
        "forwardAuthorizationHeader: true",
        "auth: inherit",
        "type: http",
    ):
        assert line in text
    assert "\n  bearer:" not in text


def test_generate_refuses_nonempty_folder_without_docs(tmp_path, disc, ren, launch):
    out = tmp_path / "out"
    out.mkdir()
    (out / "mine.txt").write_text("keep", encoding="utf-8")
    r = ren.render_collection(result(disc, [ep(disc)]), "svc", local(launch))
    rep = ren.write_collection(r.files, out)
    assert rep.refused and not rep.written
    assert (out / "mine.txt").read_text(encoding="utf-8") == "keep"
    assert [p.name for p in out.iterdir()] == ["mine.txt"]


def test_write_never_overwrites(tmp_path, disc, ren, launch):
    out = tmp_path / "out"
    r = ren.render_collection(result(disc, [ep(disc)]), "svc", local(launch))
    first = ren.write_collection(r.files, out)
    assert first.written and not first.refused
    target = out / "items" / "Get items (fixed).yml"
    target.write_text("EDITED by the user", encoding="utf-8")
    (out / "docs").mkdir()
    again = ren.write_collection(r.files, out)
    assert not again.refused
    assert target.read_text(encoding="utf-8") == "EDITED by the user"
    assert "items/Get items (fixed).yml" in again.skipped_existing


def test_write_never_leaves_the_output_root(tmp_path, ren):
    out = tmp_path / "out"
    rep = ren.write_collection({"../escape.yml": "x", "ok.yml": "y"}, out)
    assert not (tmp_path / "escape.yml").exists()
    assert rep.refused


def test_case_only_difference_is_not_overwritten(tmp_path, ren):
    out = tmp_path / "out"
    out.mkdir()
    (out / "docs").mkdir()
    (out / "Items.yml").write_text("user", encoding="utf-8")
    rep = ren.write_collection({"items.yml": "generated"}, out)
    assert (out / "Items.yml").read_text(encoding="utf-8") == "user"
    assert "items.yml" in rep.skipped_existing


def test_report_lists_found_written_skipped_todos_auth_placeholders(
    tmp_path, disc, ren, launch
):
    write_app(tmp_path)
    found = disc.discover(tmp_path)
    r = ren.render_collection(found, "orders", local(launch))
    text = "\n".join(r.report_lines())
    assert "endpoint(s) found" in text
    assert "requests to write" in text
    assert "not mounted" in text or "unmounted" in text
    assert "TODO" in text
    assert "auth" in text
    assert "baseUrl" in text and "DEV" in text and "PROD" in text


# ---- final review fixes


def test_write_rolls_back_files_it_created_when_a_write_fails(tmp_path, ren):
    out = tmp_path / "out"
    out.mkdir()
    (out / "docs").mkdir()
    (out / "blocker").write_text("a file where a folder is needed", encoding="utf-8")
    rep = ren.write_collection({"a.yml": "1", "blocker/x.yml": "2", "b.yml": "3"}, out)
    assert rep.refused and not rep.written
    assert not (out / "a.yml").exists() and not (out / "b.yml").exists()
    assert (out / "blocker").read_text(
        encoding="utf-8"
    ) == "a file where a folder is needed"


# ---- shared helpers (the collection-level script defines them once)


def test_helpers_are_defined_once_in_the_collection_script(disc, ren, launch):
    p = disc.Param("n", "query", "int", True, None, {"ge": 1, "le": 3})
    r = ren.render_collection(
        result(disc, [ep(disc, params=[p])]), "svc", local(launch)
    )
    root = r.files["opencollection.yml"]
    assert "globalThis.__lib = { rnd, pick, chars, ALNUM, fake };" in root
    assert "const fake = (() => {" in root
    folder = r.files["items/folder.yml"]
    assert "const { rnd, pick, chars, ALNUM, fake } = globalThis.__lib;" in folder
    assert "const rnd" not in folder
    fixed = next(t for k, t in r.files.items() if k.endswith("(fixed).yml"))
    assert "scripts" not in fixed


def test_helpers_stay_inline_for_a_collection_made_before_the_shared_helpers(
    disc, ren, launch
):
    p = disc.Param("n", "query", "int", True, None, {"ge": 1, "le": 3})
    r = ren.render_collection(
        result(disc, [ep(disc, params=[p])]),
        "svc",
        local(launch),
        central_helpers=False,
    )
    assert "globalThis" not in r.files["opencollection.yml"]
    rand = next(t for k, t in r.files.items() if k.endswith("(random).yml"))
    assert "const rnd" in rand and "globalThis" not in rand


def test_no_endpoint_means_no_helper_script(disc, ren, launch):
    r = ren.render_collection(result(disc, []), "svc", local(launch))
    assert "scripts" not in r.files["opencollection.yml"]


# ---- folder scripts: sub-folders, thin random requests, one optional filter at a time


@pytest.fixture()
def idn():
    return load("bruno_identity")


@pytest.fixture()
def vals():
    return load("bruno_values")


def code_of(text):
    """The first script `code: |-` block of a request or folder file, dedented."""
    lines = text.splitlines()
    start = next(i for i, ln in enumerate(lines) if ln.strip().startswith("code: |-"))
    out = []
    for ln in lines[start + 1 :]:
        if ln.startswith("        ") or not ln.strip():
            out.append(ln[8:])
        else:
            break
    return "\n".join(out).rstrip("\n") + "\n"


def param_block(text, name):
    lines = text.splitlines()
    start = next(i for i, ln in enumerate(lines) if ln.strip() == f"- name: {name}")
    block = [lines[start]]
    for ln in lines[start + 1 :]:
        if ln.strip().startswith("- name:") or not ln.startswith("      "):
            break
        block.append(ln)
    return "\n".join(block)


def sibling(disc, last, value, params=None, method="GET"):
    """A route of tag `catalog` whose docstring example gives `code` a value."""
    params = (
        params if params is not None else [disc.Param("code", "query", "str", True)]
    )
    return ep(
        disc,
        method,
        f"/x/{last}",
        params=params,
        doc=f"Example input parameter\n  code: {value}\n",
        tags=["catalog"],
    )


def two_siblings(disc, **kw):
    return [sibling(disc, "a", "CODE-A", **kw), sibling(disc, "b", "CODE-B", **kw)]


def build(disc, ren, launch, eps, **kw):
    return ren.render_collection(result(disc, eps), "svc", local(launch), **kw)


def random_file(r, folder):
    return next(
        t
        for k, t in r.files.items()
        if k.startswith(folder + "/") and k.endswith("(random).yml")
    )


def test_sub_folders_each_get_folder_yml_with_a_script(disc, ren, launch):
    r = build(disc, ren, launch, two_siblings(disc))
    assert "scripts" not in r.files["catalog/folder.yml"]
    folder_a = r.files["catalog/a/folder.yml"]
    assert "type: before-request" in folder_a and "scripts:" in folder_a
    code = code_of(folder_a)
    assert 'const CODES = ["CODE-A"];' in code and "CODE-B" not in code
    assert "Edit these lists" in code
    assert 'bru.setVar("random_code", pick(CODES));' in code
    assert scalar(folder_a, "seq") == 1
    assert scalar(r.files["catalog/b/folder.yml"], "seq") == 2
    assert r.folder_scripts == {
        "catalog/a": "catalog/a/folder.yml",
        "catalog/b": "catalog/b/folder.yml",
    }


def test_random_request_in_a_folder_scope_has_no_script(disc, ren, launch):
    r = build(disc, ren, launch, two_siblings(disc))
    rand = random_file(r, "catalog/a")
    assert "runtime:" not in rand
    assert "{{random_code}}" in param_block(rand, "code")
    fixed = next(
        t for k, t in r.files.items() if k.startswith("catalog/a/") and "(fixed)" in k
    )
    assert "scripts" not in fixed and "CODE-A" in fixed


@needs_node
def test_folder_script_then_request_sends_the_value(disc, ren, launch, vals):
    r = build(disc, ren, launch, two_siblings(disc))
    folder_code = code_of(r.files["catalog/b/folder.yml"])
    run = run_pipeline([vals.HELPERS_SCRIPT, folder_code])[0]
    assert run["vars"]["random_code"] == "CODE-B"


@needs_node
def test_folder_script_never_touches_the_request(disc, ren, launch, vals):
    # a list body and a filter route keep req.setBody and req.setUrl in the request
    f = disc.FieldSpec("name", "str", True)
    model = disc.ModelSpec("B", [f], disc.Source("a.py", 1), is_list=True)
    listing = ep(
        disc,
        "POST",
        "/lists",
        params=[disc.Param("code", "query", "str", True)],
        body=model,
        tags=["lists"],
    )
    filt = [
        disc.Param("region", "query", "str", False),
        disc.Param("area_id", "query", "str", False),
    ]
    filtered = ep(disc, "GET", "/filtered", params=filt, tags=["filtered"])
    r = build(disc, ren, launch, [listing, filtered])
    for folder in ("lists", "filtered"):
        folder_code = code_of(r.files[f"{folder}/folder.yml"])
        request_code = code_of(random_file(r, folder))
        run = run_pipeline(
            [
                {"code": vals.HELPERS_SCRIPT},
                {"code": folder_code, "readonly": True},
                request_code,
            ],
            url="/filtered",
        )[0]
        if folder == "lists":
            assert isinstance(run["body"], list) and "random_code" in run["vars"]
        else:
            assert run["url"].startswith("/filtered?")


SET_URL = (
    'req.setUrl(req.getUrl() + "{joiner}" + bru.getVar("random_filter_name") '
    '+ "=" + bru.getVar("random_filter_value"));'
)


def filter_params(disc, required=True):
    params = [
        disc.Param("region", "query", "str", False),
        disc.Param("area_id", "query", "str", False),
    ]
    if required:
        params.insert(0, disc.Param("code", "query", "str", True))
    return params


def test_filter_mode_request(disc, ren, launch):
    r = build(disc, ren, launch, two_siblings(disc, params=filter_params(disc)))
    rand = random_file(r, "catalog/a")
    assert "disabled" not in param_block(rand, "code")
    for name in ("region", "area_id"):
        block = param_block(rand, name)
        assert "disabled: true" in block and "{{random_" + name + "}}" in block
    assert scalar(rand, "url") == "{{baseUrl}}/x/a?code={{random_code}}"
    code = code_of(rand)
    statements = [
        ln for ln in code.splitlines() if ln and not ln.startswith(("//", "{", "}"))
    ]
    assert statements == [SET_URL.format(joiner="&")]
    folder_code = code_of(r.files["catalog/a/folder.yml"])
    for needed in ("random_region", "random_area_id", "random_filter_name"):
        assert needed in folder_code
    assert "Timeline" in rand


@needs_node
def test_filter_joiner_follows_the_url(disc, ren, launch, vals):
    for required, url, joiner, pattern in (
        (True, "/x/a?code=CODE-A", "&", r"^/x/a\?code=CODE-A&(region|area_id)="),
        (False, "/x/a", "?", r"^/x/a\?(region|area_id)="),
    ):
        eps = two_siblings(disc, params=filter_params(disc, required))
        r = build(disc, ren, launch, eps)
        request_code = code_of(random_file(r, "catalog/a"))
        assert SET_URL.format(joiner=joiner) in request_code
        folder_code = code_of(r.files["catalog/a/folder.yml"])
        runs = run_pipeline(
            [vals.HELPERS_SCRIPT, folder_code, request_code], url=url, iterations=20
        )
        import re

        assert all(re.match(pattern, run["url"]) for run in runs)


def test_one_optional_param_is_not_filter_mode(disc, ren, launch):
    params = [
        disc.Param("code", "query", "str", True),
        disc.Param("region", "query", "str", False),
    ]
    r = build(disc, ren, launch, two_siblings(disc, params=params))
    rand = random_file(r, "catalog/a")
    assert "disabled" not in param_block(rand, "region")
    assert "region={{random_region}}" in scalar(rand, "url")
    assert not any("random_filter" in t for t in r.files.values())


def test_get_and_post_in_one_folder_keep_setup_in_the_request(disc, ren, launch):
    eps = [*two_siblings(disc), sibling(disc, "a", "CODE-A", method="POST")]
    r = build(disc, ren, launch, eps)
    assert "scripts" not in r.files["catalog/a/folder.yml"]
    assert "catalog/a" not in r.folder_scripts
    randoms = [
        t for k, t in r.files.items() if k.startswith("catalog/a/") and "(random)" in k
    ]
    assert len(randoms) == 2
    for text in randoms:
        code = code_of(text)
        assert 'const CODES = ["CODE-A"];' in code
        assert 'bru.setVar("random_code", pick(CODES));' in code


def test_flat_tag_with_several_routes_keeps_setup_in_the_request(disc, ren, launch):
    eps = [
        ep(
            disc,
            "GET",
            "/p",
            params=[disc.Param("code", "query", "str")],
            tags=["catalog"],
        ),
        ep(
            disc,
            "GET",
            "/q",
            params=[disc.Param("id", "query", "int")],
            tags=["catalog"],
        ),
    ]
    r = build(disc, ren, launch, eps)
    assert "scripts" not in r.files["catalog/folder.yml"]
    assert r.folder_scripts == {}
    for text in (t for k, t in r.files.items() if "(random)" in k):
        assert "globalThis.__lib" in code_of(text)


def test_single_route_tag_folder_gets_a_folder_script(disc, ren, launch):
    r = build(disc, ren, launch, [sibling(disc, "a", "CODE-A")])
    assert "pick(CODES)" in code_of(r.files["catalog/folder.yml"])
    assert "runtime:" not in random_file(r, "catalog")
    assert r.folder_scripts == {"catalog": "catalog/folder.yml"}


@needs_node
def test_existing_folder_yml_forces_the_request_to_be_self_contained(
    disc, ren, launch, idn, vals
):
    existing = idn.ExistingState({"catalog/a/folder.yml", "docs/index.md"}, {})
    r = build(disc, ren, launch, two_siblings(disc), existing=existing)
    assert r.folder_scripts == {"catalog/b": "catalog/b/folder.yml"}
    own = code_of(random_file(r, "catalog/a"))
    run = run_pipeline([vals.HELPERS_SCRIPT, own])[0]
    assert run["vars"]["random_code"] == "CODE-A"


def test_old_collection_output_is_unchanged(disc, ren, launch):
    r = build(disc, ren, launch, two_siblings(disc), central_helpers=False)
    assert not any(k.startswith("catalog/a/") for k in r.files)
    assert "scripts" not in r.files["catalog/folder.yml"]
    code = code_of(random_file(r, "catalog"))
    assert "const rnd" in code and "globalThis" not in code
    assert "Edit these lists" not in code and "CODE-A" not in code
    assert r.folder_scripts == {}


def test_report_asks_the_user_to_edit_the_lists(disc, ren, launch):
    r = build(disc, ren, launch, two_siblings(disc))
    lines = r.report_lines()
    assert any(
        "catalog/a/folder.yml" in ln and ln.startswith("fill in:") for ln in lines
    )


def test_request_docs_mention_the_folder_script_and_filters(disc, ren, launch):
    r = build(disc, ren, launch, two_siblings(disc, params=filter_params(disc)))
    rand = random_file(r, "catalog/a")
    assert "catalog/a/folder.yml" in rand
    assert "disabled in the Params tab" in rand and "Timeline" in rand
    plain = build(disc, ren, launch, two_siblings(disc))
    assert "Timeline" not in random_file(plain, "catalog/a")


def test_docs_do_not_name_a_folder_script_that_was_not_written(disc, ren, launch):
    r = build(disc, ren, launch, [ep(disc, "GET", "/ping", tags=["health"])])
    assert "scripts" not in r.files["health/folder.yml"]
    assert "folder script" not in random_file(r, "health")
