# Graph Report - Shush  (2026-11-28)

## Corpus Check
- 114 files · ~81,373 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: (none) 5, .jsonl 3, .css 2)

## Summary
- 1543 nodes · 3328 edges · 111 communities (57 shown, 54 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 245 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `590e23a2`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- ort-wasm-simd-threaded.mjs
- live_mic.py
- ort.wasm.min.js
- spk_frontend.py
- SegmentedControl
- OnboardingHero
- bsrnn.py
- test_live.py
- fusion/speech.py
- timeline.py
- soundfile
- ShushWindow
- executor.py
- FRAM_RIR.py
- usef.py
- Toast
- test_livekit.py
- desktop_ui.py
- Stream
- core.py
- krisp_bench.py
- spk_frontend.py
- realtime.py
- VoxLockFilter
- argparse
- with
- Shush
- BaseClass
- desktop.py
- select_norm
- torch
- livekit_agent.py
- add_noise
- mount
- 2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate)
- BaseSpeakerFeature
- test_pipecat.py
- ModernDropdown
- build_mix.py
- GlobalHotkey
- bin/score.py
- Mixer
- Extractor
- e2e_livekit.py
- VoxLockFilter
- ChoiceCard
- AmiInject
- utils/score.py
- hub.py
- StepBars
- DatadirWriter
- DNSMOS_local
- test_flush.py
- AbsEnhLoss
- tse_bsrnn_spk.py
- HeroBars
- core.py
- run_bot
- collate.py
- SoundScpReader
- get_random_chunk
- score_v2.py
- argparse
- MarginScheduler
- Karpathy Guidelines
- infer.py
- VoiceActivityDetection
- time
- read_2columns_text
- worker.js
- Chunk
- desktop_windows.py
- TABLE_ami.md
- THIRD-PARTY.md
- livekit-plugins-voxlock
- TABLE_krisp.md
- bin/train.py
- serve.py
- init_kernels
- processor.py
- infer.py
- ArgumentParser
- file_utils.py
- AmiReal
- soundfile

## God Nodes (most connected - your core abstractions)
1. `ShushWindow` - 97 edges
2. `ModernDropdown` - 35 edges
3. `SegmentedControl` - 27 edges
4. `va()` - 27 edges
5. `VoxLockFilter` - 24 edges
6. `train()` - 24 edges
7. `tokens()` - 20 edges
8. `Caller` - 17 edges
9. `VoxLock` - 17 edges
10. `test_choice_bars_and_window_integration()` - 17 edges

## Surprising Connections (you probably didn't know these)
- `1.3.0` --references--> `VoxLockFilter`  [INFERRED]
  research/CHANGELOG.md → voxlock/livekit.py
- `2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate)` --references--> `NoiseSuppressor`  [INFERRED]
  AGENTS.md → voxlock/noise.py
- `2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate)` --references--> `Caller`  [INFERRED]
  AGENTS.md → voxlock/realtime.py
- `1. STRICT GRAPHIFY ENFORCEMENT — 100% GRAPH-FIRST (MANDATORY, NO EXCEPTIONS)` --references--> `ShushWindow`  [INFERRED]
  AGENTS.md → voxlock/desktop.py
- `2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate)` --references--> `ShushWindow`  [INFERRED]
  AGENTS.md → voxlock/desktop.py

## Import Cycles
- None detected.

## Communities (111 total, 54 thin omitted)

### Community 0 - "ort-wasm-simd-threaded.mjs"
Cohesion: 0.07
Nodes (55): logLevel(), a(), aa(), ab(), bb(), cb(), db(), ea() (+47 more)

### Community 1 - "live_mic.py"
Cohesion: 0.07
Nodes (29): test_repair_replaces_a_corrupt_file_of_the_expected_size(), test_retry_keeps_verified_files_and_reuses_complete_cache(), test_broadband_click_is_attenuated(), test_steady_noise_is_reduced_without_attenuating_foreground(), cache_path(), cached_model(), download_model(), has_size() (+21 more)

### Community 2 - "ort.wasm.min.js"
Cohesion: 0.06
Nodes (15): convertHandlerReturnTypeToMapOfTensors(), data(), ensureValid(), fetchModelAndCopyToWasmMemory(), getData(), getParametersSize(), gpuBuffer(), loadModel() (+7 more)

### Community 3 - "spk_frontend.py"
Cohesion: 0.09
Nodes (6): CrossFuse, SpeakerFuseLayer, Fbank_kaldi, SpeakerEncoder, ContextFeature, SpeakerEmbFeature

### Community 6 - "bsrnn.py"
Cohesion: 0.07
Nodes (8): iSTFT, STFT, BandMasker, BandSplit, BSNet, BSRNN_Separator, ResRNN, SubbandNorm

### Community 7 - "test_live.py"
Cohesion: 0.08
Nodes (21): 1.1.0, 1.1.1, 1.1.2, 1.2.0, 1.2.1, 1.3.0, 1.3.1, Changelog (+13 more)

### Community 8 - "fusion/speech.py"
Cohesion: 0.12
Nodes (4): ConditionalLayerNorm, FiLM, LinearLayer, PreEmphasis

### Community 9 - "timeline.py"
Cohesion: 0.20
Nodes (14): sample_speaker_group(), apply_head_tail_silence(), generate_multi_speaker(), generate_single_speaker(), generate_two_speaker(), parse_overlap_ratio(), parse_timeline(), sample_num_speakers() (+6 more)

### Community 10 - "soundfile"
Cohesion: 0.16
Nodes (9): shuffle(), add_noise_on_enroll(), apply_cmvn(), _build_lookup_key(), _get_spk_resource(), sample_fixed_speaker_cue(), sample_random_speaker_cue(), spec_aug() (+1 more)

### Community 13 - "FRAM_RIR.py"
Cohesion: 0.13
Nodes (15): calc_cos(), FRAM_RIR(), freq_invariant_decay_func(), freq_invariant_mic_decay_func(), freq_invariant_src_decay_func(), multi_channel_adhoc(), multi_channel_array(), multi_channel_mic_orientation() (+7 more)

### Community 14 - "usef.py"
Cohesion: 0.10
Nodes (6): get_layer(), UsefFeature, AllHeadPReLULayerNormalization4DCF, LayerNormalization4DCF, USEF_attentionblock, get_layer()

### Community 15 - "Toast"
Cohesion: 0.12
Nodes (3): _DropdownDelegate, _DropdownPopup, HelpItem

### Community 16 - "test_livekit.py"
Cohesion: 0.20
Nodes (11): below(), frames(), run(), snr(), test_matches_offline_once_isolating(), test_pre_connect_audio_passes_through(), test_real_time(), test_same_size_frames_and_the_input_before_the_lock() (+3 more)

### Community 17 - "desktop_ui.py"
Cohesion: 0.17
Nodes (8): app_icon(), apply_windows_titlebar(), build_stylesheet(), logo_pixmap(), render_svg(), svg_icon(), svg_pixmap(), tokens()

### Community 19 - "core.py"
Cohesion: 0.18
Nodes (6): fetch(), main(), download(), _pre_connect(), _register(), download_files()

### Community 20 - "krisp_bench.py"
Cohesion: 0.15
Nodes (15): asr_run(), confident_seconds(), extract(), items(), load_cache(), loud_sample(), _norm_init(), _norm_one() (+7 more)

### Community 21 - "spk_frontend.py"
Cohesion: 0.16
Nodes (3): SpeakerTransform, test_speaker_fuse(), ConviSTFT

### Community 23 - "realtime.py"
Cohesion: 0.08
Nodes (9): 0. GRAPHIFY IS INSTALLED — DO NOT REINSTALL, DO NOT REDISCOVER, 1. STRICT GRAPHIFY ENFORCEMENT — 100% GRAPH-FIRST (MANDATORY, NO EXCEPTIONS), 3. WORKING IN THIS REPO, 4. REPO HYGIENE, 5. KARPATHY GUIDELINES (MANDATORY), AGENTS.md — Shush / VoxLock Workspace Rules, Caller, _resamplers() (+1 more)

### Community 26 - "argparse"
Cohesion: 0.17
Nodes (8): channels(), fetch(), main(), turns(), words(), channels(), main(), word_times()

### Community 27 - "with"
Cohesion: 0.08
Nodes (23): jobs, release, name, on, push, workflow_dispatch, permissions, contents (+15 more)

### Community 28 - "Shush"
Cohesion: 0.33
Nodes (5): Credits, License, Project installation (from source), Shush, What to use when

### Community 29 - "BaseClass"
Cohesion: 0.10
Nodes (5): load_checkpoint(), save_checkpoint(), BaseClass, ExponentialDecrease, TriAngular2

### Community 30 - "desktop.py"
Cohesion: 0.16
Nodes (5): application_data(), main(), load_app_font(), panel(), DesktopInstance

### Community 31 - "select_norm"
Cohesion: 0.22
Nodes (3): ChannelWiseLayerNorm, GlobalChannelLayerNorm, select_norm()

### Community 32 - "torch"
Cohesion: 0.10
Nodes (13): frame_db(), main(), real_loss(), main(), save(), si_sdr_loss(), add_reverb(), compute_fbank() (+5 more)

### Community 33 - "livekit_agent.py"
Cohesion: 0.14
Nodes (3): entrypoint(), prewarm(), preload()

### Community 35 - "mount"
Cohesion: 0.26
Nodes (16): asset(), mount(), addTalker(), bufferOf(), decode(), decode16k(), ensureWorker(), firstSpeech() (+8 more)

### Community 36 - "2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate)"
Cohesion: 0.22
Nodes (5): 2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate), AudioWorker, play_comparison(), play_tracks(), PlaybackCursor

### Community 37 - "BaseSpeakerFeature"
Cohesion: 0.13
Nodes (3): BaseSpeakerFeature, ListenFeature, TFMapFeature

### Community 38 - "test_pipecat.py"
Cohesion: 0.18
Nodes (3): main(), ReadyInputTransport, through_pipecat()

### Community 39 - "ModernDropdown"
Cohesion: 0.15
Nodes (4): test_modern_dropdown_keyboard_navigation(), test_modern_dropdown_selection_and_search(), is_virtual_cable(), ModernDropdown

### Community 40 - "build_mix.py"
Cohesion: 0.31
Nodes (5): active_rms(), load_rows(), main(), render(), telephone()

### Community 43 - "bin/score.py"
Cohesion: 0.19
Nodes (9): get_parser(), get_readers(), main(), read_audio(), scoring(), DNSMOS_web, cal_SISNR(), get_commandline_args() (+1 more)

### Community 46 - "e2e_livekit.py"
Cohesion: 0.18
Nodes (9): agent_session(), agent_stream(), drain(), on_track(), main(), publish(), Recording, token() (+1 more)

### Community 47 - "VoxLockFilter"
Cohesion: 0.11
Nodes (5): Install, License, livekit-plugins-voxlock, Use, VoxLockFilter

### Community 48 - "ChoiceCard"
Cohesion: 0.13
Nodes (3): ChoiceCard, ThemeCard, ToggleSwitch

### Community 51 - "utils/score.py"
Cohesion: 0.18
Nodes (5): batch_evaluation(), cal_PESQ(), cal_PESQi(), cal_STOI(), cal_STOIi()

### Community 52 - "hub.py"
Cohesion: 0.23
Nodes (4): load_model(), download(), progress_hook(), Hub

### Community 53 - "StepBars"
Cohesion: 0.12
Nodes (3): StepBars, Toast, Waveform

### Community 57 - "test_flush.py"
Cohesion: 0.60
Nodes (4): noise(), run(), test_flush_twice_is_empty(), test_push_after_flush_starts_a_new_segment()

### Community 59 - "tse_bsrnn_spk.py"
Cohesion: 0.12
Nodes (5): TSE_BSRNN_SPK, deep_update(), DeepDictUpdater, BSRNN, SpeakerFrontend

### Community 60 - "HeroBars"
Cohesion: 0.13
Nodes (6): _switch_row(), button(), HeroBars, icon_button(), label(), PowerButton

### Community 63 - "core.py"
Cohesion: 0.18
Nodes (9): main(), 1.0.0, noise(), test_fit_sample(), test_model_takes_any_long_sample(), test_short_call_comes_back_unchanged(), fit_sample(), loud_sample() (+1 more)

### Community 65 - "collate.py"
Cohesion: 0.38
Nodes (4): build_collect_keys(), _pad_or_crop_to_len(), _to_tensor(), tse_collate_fn()

### Community 67 - "get_random_chunk"
Cohesion: 0.33
Nodes (3): filter_len(), get_random_chunk(), random_chunk()

### Community 68 - "score_v2.py"
Cohesion: 0.31
Nodes (4): active(), bg_only_regions(), intervals(), intervals_frames()

### Community 71 - "Karpathy Guidelines"
Cohesion: 0.33
Nodes (5): 1. Think Before Coding, 2. Simplicity First, 3. Surgical Changes, 4. Goal-Driven Execution, Karpathy Guidelines

### Community 72 - "infer.py"
Cohesion: 0.13
Nodes (8): build_audio_base_layer(), build_mix_layer(), build_source_layer(), DataList, Dataset(), DistributedSampler, Processor, read_lists()

### Community 75 - "time"
Cohesion: 0.19
Nodes (7): call_audio(), main(), measure(), call_audio(), main(), measure(), load_audio()

### Community 80 - "worker.js"
Cohesion: 0.60
Nodes (3): isolate(), loudSample(), reflectPad()

### Community 82 - "Chunk"
Cohesion: 0.06
Nodes (12): Chunk, ConvSTFT, dft_basis(), Enroll, FrameISTFT, hann_sq(), KaldiFbank, stream_reference() (+4 more)

### Community 83 - "desktop_windows.py"
Cohesion: 0.15
Nodes (7): test_windows_helpers(), auto_start_enabled(), install_vbcable(), parse_vbcable_zip_url(), _PROCESSENTRY32W, running_call_app(), set_auto_start()

### Community 95 - "bin/train.py"
Cohesion: 0.16
Nodes (6): train(), parse_loss(), get_logger(), parse_config_or_kwargs(), setup_logger(), validate_path()

### Community 101 - "processor.py"
Cohesion: 0.13
Nodes (9): apply_timeline(), fix_chunk(), parse_raw(), parse_raw_single_spk(), resample(), snr_mixer(), tar_file_and_group(), tar_file_and_group_single_spk() (+1 more)

### Community 102 - "infer.py"
Cohesion: 0.17
Nodes (13): get_args(), main(), extract_model_inputs(), infer(), disable_pretrained(), load_model_local(), main(), get_args() (+5 more)

### Community 105 - "file_utils.py"
Cohesion: 0.18
Nodes (8): apply_single_cue(), build_cue_layer(), build_speaker_cue(), register_cue(), load_speaker_embeddings(), load_yaml(), read_label_file(), read_vec_scp_file()

### Community 112 - "soundfile"
Cohesion: 0.16
Nodes (8): init(), main(), one(), run_one(), isolate(), loud_sample(), read16k(), soundfile_read()

## Knowledge Gaps
- **2 isolated node(s):** `livekit-plugins-voxlock`, `voxlock`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 563 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **54 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `load_pretrained_model()` connect `infer.py` to `torch`, `BaseClass`, `bin/train.py`?**
  _High betweenness centrality (0.092) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `ShushWindow` (e.g. with `1. STRICT GRAPHIFY ENFORCEMENT — 100% GRAPH-FIRST (MANDATORY, NO EXCEPTIONS)` and `2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate)`) actually correct?**
  _`ShushWindow` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `livekit-plugins-voxlock`, `voxlock` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `ort-wasm-simd-threaded.mjs` be split into smaller, more focused modules?**
  _Cohesion score 0.0701484895033282 - nodes in this community are weakly interconnected._
- **Why does `n()` connect `ort-wasm-simd-threaded.mjs` to `ort.wasm.min.js`?**
  _High betweenness centrality (0.061) - this node is a cross-community bridge._
- **Should `live_mic.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07197763801537387 - nodes in this community are weakly interconnected._
- **Why does `ShushWindow` connect `ShushWindow` to `live_mic.py`, `2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate)`, `ModernDropdown`, `.currentData`, `.show_toast`, `GlobalHotkey`, `time`, `Toast`, `ChoiceCard`, `desktop_ui.py`, `.session_finished`, `desktop_windows.py`, `StepBars`, `realtime.py`, `.__init__`, `HeroBars`, `desktop.py`?**
  _High betweenness centrality (0.058) - this node is a cross-community bridge._