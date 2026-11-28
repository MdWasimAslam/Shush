# Graph Report - Shush  (2026-11-28)

## Corpus Check
- 114 files · ~83,506 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: (none) 5, .jsonl 3, .css 2)

## Summary
- 1544 nodes · 3330 edges · 104 communities (51 shown, 53 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 245 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0d095e01`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- ort-wasm-simd-threaded.mjs
- desktop_model.py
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
- numpy
- desktop_ui.py
- Stream
- torch
- krisp_bench.py
- signal.py
- core.py
- VoxLockFilter
- argparse
- with
- live_mic.py
- BaseClass
- desktop.py
- select_norm
- train3.py
- livekit_agent.py
- add_noise
- mount
- 2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate)
- BaseSpeakerFeature
- ModernDropdown
- Caller
- DataList
- Toast
- bin/score.py
- NoiseSuppressor
- Extractor
- e2e_livekit.py
- ._process
- ChoiceCard
- compare_recording
- utils/score.py
- ConditionalLayerNorm
- StepBars
- DatadirWriter
- DNSMOS_local
- livekit-plugins-voxlock
- test_flush.py
- AbsEnhLoss
- tse_bsrnn_spk.py
- ToggleSwitch
- HeroBars
- fit_sample
- run_bot
- SoundScpReader
- ReadyInputTransport
- score_v2.py
- argparse
- MarginScheduler
- Karpathy Guidelines
- infer.py
- VoiceActivityDetection
- argparse
- read_2columns_text
- worker.js
- Chunk
- desktop_windows.py
- TABLE_ami.md
- THIRD-PARTY.md
- livekit-plugins-voxlock
- TABLE_krisp.md
- bin/train.py
- processor.py
- infer.py
- file_utils.py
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
- `Use` --references--> `VoxLockFilter`  [INFERRED]
  research/integrations/livekit-plugins-voxlock/README.md → voxlock/livekit.py
- `1. STRICT GRAPHIFY ENFORCEMENT — 100% GRAPH-FIRST (MANDATORY, NO EXCEPTIONS)` --references--> `ShushWindow`  [INFERRED]
  AGENTS.md → voxlock/desktop.py
- `2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate)` --references--> `ShushWindow`  [INFERRED]
  AGENTS.md → voxlock/desktop.py
- `2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate)` --references--> `Stream`  [INFERRED]
  AGENTS.md → voxlock/core.py

## Import Cycles
- None detected.

## Communities (104 total, 53 thin omitted)

### Community 0 - "ort-wasm-simd-threaded.mjs"
Cohesion: 0.07
Nodes (55): logLevel(), a(), aa(), ab(), bb(), cb(), db(), ea() (+47 more)

### Community 1 - "desktop_model.py"
Cohesion: 0.22
Nodes (9): test_repair_replaces_a_corrupt_file_of_the_expected_size(), test_retry_keeps_verified_files_and_reuses_complete_cache(), cache_path(), cached_model(), download_model(), has_size(), manifest(), matches() (+1 more)

### Community 2 - "ort.wasm.min.js"
Cohesion: 0.06
Nodes (15): convertHandlerReturnTypeToMapOfTensors(), data(), ensureValid(), fetchModelAndCopyToWasmMemory(), getData(), getParametersSize(), gpuBuffer(), loadModel() (+7 more)

### Community 3 - "spk_frontend.py"
Cohesion: 0.09
Nodes (7): CrossFuse, SpeakerFuseLayer, Fbank_kaldi, SpeakerEncoder, ContextFeature, SpeakerEmbFeature, SpeakerFrontend

### Community 6 - "bsrnn.py"
Cohesion: 0.08
Nodes (8): iSTFT, STFT, BandMasker, BandSplit, BSNet, BSRNN_Separator, ResRNN, SubbandNorm

### Community 7 - "test_live.py"
Cohesion: 0.08
Nodes (21): 1.1.0, 1.1.1, 1.1.2, 1.2.0, 1.2.1, 1.3.0, 1.3.1, Changelog (+13 more)

### Community 8 - "fusion/speech.py"
Cohesion: 0.12
Nodes (5): FiLM, LinearLayer, PreEmphasis, SpeakerTransform, test_speaker_fuse()

### Community 9 - "timeline.py"
Cohesion: 0.20
Nodes (14): sample_speaker_group(), apply_head_tail_silence(), generate_multi_speaker(), generate_single_speaker(), generate_two_speaker(), parse_overlap_ratio(), parse_timeline(), sample_num_speakers() (+6 more)

### Community 10 - "soundfile"
Cohesion: 0.19
Nodes (9): add_noise_on_enroll(), add_reverb_on_enroll(), _build_lookup_key(), _get_spk_resource(), sample_fixed_speaker_cue(), sample_random_speaker_cue(), spec_aug(), url_opener() (+1 more)

### Community 11 - "ShushWindow"
Cohesion: 0.06
Nodes (4): test_choice_bars_and_window_integration(), is_virtual_cable(), ShushWindow, GlobalHotkey

### Community 13 - "FRAM_RIR.py"
Cohesion: 0.13
Nodes (14): calc_cos(), FRAM_RIR(), freq_invariant_decay_func(), freq_invariant_mic_decay_func(), freq_invariant_src_decay_func(), multi_channel_adhoc(), multi_channel_array(), multi_channel_mic_orientation() (+6 more)

### Community 14 - "usef.py"
Cohesion: 0.10
Nodes (6): get_layer(), UsefFeature, AllHeadPReLULayerNormalization4DCF, LayerNormalization4DCF, USEF_attentionblock, get_layer()

### Community 16 - "numpy"
Cohesion: 0.11
Nodes (17): call_audio(), main(), measure(), below(), frames(), run(), snr(), test_matches_offline_once_isolating() (+9 more)

### Community 17 - "desktop_ui.py"
Cohesion: 0.17
Nodes (9): app_icon(), apply_windows_titlebar(), build_stylesheet(), logo_pixmap(), render_svg(), svg_icon(), svg_pixmap(), tokens() (+1 more)

### Community 19 - "torch"
Cohesion: 0.13
Nodes (9): add_reverb(), apply_timeline(), snr_mixer(), apply_cmvn(), compute_fbank(), apply_cmvn(), compute_fbank(), overlap_and_add() (+1 more)

### Community 20 - "krisp_bench.py"
Cohesion: 0.15
Nodes (15): asr_run(), confident_seconds(), extract(), items(), load_cache(), loud_sample(), _norm_init(), _norm_one() (+7 more)

### Community 21 - "signal.py"
Cohesion: 0.20
Nodes (3): ConviSTFT, ConvSTFT, init_kernels()

### Community 23 - "core.py"
Cohesion: 0.09
Nodes (9): noise(), test_fit_sample(), test_model_takes_any_long_sample(), test_short_call_comes_back_unchanged(), download(), _register(), download_files(), _resamplers() (+1 more)

### Community 26 - "argparse"
Cohesion: 0.10
Nodes (11): H, channels(), fetch(), main(), turns(), words(), channels(), main() (+3 more)

### Community 27 - "with"
Cohesion: 0.06
Nodes (29): jobs, release, name, on, push, workflow_dispatch, permissions, contents (+21 more)

### Community 28 - "live_mic.py"
Cohesion: 0.18
Nodes (12): callback(), level_db(), list_devices(), local_model_dir(), main(), open_stream(), play_tracks(), route() (+4 more)

### Community 29 - "BaseClass"
Cohesion: 0.10
Nodes (5): load_checkpoint(), save_checkpoint(), BaseClass, ExponentialDecrease, TriAngular2

### Community 30 - "desktop.py"
Cohesion: 0.17
Nodes (4): application_data(), main(), load_app_font(), DesktopInstance

### Community 31 - "select_norm"
Cohesion: 0.22
Nodes (3): ChannelWiseLayerNorm, GlobalChannelLayerNorm, select_norm()

### Community 32 - "train3.py"
Cohesion: 0.07
Nodes (10): AmiInject, AmiReal, frame_db(), main(), real_loss(), main(), Mixer, save() (+2 more)

### Community 35 - "mount"
Cohesion: 0.26
Nodes (16): asset(), mount(), addTalker(), bufferOf(), decode(), decode16k(), ensureWorker(), firstSpeech() (+8 more)

### Community 36 - "2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate)"
Cohesion: 0.15
Nodes (9): 0. GRAPHIFY IS INSTALLED — DO NOT REINSTALL, DO NOT REDISCOVER, 2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate), 3. WORKING IN THIS REPO, 4. REPO HYGIENE, 5. KARPATHY GUIDELINES (MANDATORY), AGENTS.md — Shush / VoxLock Workspace Rules, AudioWorker, play_comparison() (+1 more)

### Community 37 - "BaseSpeakerFeature"
Cohesion: 0.13
Nodes (3): BaseSpeakerFeature, ListenFeature, TFMapFeature

### Community 39 - "ModernDropdown"
Cohesion: 0.23
Nodes (3): test_modern_dropdown_keyboard_navigation(), test_modern_dropdown_selection_and_search(), ModernDropdown

### Community 43 - "bin/score.py"
Cohesion: 0.15
Nodes (10): get_parser(), get_readers(), main(), read_audio(), scoring(), DNSMOS_web, cal_SISNR(), ArgumentParser (+2 more)

### Community 44 - "NoiseSuppressor"
Cohesion: 0.29
Nodes (4): test_broadband_click_is_attenuated(), test_steady_noise_is_reduced_without_attenuating_foreground(), suppress_steady_noise(), NoiseSuppressor

### Community 46 - "e2e_livekit.py"
Cohesion: 0.18
Nodes (9): agent_session(), agent_stream(), drain(), on_track(), main(), publish(), Recording, token() (+1 more)

### Community 49 - "compare_recording"
Cohesion: 0.31
Nodes (5): capture_audio(), compare_recording(), LiveStatus, record_reference(), test_mic()

### Community 51 - "utils/score.py"
Cohesion: 0.18
Nodes (5): batch_evaluation(), cal_PESQ(), cal_PESQi(), cal_STOI(), cal_STOIi()

### Community 53 - "StepBars"
Cohesion: 0.14
Nodes (4): _switch_row(), label(), StepBars, Waveform

### Community 56 - "livekit-plugins-voxlock"
Cohesion: 0.40
Nodes (4): Install, License, livekit-plugins-voxlock, Use

### Community 57 - "test_flush.py"
Cohesion: 0.24
Nodes (4): noise(), run(), test_flush_twice_is_empty(), test_push_after_flush_starts_a_new_segment()

### Community 59 - "tse_bsrnn_spk.py"
Cohesion: 0.12
Nodes (4): TSE_BSRNN_SPK, deep_update(), DeepDictUpdater, BSRNN

### Community 60 - "ToggleSwitch"
Cohesion: 0.13
Nodes (5): button(), icon_button(), PowerButton, ToggleSwitch, auto_start_enabled()

### Community 68 - "score_v2.py"
Cohesion: 0.31
Nodes (4): active(), bg_only_regions(), intervals(), intervals_frames()

### Community 71 - "Karpathy Guidelines"
Cohesion: 0.33
Nodes (5): 1. Think Before Coding, 2. Simplicity First, 3. Surgical Changes, 4. Goal-Driven Execution, Karpathy Guidelines

### Community 72 - "infer.py"
Cohesion: 0.16
Nodes (10): apply_single_cue(), build_cue_layer(), build_speaker_cue(), register_cue(), build_audio_base_layer(), build_mix_layer(), build_source_layer(), Dataset() (+2 more)

### Community 75 - "argparse"
Cohesion: 0.14
Nodes (14): 1. STRICT GRAPHIFY ENFORCEMENT — 100% GRAPH-FIRST (MANDATORY, NO EXCEPTIONS), call_audio(), main(), measure(), main(), init(), main(), one() (+6 more)

### Community 80 - "worker.js"
Cohesion: 0.60
Nodes (3): isolate(), loudSample(), reflectPad()

### Community 82 - "Chunk"
Cohesion: 0.06
Nodes (11): Chunk, ConvSTFT, dft_basis(), Enroll, FrameISTFT, hann_sq(), KaldiFbank, stream_reference() (+3 more)

### Community 83 - "desktop_windows.py"
Cohesion: 0.15
Nodes (6): test_windows_helpers(), install_vbcable(), parse_vbcable_zip_url(), _PROCESSENTRY32W, running_call_app(), set_auto_start()

### Community 95 - "bin/train.py"
Cohesion: 0.13
Nodes (16): extract_model_inputs(), infer(), train(), build_collect_keys(), _pad_or_crop_to_len(), _to_tensor(), tse_collate_fn(), load_yaml() (+8 more)

### Community 101 - "processor.py"
Cohesion: 0.09
Nodes (10): filter_len(), fix_chunk(), get_random_chunk(), parse_raw(), parse_raw_single_spk(), random_chunk(), resample(), shuffle() (+2 more)

### Community 102 - "infer.py"
Cohesion: 0.16
Nodes (11): load(), get_args(), main(), disable_pretrained(), load_model(), load_model_local(), main(), Hub (+3 more)

### Community 105 - "file_utils.py"
Cohesion: 0.36
Nodes (3): load_speaker_embeddings(), read_label_file(), read_vec_scp_file()

### Community 112 - "soundfile"
Cohesion: 0.13
Nodes (10): run_one(), isolate(), loud_sample(), read16k(), active_rms(), load_rows(), main(), render() (+2 more)

## Knowledge Gaps
- **2 isolated node(s):** `livekit-plugins-voxlock`, `voxlock`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 563 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **53 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `load_pretrained_model()` connect `infer.py` to `torch`, `BaseClass`, `bin/train.py`?**
  _High betweenness centrality (0.090) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `ShushWindow` (e.g. with `1. STRICT GRAPHIFY ENFORCEMENT — 100% GRAPH-FIRST (MANDATORY, NO EXCEPTIONS)` and `2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate)`) actually correct?**
  _`ShushWindow` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `livekit-plugins-voxlock`, `voxlock` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `ort-wasm-simd-threaded.mjs` be split into smaller, more focused modules?**
  _Cohesion score 0.0701484895033282 - nodes in this community are weakly interconnected._
- **Why does `n()` connect `ort-wasm-simd-threaded.mjs` to `ort.wasm.min.js`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Should `ort.wasm.min.js` be split into smaller, more focused modules?**
  _Cohesion score 0.06155632984901278 - nodes in this community are weakly interconnected._
- **Why does `ShushWindow` connect `ShushWindow` to `desktop_model.py`, `2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate)`, `Toast`, `argparse`, `desktop_ui.py`, `compare_recording`, `desktop_windows.py`, `StepBars`, `ToggleSwitch`, `desktop.py`, `fit_sample`?**
  _High betweenness centrality (0.054) - this node is a cross-community bridge._