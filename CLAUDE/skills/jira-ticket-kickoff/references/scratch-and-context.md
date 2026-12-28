# Scratch folder, local Jira folder and reference context (Steps 6a-i, 6a-ii, 6a-iii)

Loaded on demand by the `jira-ticket-kickoff` skill.

For temporary per-ticket files the user wants to hand over (e.g. the DDL of a source table, sample data, exported schemas), use `scratch/` at the repo root: `scratch/<category>/` holds the existing production state shared by all tickets, and `scratch/<TICKET-ID>/` holds this ticket's `CONTEXT.md`, samples and (later) its changes in dev form (see "Release and Scratch Folders" in the global `CLAUDE.md`). Make sure `scratch/` is in the repo's `.gitignore` (add it if missing, with a short comment) and verify with `git check-ignore -v scratch/<TICKET-ID>` before creating `scratch/<TICKET-ID>/`. Tell the user the path. Read from it on request; never commit or copy its contents into `release/` without asking, since anything worth shipping should be written as a proper file under `release/<TICKET-ID>/`. Step 6a-iii fills it with reference context.

### Step 6a-ii: Ensure the local Jira documents folder exists

The user keeps each ticket's SRF PDFs and other supporting files outside the repo, in `Documents/Work/{Domain}/Jira/{TICKET-ID} - {Jira Title}/`. Create it for a new ticket so there's a place to drop the files (also run this in Path B if it's missing):

- **Base path**: WSL/bash `/mnt/c/Users/<WINDOWS_USERNAME>/Documents/Work/`; native Windows `C:\Users\<WINDOWS_USERNAME>\Documents\Work\`.
- **`{Domain}`**: the existing folder under `Work/` that matches the repo's umbrella folder (e.g. a repo in the `billing` umbrella maps to a `Billing` domain folder). Look at what exists under `Work/` and match; if none clearly matches, ask rather than inventing a new domain folder.
- **`{Jira Title}`**: the ticket summary as it stands in PROJ (so it includes the `SRF - ` prefix for clones), with characters Windows forbids (`\ / : * ? " < > |`) replaced by a space or dropped, and repeated spaces collapsed. Example: `PROJ-1869 - SRF - Update customer onboarding flow`.
- Check whether a folder starting with `{TICKET-ID}` already exists under `{Domain}/Jira/` first; if so, use it and don't create a second one.
- Create the folder with a `docs` subfolder (`mkdir -p`). Tell the user its path and that this is where to drop the SRF PDFs.

When the user says PDFs have been added there, read them locally. The Read tool's PDF mode needs `pdftoppm`, which isn't installed here, so use `uv run --with pypdf python` with `pypdf.PdfReader(...).pages[i].extract_text()` and collapse whitespace with `re.sub(r'\s+', ' ', text)` (the raw text comes out one word per line). Record what the PDF says in `requirement.md` as an appended dated section. Table-layout PDFs may lose structure, so say so if a table looks garbled.

### Step 6a-iii: Gather reference context into `scratch/<TICKET-ID>/`

Before brainstorming, collect what already exists that relates to this change, so the design matches the repo's earlier work instead of starting from a blank page. The index goes into `scratch/<TICKET-ID>/CONTEXT.md` (gitignored, one folder per ticket), and the out-of-repo objects are looked up in, or requested into, `scratch/<category>/`. Run this in Path A, in Path B only if `scratch/<TICKET-ID>/CONTEXT.md` is missing, and in Path C keyed by the slug (`scratch/<slug>/`). Never in Path D.

**1. Classify the ask** from the ticket summary and description (the pasted text in Path C): **create/new** (new variable, table, field, pipeline, DAG, script) or **update/modify** (change, adjust, fix, extend, deprecate something that exists). Say which in one line. If it is genuinely mixed or unclear, ask.

**2. Search** with keywords taken from the ticket: variable, table, column and field names, pipeline or DAG names, the feature noun. Look in, in this order:

- `release/*/` of older tickets in this repo (`ddl/`, `docs/`, `config/`, `data/`, `CHANGELOG.md`), plus `git log --all --oneline -i --grep=<keyword>` to find the ticket that touched it
- `sql_scripts/` (`variables/`, `migrations/`, `database_setup/`) and the app code that the ticket touches
- `scratch/<category>/` (`ddl/`, `dataworks/`, `flink/`, ...), the shared existing production state, and other tickets' `scratch/<TICKET-ID>/` folders
- sibling repos under the same umbrella folder (e.g. `<repo>-consumer`): pipelines, DataWorks nodes, Airflow DAGs, DDL
- the local `Documents/Work/{Domain}/Jira/` folders of related older tickets (SRF PDFs, exports)

Prefer `Grep`/`Glob` and `git log` over reading whole directories. Report what you searched, even when nothing matched.

**3. Act on the class:**

- **Create/new**: show the closest similar items found (path, ticket, one line on why it's similar) and **ask** whether the user has a reference or similar work in mind, since they may know one the search can't see. If a reference exists (found or named), read it and note the conventions to match: naming, file layout, DDL style, variable SQL shape, `rule_type`/`return_type`, release-folder contents, DataWorks/DAG structure. If nothing is found and the user has none, say so plainly and continue; don't invent a reference.
- **Update/modify**: search for the existing artifact to be changed (the current variable row/SQL, DDL, pipeline node, DAG, script). If found, show it and confirm it is the right one. If **not found, ask the user** for it (path, paste, or a DataWorks/DB export) before designing anything. Never reconstruct the "current state" from guesswork.

**4. Check and save only what lives outside the repo**, following the "Release and Scratch Folders" layout in the global `CLAUDE.md`. Anything already in git (older `release/` files, `app/`, `sql_scripts/`, the sibling repos) is read from git and listed in `CONTEXT.md` under "Repo sources to read"; it is not copied. For every out-of-repo object the change touches (a table DDL, a DataWorks node, a Flink job), look in `scratch/<category>/` (`ddl/<engine>/`, `dataworks/<workspace>/`, `flink/`): if it is there, use it; if not, **ask the user to provide the existing production version** and create an empty `PROVIDE_<name>` placeholder in that category folder, listed under Gaps. Do not recreate it from git history or guesses. The ticket folder `scratch/<TICKET-ID>/<category>/` is for the changes only, written later in their dev form (see "Working order for a change" in the global `CLAUDE.md`); at kickoff it holds `CONTEXT.md` and any samples the user supplies (`docs/`). An item with no `scratch-changelog` comment is exactly as the user provided it; releases add that comment when they promote a change into the category folder. Check `scratch/` first and don't overwrite a file already there (see the global "check state before writing" rule). Skip secrets (`.env`, credentials, tokens, vault files), and say so if one would have been relevant.

Write `scratch/<TICKET-ID>/CONTEXT.md` as the index:

```markdown
# Context for <TICKET-ID>

**Mode:** create | update
**Searched:** <locations and keywords>

## Files

| File in scratch | Original location | Why it's relevant |
| --- | --- | --- |
| scratch/ddl/postgres/example.sql | live production database export | current table DDL to alter |
| scratch/<TICKET-ID>/ddl/postgres/001_alter_example.sql | written for this ticket | the dev form of the change |

## Repo sources to read (not copied)

<paths in git that matter, e.g. `release/PROJ-1234/ddl/`, `app/models/`>

## Conventions to match

<bullets, create mode only; "None found" if there is no reference>

## Dev assumptions

<what differs between production and dev in the change files; filled when the dev form is written>

## Gaps

<`PROVIDE_*` placeholders the user still needs to fill, one row each with what to put in it; "None" if complete>
```

Tell the user the folder path and list the gaps. Carry the findings, including the conventions and gaps, into the Step 7a/7c summary and the brainstorming seed. Anything that should ship is still written fresh under `release/<TICKET-ID>/`, not copied out of scratch without asking.
