# AGENTS.md — Shush / VoxLock Workspace Rules

## 0. GRAPHIFY IS INSTALLED — DO NOT REINSTALL, DO NOT REDISCOVER

- `graphify` (v0.9.106, uv-tool package `graphifyy`) and `graphify-mcp` are on PATH. Verify with `graphify --version`.
- Project-scoped install, already done:
  - `.claude/skills/graphify/` — the Claude Code skill
  - `.claude/settings.json` — strict PreToolUse hooks + SessionStart hook
  - `graphify-out/` — the graph itself (`graph.json`, `GRAPH_REPORT.md`, `graph.html`)
- Repair a broken CLI with `uv tool install --reinstall graphifyy`. Remove everything with `graphify uninstall --purge`.
- Never rebuild the whole graph from scratch to "fix" a question. Query it first.

## 1. STRICT GRAPHIFY ENFORCEMENT — 100% GRAPH-FIRST (MANDATORY, NO EXCEPTIONS)

- **Graph**: `graphify-out/graph.json` — one graph for the whole repo, built from the repo root. God nodes are `ShushWindow`, `VoxLockFilter`, `VoxLock`, `Caller`, `LiveStream`, `run_live()`, `load_audio()`.
- **Before ANY code research** (any task touching behaviour, architecture, modules, data flow, audio routing, bugs, packaging, or tests):
  1. Run a graph query from the repo root **before** `read`, `grep`, `glob`, or any scan.
     ```bash
     graphify query "<3-6 domain terms>"       # locate: which files/nodes matter
     graphify explain "<symbol>"                # one symbol and its neighbours
     graphify path "<A>" "<B>"                  # how two things connect
     graphify affected "<X>"                    # what a change to X reaches
     graphify god-nodes --top 12                # architectural hubs
     ```
  2. Read ONLY the files and line ranges the graph returns (`loc=L66`). Use `graphify explain --all` when a node's 20 nearest neighbours are not enough.
  3. If the graph returns nothing useful, run one narrowed follow-up (`explain`, `god-nodes`, or synonym terms) before falling back to `glob`.
- **Hard prohibitions (any violation = failed task)**:
  - No `grep -r`, recursive tree scans, or multi-file "read everything" passes before a graph query.
  - No opening a source file before the graph has identified it as relevant.
  - `grep` is allowed only to confirm a literal inside a file the graph already located — never as first contact with the codebase.
  - No subagent may explore code unless its prompt repeats this graph-first instruction verbatim.
- **After ANY change**:
  - Run `graphify update .` from the repo root (AST-only, no API cost). A task is **NOT complete** until it finishes without errors.
- **Freshness**: dirty `graphify-out/` files are expected after hooks or incremental updates. Never revert, skip, or flag graph changes as churn. If the graph looks stale, rebuild it (`graphify update .`) — never skip the graph because it is dirty.
- **Token discipline**: `.graphifyrc` sets `query_budget=1500` and `query_depth=2`. Use `--budget 800` for symbol lookups and `--budget 3000` only for broad architecture questions. Prefer `query <terms>` over reading `GRAPH_REPORT.md`; read the report only for a full architecture review.
- **Enforcement is live**: the strict hooks in `.claude/settings.json` block the first raw `Read` and dedicated `Grep` of each session until the session has been oriented with `graphify query`. `Bash` and `Glob` stay advisory. Disable with `GRAPHIFY_HOOK_STRICT=0` if the block misbehaves.
- **`AGENTS.md` is the portable contract** (Codex, OpenCode, Cursor, and other AGENTS.md-aware tools read it). The root `CLAUDE.md` carries the same rule for Claude Code, but `CLAUDE.md` is listed in `.gitignore`, so it stays local and uncommitted.

## 2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate)

- `voxlock/` — the `pip install voxlock` package.
  - `core.py` — `VoxLock`, `Stream`, `LiveStream`, `isolate`/`stream`/`live`, ONNX session, STFT + overlap-add.
  - `realtime.py` — `Caller`: model on its own thread, delay line, resampling. Shared by the LiveKit and Pipecat filters.
  - `live_mic.py` — Windows live-mic path: `run_live`, `test_mic`, `record_reference`, `play_comparison`.
  - `desktop.py` / `desktop_ui.py` — the shüsh PySide6 window (`ShushWindow`, `AudioWorker`, `SegmentedControl`, `ModernDropdown`) and its theme/widgets.
  - `desktop_model.py` — pinned INT8 model cache with SHA-256 verification.
  - `noise.py` — `NoiseSuppressor`, optional steady-background attenuation.
  - `livekit.py` / `pipecat.py` — thin framework filters over `Caller`.
- `node/` — the Node.js port (`voxlock.js`, `live-mic.js`).
- `packaging/windows/` — PyInstaller spec, Inno Setup script, `build.ps1`.
- `tests/`, `bench/`, `train/`, `demo/`, `integrations/`, `examples/`.
- Entry points (`pyproject.toml`): `voxlock`, `voxlock-live-mic` (CLI), and `shush` (GUI script).

## 3. WORKING IN THIS REPO

- Use the project venv: `.venv/Scripts/python.exe` (Windows, bash shell). Install extras as needed, e.g. `.venv/Scripts/python.exe -m pip install -e '.[desktop]'`.
- Heavy ignored trees — `node_modules/`, `.venv/`, `build/`, `dist/`, `models/` — are excluded from the graph via `.gitignore`. Do not add them to the graph by passing `--no-gitignore`.
- `voxlock/models/` INT8 files and anything under `models/` are model weights; never commit or regenerate them casually.

## 4. REPO HYGIENE

- No temporary scripts, debug logs, or scratch runners (`scratch/`, `check_*.py`, `apply_*.js`) may be left in the repository. Delete ephemeral files before concluding the turn.
- Do not commit artifacts covered by `.gitignore` (`build/`, `dist/`, `*.egg-info/`, `models/`, `CLAUDE.md`).
- A task is incomplete until `git status` has been audited for stray untracked files.

## 5. KARPATHY GUIDELINES (MANDATORY)

- Skill installed at `.claude/skills/karpathy-guidelines/SKILL.md`.
- Always follow its 4 principles on every coding, review, and refactoring task:
  1. **Think Before Coding**: state assumptions explicitly, surface tradeoffs, ask if unclear.
  2. **Simplicity First**: minimum code that solves the problem; no unrequested features, abstractions, or speculative configurability.
  3. **Surgical Changes**: touch only what is required; clean up only orphans your own changes created; leave unrelated code/comments untouched.
  4. **Goal-Driven Execution**: define verifiable success criteria and loop until verified.
