# Antigravity / VS Code `pet` extension error

**On a WSL-remote Antigravity/VS Code session, a Python extension error
  mentioning `pet` (Python Environment Tools) — `spawn .../python-env-tools/
  bin/pet ENOENT` or "PET failed after 3 restart attempts" — means the
  installed `ms-python.python` build is missing its native locator binary,
  not a settings/PATH problem.** Check first: `find
  ~/.antigravity-ide-server/extensions/ms-python.python-*/python-env-tools`
  — if the whole `python-env-tools/` dir is absent, the extension resolved to
  the `universal` variant (no bundled native binaries) instead of a
  platform-specific one (compare against `extensions.json`'s
  `targetPlatform` field for that entry). Reinstalling or picking a different
  version via "Install Another Version" does **not** fix this — the gallery
  serves `universal` regardless of version. Fix: download the *exact
  installed version's* `linux-x64` VSIX directly from the Marketplace API
  (`https://marketplace.visualstudio.com/_apis/public/gallery/publishers/
  ms-python/vsextensions/python/<version>/vspackage?targetPlatform=linux-x64`),
  `gunzip` it (curl saves it gzip-encoded, not a raw zip), extract
  `extension/python-env-tools/bin/pet` from it with Python's `zipfile`
  (`unzip` may not be installed), copy it into the installed extension's own
  `python-env-tools/bin/pet`, and `chmod +x` it. This recurs on every
  extension auto-update, since the binary lives inside the versioned,
  auto-replaced extension folder — disable Auto Update for `ms-python.python`
  specifically (Extensions panel → `...` → Disable Auto Update) to stop the
  cycle, or expect to redo the fix after each update. A separate, unrelated
  PATH issue can co-occur on the same kind of session: the remote extension
  host process often does not inherit `~/.local/bin` (check via `tr '\0' '\n'
  < /proc/<server-pid>/environ | grep ^PATH=`), which breaks `uv`-dependent
  discovery (`python-envs.alwaysUseUv`) separately from the `pet` binary
  issue — diagnose and fix each independently, don't assume fixing one fixes
  the other. (Added 2026-09-10, lakehouse repo session: both issues stacked on
  the same Antigravity-IDE-over-WSL session; the PET fix required extracting
  a binary from the official Marketplace VSIX since the repo's own GitHub
  releases ship no binary assets at all.)

