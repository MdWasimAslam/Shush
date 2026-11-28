# Graph Report - Shush  (2026-11-28)

## Corpus Check
- 114 files · ~80,580 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: (none) 5, .jsonl 3, .css 2)

## Summary
- 1538 nodes · 3325 edges · 117 communities (60 shown, 57 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 245 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ece71a25`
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
- BSNet
- FRAM_RIR.py
- usef.py
- Toast
- test_livekit.py
- desktop_ui.py
- Stream
- core.py
- krisp_bench.py
- signal.py
- realtime.py
- VoxLockFilter
- argparse
- steps
- Shush
- BaseClass
- desktop.py
- select_norm
- json
- infer.py
- quantize.py
- mount
- 2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate)
- NoiseSuppressor
- test_pipecat.py
- ModernDropdown
- build_mix.py
- desktop_model.py
- cues.py
- bin/score.py
- Mixer
- extractor.py
- e2e_livekit.py
- livekit-plugins-voxlock
- ChoiceCard
- AmiInject
- utils/score.py
- Toast
- DatadirWriter
- DNSMOS_local
- 1. STRICT GRAPHIFY ENFORCEMENT — 100% GRAPH-FIRST (MANDATORY, NO EXCEPTIONS)
- test_flush.py
- AbsEnhLoss
- deep_update.py
- button
- core.py
- run_bot
- livekit_agent.py
- SoundScpReader
- argparse
- score_v2.py
- time
- MarginScheduler
- Karpathy Guidelines
- infer.py
- serve.py
- GlobalHotkey
- livekit_cpu.py
- read_2columns_text
- test_choice_bars_and_window_integration
- worker.js
- Chunk
- desktop_windows.py
- TABLE_ami.md
- THIRD-PARTY.md
- livekit-plugins-voxlock
- TABLE_krisp.md
- bin/train.py
- Recording
- ConditionalLayerNorm
- processor.py
- checkpoint.py
- ._process
- file_utils.py
- VoxLockFilter
- Waveform
- AmiReal
- export_onnx.py
- ArgumentParser
- StepBars

## God Nodes (most connected - your core abstractions)
1. `ShushWindow` - 98 edges
2. `ModernDropdown` - 35 edges
3. `SegmentedControl` - 27 edges
4. `va()` - 27 edges
5. `VoxLockFilter` - 24 edges
6. `train()` - 24 edges
7. `tokens()` - 20 edges
8. `VoxLock` - 17 edges
9. `Caller` - 17 edges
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

## Communities (117 total, 57 thin omitted)

### Community 0 - "ort-wasm-simd-threaded.mjs"
Cohesion: 0.07
Nodes (53): a(), aa(), ab(), bb(), cb(), db(), ea(), eb() (+45 more)

### Community 1 - "live_mic.py"
Cohesion: 0.13
Nodes (17): capture_audio(), callback(), compare_recording(), level_db(), list_devices(), LiveStatus, local_model_dir(), main() (+9 more)

### Community 2 - "ort.wasm.min.js"
Cohesion: 0.06
Nodes (17): convertHandlerReturnTypeToMapOfTensors(), data(), ensureValid(), fetchModelAndCopyToWasmMemory(), getData(), getParametersSize(), gpuBuffer(), loadModel() (+9 more)

### Community 3 - "spk_frontend.py"
Cohesion: 0.07
Nodes (9): CrossFuse, SpeakerFuseLayer, Fbank_kaldi, SpeakerEncoder, BaseSpeakerFeature, ContextFeature, ListenFeature, SpeakerEmbFeature (+1 more)

### Community 6 - "bsrnn.py"
Cohesion: 0.09
Nodes (8): TSE_BSRNN_SPK, deep_update(), iSTFT, STFT, BandSplit, BSRNN, SubbandNorm, SpeakerFrontend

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
Cohesion: 0.12
Nodes (11): LmdbData, add_noise(), add_noise_on_enroll(), add_reverb_on_enroll(), apply_cmvn(), _build_lookup_key(), _get_spk_resource(), sample_fixed_speaker_cue() (+3 more)

### Community 12 - "BSNet"
Cohesion: 0.18
Nodes (3): BSNet, BSRNN_Separator, ResRNN

### Community 13 - "FRAM_RIR.py"
Cohesion: 0.14
Nodes (13): calc_cos(), FRAM_RIR(), freq_invariant_decay_func(), freq_invariant_mic_decay_func(), freq_invariant_src_decay_func(), multi_channel_adhoc(), multi_channel_array(), multi_channel_mic_orientation() (+5 more)

### Community 14 - "usef.py"
Cohesion: 0.10
Nodes (6): get_layer(), UsefFeature, AllHeadPReLULayerNormalization4DCF, LayerNormalization4DCF, USEF_attentionblock, get_layer()

### Community 16 - "test_livekit.py"
Cohesion: 0.20
Nodes (11): below(), frames(), run(), snr(), test_matches_offline_once_isolating(), test_pre_connect_audio_passes_through(), test_real_time(), test_same_size_frames_and_the_input_before_the_lock() (+3 more)

### Community 17 - "desktop_ui.py"
Cohesion: 0.15
Nodes (8): app_icon(), build_stylesheet(), logo_pixmap(), render_svg(), svg_icon(), svg_pixmap(), tokens(), PowerButton

### Community 19 - "core.py"
Cohesion: 0.20
Nodes (6): 1. STRICT GRAPHIFY ENFORCEMENT — 100% GRAPH-FIRST (MANDATORY, NO EXCEPTIONS), fetch(), main(), download(), load_audio(), VoxLock

### Community 20 - "krisp_bench.py"
Cohesion: 0.15
Nodes (15): asr_run(), confident_seconds(), extract(), items(), load_cache(), loud_sample(), _norm_init(), _norm_one() (+7 more)

### Community 21 - "signal.py"
Cohesion: 0.18
Nodes (3): ConviSTFT, ConvSTFT, init_kernels()

### Community 23 - "realtime.py"
Cohesion: 0.09
Nodes (5): _register(), download_files(), Caller, _resamplers(), _stop_workers()

### Community 26 - "argparse"
Cohesion: 0.12
Nodes (10): channels(), fetch(), main(), turns(), words(), channels(), main(), word_times() (+2 more)

### Community 27 - "steps"
Cohesion: 0.11
Nodes (17): jobs, test, python, name, on, pull_request, push, branches (+9 more)

### Community 28 - "Shush"
Cohesion: 0.33
Nodes (5): Credits, License, Project installation (from source), Shush, What to use when

### Community 29 - "BaseClass"
Cohesion: 0.12
Nodes (3): BaseClass, ExponentialDecrease, TriAngular2

### Community 30 - "desktop.py"
Cohesion: 0.13
Nodes (6): application_data(), main(), apply_windows_titlebar(), load_app_font(), panel(), DesktopInstance

### Community 31 - "select_norm"
Cohesion: 0.15
Nodes (4): ChannelWiseLayerNorm, GlobalChannelLayerNorm, select_norm(), BandMasker

### Community 32 - "json"
Cohesion: 0.13
Nodes (11): frame_db(), main(), real_loss(), main(), save(), si_sdr_loss(), compute_fbank(), apply_cmvn() (+3 more)

### Community 33 - "infer.py"
Cohesion: 0.20
Nodes (10): extract_model_inputs(), infer(), build_collect_keys(), _pad_or_crop_to_len(), _to_tensor(), tse_collate_fn(), cal_SISNRi(), generate_enahnced_scp() (+2 more)

### Community 34 - "quantize.py"
Cohesion: 0.33
Nodes (3): fp16_weights(), gemm_to_matmul(), main()

### Community 35 - "mount"
Cohesion: 0.26
Nodes (16): asset(), mount(), addTalker(), bufferOf(), decode(), decode16k(), ensureWorker(), firstSpeech() (+8 more)

### Community 36 - "2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate)"
Cohesion: 0.17
Nodes (5): 2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate), AudioWorker, play_comparison(), play_tracks(), PlaybackCursor

### Community 37 - "NoiseSuppressor"
Cohesion: 0.29
Nodes (4): test_broadband_click_is_attenuated(), test_steady_noise_is_reduced_without_attenuating_foreground(), suppress_steady_noise(), NoiseSuppressor

### Community 38 - "test_pipecat.py"
Cohesion: 0.18
Nodes (3): main(), ReadyInputTransport, through_pipecat()

### Community 39 - "ModernDropdown"
Cohesion: 0.13
Nodes (4): test_modern_dropdown_keyboard_navigation(), test_modern_dropdown_selection_and_search(), is_virtual_cable(), ModernDropdown

### Community 40 - "build_mix.py"
Cohesion: 0.29
Nodes (6): active_rms(), load_rows(), main(), render(), telephone(), sample_mic_arch()

### Community 41 - "desktop_model.py"
Cohesion: 0.24
Nodes (9): test_repair_replaces_a_corrupt_file_of_the_expected_size(), test_retry_keeps_verified_files_and_reuses_complete_cache(), cache_path(), cached_model(), download_model(), has_size(), manifest(), matches() (+1 more)

### Community 42 - "cues.py"
Cohesion: 0.36
Nodes (5): apply_single_cue(), build_cue_layer(), build_speaker_cue(), register_cue(), load_yaml()

### Community 43 - "bin/score.py"
Cohesion: 0.19
Nodes (9): get_parser(), get_readers(), main(), read_audio(), scoring(), DNSMOS_web, cal_SISNR(), get_commandline_args() (+1 more)

### Community 45 - "extractor.py"
Cohesion: 0.13
Nodes (7): disable_pretrained(), Extractor, load_model(), load_model_local(), main(), Hub, get_args()

### Community 46 - "e2e_livekit.py"
Cohesion: 0.36
Nodes (7): agent_session(), agent_stream(), drain(), on_track(), main(), publish(), token()

### Community 47 - "livekit-plugins-voxlock"
Cohesion: 0.40
Nodes (4): Install, License, livekit-plugins-voxlock, Use

### Community 48 - "ChoiceCard"
Cohesion: 0.13
Nodes (3): ChoiceCard, ThemeCard, ToggleSwitch

### Community 51 - "utils/score.py"
Cohesion: 0.18
Nodes (5): batch_evaluation(), cal_PESQ(), cal_PESQi(), cal_STOI(), cal_STOIi()

### Community 53 - "Toast"
Cohesion: 0.18
Nodes (3): HelpItem, label(), Toast

### Community 56 - "1. STRICT GRAPHIFY ENFORCEMENT — 100% GRAPH-FIRST (MANDATORY, NO EXCEPTIONS)"
Cohesion: 0.33
Nodes (5): 0. GRAPHIFY IS INSTALLED — DO NOT REINSTALL, DO NOT REDISCOVER, 3. WORKING IN THIS REPO, 4. REPO HYGIENE, 5. KARPATHY GUIDELINES (MANDATORY), AGENTS.md — Shush / VoxLock Workspace Rules

### Community 57 - "test_flush.py"
Cohesion: 0.60
Nodes (4): noise(), run(), test_flush_twice_is_empty(), test_push_after_flush_starts_a_new_segment()

### Community 60 - "button"
Cohesion: 0.18
Nodes (3): _switch_row(), button(), icon_button()

### Community 63 - "core.py"
Cohesion: 0.18
Nodes (6): 1.0.0, noise(), test_fit_sample(), test_model_takes_any_long_sample(), test_short_call_comes_back_unchanged(), fit_sample()

### Community 67 - "argparse"
Cohesion: 0.11
Nodes (6): init(), main(), one(), run_one(), get_args(), main()

### Community 68 - "score_v2.py"
Cohesion: 0.31
Nodes (4): active(), bg_only_regions(), intervals(), intervals_frames()

### Community 69 - "time"
Cohesion: 0.30
Nodes (5): call_audio(), main(), measure(), main(), loud_sample()

### Community 71 - "Karpathy Guidelines"
Cohesion: 0.33
Nodes (5): 1. Think Before Coding, 2. Simplicity First, 3. Surgical Changes, 4. Goal-Driven Execution, Karpathy Guidelines

### Community 72 - "infer.py"
Cohesion: 0.13
Nodes (8): build_audio_base_layer(), build_mix_layer(), build_source_layer(), DataList, Dataset(), DistributedSampler, Processor, read_lists()

### Community 75 - "livekit_cpu.py"
Cohesion: 0.53
Nodes (3): call_audio(), main(), measure()

### Community 80 - "worker.js"
Cohesion: 0.60
Nodes (3): isolate(), loudSample(), reflectPad()

### Community 82 - "Chunk"
Cohesion: 0.09
Nodes (6): Chunk, ConvSTFT, dft_basis(), Enroll, FrameISTFT, KaldiFbank

### Community 83 - "desktop_windows.py"
Cohesion: 0.16
Nodes (7): test_windows_helpers(), auto_start_enabled(), install_vbcable(), parse_vbcable_zip_url(), _PROCESSENTRY32W, running_call_app(), set_auto_start()

### Community 95 - "bin/train.py"
Cohesion: 0.13
Nodes (7): train(), Executor, clip_gradients(), parse_loss(), parse_config_or_kwargs(), setup_logger(), validate_path()

### Community 101 - "processor.py"
Cohesion: 0.07
Nodes (14): add_reverb(), apply_timeline(), filter_len(), fix_chunk(), get_random_chunk(), parse_raw(), parse_raw_single_spk(), random_chunk() (+6 more)

### Community 102 - "checkpoint.py"
Cohesion: 0.28
Nodes (6): get_args(), main(), get_model(), load_checkpoint(), load_pretrained_model(), save_checkpoint()

### Community 105 - "file_utils.py"
Cohesion: 0.27
Nodes (4): load_speaker_embeddings(), norm_embeddings(), read_label_file(), read_vec_scp_file()

### Community 111 - "export_onnx.py"
Cohesion: 0.19
Nodes (6): hann_sq(), stream_reference(), isolate(), load(), loud_sample(), read16k()

## Knowledge Gaps
- **2 isolated node(s):** `livekit-plugins-voxlock`, `voxlock`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 556 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **57 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `n()` connect `ort-wasm-simd-threaded.mjs` to `ort.wasm.min.js`?**
  _High betweenness centrality (0.089) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `ShushWindow` (e.g. with `1. STRICT GRAPHIFY ENFORCEMENT — 100% GRAPH-FIRST (MANDATORY, NO EXCEPTIONS)` and `2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate)`) actually correct?**
  _`ShushWindow` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `livekit-plugins-voxlock`, `voxlock` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `ort-wasm-simd-threaded.mjs` be split into smaller, more focused modules?**
  _Cohesion score 0.07377049180327869 - nodes in this community are weakly interconnected._
- **Why does `load_pretrained_model()` connect `checkpoint.py` to `json`, `infer.py`, `extractor.py`, `bin/train.py`?**
  _High betweenness centrality (0.084) - this node is a cross-community bridge._
- **Should `live_mic.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1349206349206349 - nodes in this community are weakly interconnected._
- **Why does `ShushWindow` connect `ShushWindow` to `live_mic.py`, `2. REPO MAP — WHERE THINGS LIVE (graph-derived, keep it accurate)`, `ModernDropdown`, `GlobalHotkey`, `test_choice_bars_and_window_integration`, `desktop_ui.py`, `desktop_windows.py`, `core.py`, `.currentData`, `Toast`, `button`, `desktop.py`, `core.py`?**
  _High betweenness centrality (0.083) - this node is a cross-community bridge._