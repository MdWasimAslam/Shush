# Graph Report - Shush  (2026-11-28)

## Corpus Check
- 32 files · ~35,821 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 4, .ico 1, .iss 1)

## Summary
- 636 nodes · 1415 edges · 66 communities (17 shown, 49 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 160 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `36548879`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- GlobalHotkey
- desktop_model.py
- PowerButton
- DesktopInstance
- SegmentedControl
- OnboardingHero
- test_live.py
- realtime.py
- ShushWindow
- Toast
- numpy
- desktop_ui.py
- core.py
- VoxLockFilter
- with
- live_mic.py
- desktop.py
- test_pipecat.py
- Caller
- Toast
- e2e_livekit.py
- VoxLockFilter
- ChoiceCard
- ToggleSwitch
- button
- HeroBars
- Karpathy Guidelines
- desktop_windows.py
- THIRD-PARTY.md
- voxlock

## God Nodes (most connected - your core abstractions)
1. `ShushWindow` - 97 edges
2. `ModernDropdown` - 35 edges
3. `SegmentedControl` - 27 edges
4. `tokens()` - 20 edges
5. `VoxLockFilter` - 17 edges
6. `Caller` - 17 edges
7. `test_choice_bars_and_window_integration()` - 17 edges
8. `LiveStream` - 16 edges
9. `run_live()` - 16 edges
10. `2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate)` - 15 edges

## Surprising Connections (you probably didn't know these)
- `1. STRICT GRAPHIFY ENFORCEMENT — 100% GRAPH-FIRST (MANDATORY, NO EXCEPTIONS)` --references--> `ShushWindow`  [INFERRED]
  AGENTS.md → voxlock/desktop.py
- `2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate)` --references--> `ShushWindow`  [INFERRED]
  AGENTS.md → voxlock/desktop.py
- `2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate)` --references--> `ModernDropdown`  [INFERRED]
  AGENTS.md → voxlock/desktop_ui.py
- `2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate)` --references--> `SegmentedControl`  [INFERRED]
  AGENTS.md → voxlock/desktop_ui.py
- `1. STRICT GRAPHIFY ENFORCEMENT — 100% GRAPH-FIRST (MANDATORY, NO EXCEPTIONS)` --references--> `Caller`  [INFERRED]
  AGENTS.md → voxlock/realtime.py

## Import Cycles
- None detected.

## Communities (66 total, 49 thin omitted)

### Community 1 - "desktop_model.py"
Cohesion: 0.22
Nodes (9): test_repair_replaces_a_corrupt_file_of_the_expected_size(), test_retry_keeps_verified_files_and_reuses_complete_cache(), cache_path(), cached_model(), download_model(), has_size(), manifest(), matches() (+1 more)

### Community 7 - "test_live.py"
Cohesion: 0.12
Nodes (12): lock(), noise(), Recorder, _Stream, talker(), test_chunk_size_does_not_matter(), test_digital_silence_then_line_noise_stays_out_of_the_sample(), test_locks_after_leading_silence() (+4 more)

### Community 11 - "ShushWindow"
Cohesion: 0.06
Nodes (6): test_choice_bars_and_window_integration(), test_modern_dropdown_keyboard_navigation(), test_modern_dropdown_selection_and_search(), is_virtual_cable(), ShushWindow, ModernDropdown

### Community 16 - "numpy"
Cohesion: 0.22
Nodes (11): below(), frames(), run(), snr(), test_matches_offline_once_isolating(), test_pre_connect_audio_passes_through(), test_real_time(), test_same_size_frames_and_the_input_before_the_lock() (+3 more)

### Community 17 - "desktop_ui.py"
Cohesion: 0.20
Nodes (7): app_icon(), build_stylesheet(), logo_pixmap(), render_svg(), svg_icon(), svg_pixmap(), tokens()

### Community 23 - "core.py"
Cohesion: 0.05
Nodes (27): 0. GRAPHIFY IS INSTALLED — DO NOT REINSTALL, DO NOT REDISCOVER, 1. STRICT GRAPHIFY ENFORCEMENT — 100% GRAPH-FIRST (MANDATORY, NO EXCEPTIONS), 2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate), 3. WORKING IN THIS REPO, 4. REPO HYGIENE, 5. KARPATHY GUIDELINES (MANDATORY), AGENTS.md — Shush / VoxLock Workspace Rules, noise() (+19 more)

### Community 27 - "with"
Cohesion: 0.06
Nodes (29): jobs, release, name, on, push, workflow_dispatch, permissions, contents (+21 more)

### Community 28 - "live_mic.py"
Cohesion: 0.08
Nodes (24): test_broadband_click_is_attenuated(), test_steady_noise_is_reduced_without_attenuating_foreground(), capture_audio(), callback(), compare_recording(), level_db(), list_devices(), LiveStatus (+16 more)

### Community 30 - "desktop.py"
Cohesion: 0.16
Nodes (4): application_data(), main(), apply_windows_titlebar(), load_app_font()

### Community 38 - "test_pipecat.py"
Cohesion: 0.18
Nodes (3): main(), ReadyInputTransport, through_pipecat()

### Community 46 - "e2e_livekit.py"
Cohesion: 0.33
Nodes (7): agent_session(), agent_stream(), drain(), on_track(), main(), publish(), token()

### Community 47 - "VoxLockFilter"
Cohesion: 0.11
Nodes (4): Recording, _pre_connect(), __init__(), VoxLockFilter

### Community 48 - "ChoiceCard"
Cohesion: 0.18
Nodes (3): ChoiceCard, panel(), ThemeCard

### Community 53 - "ToggleSwitch"
Cohesion: 0.11
Nodes (5): _switch_row(), icon_button(), label(), ToggleSwitch, Waveform

### Community 60 - "button"
Cohesion: 0.16
Nodes (3): button(), HelpItem, StepBars

### Community 71 - "Karpathy Guidelines"
Cohesion: 0.33
Nodes (5): 1. Think Before Coding, 2. Simplicity First, 3. Surgical Changes, 4. Goal-Driven Execution, Karpathy Guidelines

### Community 83 - "desktop_windows.py"
Cohesion: 0.14
Nodes (7): test_windows_helpers(), auto_start_enabled(), install_vbcable(), parse_vbcable_zip_url(), _PROCESSENTRY32W, running_call_app(), set_auto_start()

## Knowledge Gaps
- **1 isolated node(s):** `voxlock`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 243 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **49 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ShushWindow` connect `ShushWindow` to `GlobalHotkey`, `Toast`, `live_mic.py`, `desktop_ui.py`, `desktop_windows.py`, `ToggleSwitch`, `core.py`, `button`, `desktop.py`?**
  _High betweenness centrality (0.176) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `ShushWindow` (e.g. with `1. STRICT GRAPHIFY ENFORCEMENT — 100% GRAPH-FIRST (MANDATORY, NO EXCEPTIONS)` and `2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate)`) actually correct?**
  _`ShushWindow` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `voxlock` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_live.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12043010752688173 - nodes in this community are weakly interconnected._
- **Why does `2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate)` connect `core.py` to `SegmentedControl`, `test_live.py`, `Caller`, `ShushWindow`, `live_mic.py`?**
  _High betweenness centrality (0.072) - this node is a cross-community bridge._
- **Should `ShushWindow` be split into smaller, more focused modules?**
  _Cohesion score 0.06376237623762376 - nodes in this community are weakly interconnected._
- **Why does `Caller` connect `Caller` to `test_live.py`, `realtime.py`, `VoxLockFilter`, `core.py`, `VoxLockFilter`, `live_mic.py`?**
  _High betweenness centrality (0.065) - this node is a cross-community bridge._