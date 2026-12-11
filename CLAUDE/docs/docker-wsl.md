# Docker and Network Speed in WSL

Facts established 2026-10-02 (a negative-list repo session). Only the facts
marked "confirmed" were verified; the rest are hypotheses to test.

- **Docker in WSL is a native engine, not Docker Desktop.** Confirmed: Ubuntu
  24.04 with `systemd=true`, installed with `sudo apt-get install docker.io
  docker-buildx`. Before that, `docker` on the PATH was the Windows Docker
  Desktop CLI reached through interop, which fails in WSL with "could not be
  found in this WSL distro" when WSL integration is off.
- **Keep the engine off unless needed.** The user's choice, because the corporate
  security policy blocked pulling images with Docker Desktop on Windows, and
  Docker can hog resources and crash WSL. Intended pattern: the service is
  disabled at boot (`sudo systemctl disable docker.service docker.socket`), start
  it with `sudo systemctl start docker` only for build tests, and stop it
  afterwards with `sudo systemctl stop docker.service docker.socket`. If
  `systemctl is-active docker` already shows `active`, say so rather than
  assuming it is off.
- **Cap build memory:** `docker build --memory=6g --memory-swap=6g ...`.
  `.wslconfig` currently gives WSL 16 GB, 8 CPUs and 8 GB swap, i.e. the whole
  host, so an uncapped build can starve Windows.
- **Run builds in the background** (`run_in_background`) with output sent to a
  log file; a base-image pull plus `apt-get` plus ODBC install takes many
  minutes on this network.
- **`sudo` needs a password and cannot be entered from a Claude session.** Give
  the user the exact `! sudo ...` commands to run instead. After
  `usermod -aG docker`, a new login (or a restarted Claude session) is needed
  before the group applies.
- **Downloads in WSL were much slower than on Windows — fixed by `autoProxy=true`.**
  Confirmed (2026-10-02 session, same-day follow-up): a Docker base image pull
  from WSL ran at ~0.1 MB/s (40 MB in ~376s) with `autoProxy=false`, NAT
  networking, DNS tunneling (`nameserver 10.255.255.254`), MTU 1500, WSL
  2.5.10. After setting `autoProxy=true` in `.wslconfig` and a full `wsl
  --shutdown`, repeated same-file 25MB `curl` downloads from WSL reached
  0.5-1.3 MB/s — matching `curl.exe` run both natively in PowerShell and via
  WSL interop (same range, same run-to-run spread). `autoProxy=true` alone was
  the fix; `networkingMode=mirrored`/`dnsTunneling=true` were not needed.
  `autoProxy=true` does not surface as `http_proxy`/`https_proxy` env vars
  inside the WSL shell — don't use their absence as a signal that it isn't
  working. The remaining 0.5-1.3 MB/s run-to-run spread is the underlying
  connection itself, not a WSL-vs-Windows gap: this machine's actual uplink is
  a mobile/cellular broadband connection (~9.6 Mbps down / ~5.3 Mbps up per
  Ookla, i.e. ~1.2 MB/s down ceiling) with heavy bufferbloat under load
  (latency jumps from ~25ms idle to 200-260ms loaded under Ookla's
  multi-stream test) — normal for mobile broadband, and enough by itself to
  explain single-stream `curl` numbers varying 2-3x between runs regardless of
  which OS initiated the request. Before re-chasing a WSL-specific networking
  cause for a slow transfer on this machine, re-check an independent speed
  test (e.g. speedtest.net) at that time first.
- **`.wslconfig` changes only take effect after `wsl --shutdown`,** which kills
  every running WSL process, including a running Docker build and the Claude
  session. Never suggest it while a build is running. To compare speeds, download
  the same large file with `curl.exe` on Windows and `curl` in WSL.
- **Claude Code itself can fail with `ERR_PROXY_TUNNEL` after `autoProxy=true`.**
  An already-running/resumed session (`claude --continue`) hit "Couldn't
  connect through your proxy (ERR_PROXY_TUNNEL) — the proxy refused the
  tunnel: check its credentials and that it allows this host," while a
  freshly started `claude` process on the same machine — same corporate
  PAC-based proxy that `autoProxy=true` mirrors into WSL (exposed to WSL
  processes as `WSL_PAC_URL`) — reached `api.anthropic.com` instantly. So it
  wasn't the proxy blocking the host outright — it was a stale/
  already-negotiated tunnel in the older process (most likely from before a
  `wsl --shutdown`, or a proxy-auth session expiring underneath it). Diagnose
  by testing a *fresh* `claude` process plus a direct `curl` to the Claude
  Code hosts before concluding the proxy itself is broken; if a fresh process
  also fails, that's the real signal of a proxy/allowlist problem worth
  escalating. One-off fix: restart the stuck session. Durable fix, in
  `~/.claude/settings.json`:
  ```json
  "env": {
    "NO_PROXY": "api.anthropic.com,claude.ai,claude.com,platform.claude.com,.anthropic.com,.claude.ai,.claude.com"
  }
  ```
  Scoped to Claude Code's own `env` block only — doesn't touch the shell's
  `http_proxy`/`https_proxy`, so `apt`/`pip`/`git` still go through the
  corporate proxy as before. Verify all four hosts return a real HTTP status
  direct (no `000`) before adding it. `env` is read once at Claude Code
  startup, so every running session needs restarting after this change;
  confirm with `/status`'s Proxy row.
- **Atlassian MCP returning HTTP 503 / `upstream connect error ... Cannot
  assign requested address`:** check the endpoints with shell `curl` before
  retrying `/mcp` (an unauthenticated 401 from `mcp.atlassian.com` means the
  endpoint is reachable). If the shell checks succeed but `/mcp` reconnects
  keep failing, restart the Claude Code session. This is a recovery
  procedure, not proof of where the fault is. (2026-10-14, a whitelist ticket: two
  reconnects failed, a session restart restored the tools; the cause was not
  established.)
