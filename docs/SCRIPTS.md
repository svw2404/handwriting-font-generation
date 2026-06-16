# Script Classification

This file classifies the repository scripts by how central they appear to the real workflow.

## Core

| Script or folder | Why it matters | Notes |
| --- | --- | --- |
| `02_fontdiffuser_model/train.py` | Fine-tunes FontDiffuser on the personalized style dataset. | Core training entry point. |
| `02_fontdiffuser_model/sample.py` | Generates glyphs from the finetuned model. | Core inference entry point. |
| `02_fontdiffuser_model/download_ckpt.py` | Downloads base pretrained checkpoints. | Needed before training/sampling. |
| `02_fontdiffuser_model/configs/fontdiffuser.py` | Central training and sampling argument definitions. | Shared config surface. |
| `02_fontdiffuser_model/dataset/*.py` | Builds the FontDiffuser training dataloader. | Core training plumbing. |
| `02_fontdiffuser_model/src/**/*.py` | Model, solver, and module internals. | Kept as core model code; mostly upstream-style internals. |
| `03_character_lists/make_written_list_from_images.py` | Derives the handwritten seed coverage list from filenames. | True starting point for the raster input route. |
| `03_character_lists/make_moe_from_ods.py` | Builds the MOE target list. | Core target-prep step. |
| `03_character_lists/make_big5_from_txt.py` | Builds the Big5 full target set from `CP950.TXT`. | Core target-prep step. |
| `03_character_lists/prepare_big5_missing_from_txt.py` | Computes the Big5 missing list used downstream. | Matches downstream filenames. |
| `03_character_lists/prepare_noto_missing_from_txt.py` | Computes the Noto missing list from text-based full lists. | Added as the corrected replacement for a mislabeled duplicate. |
| `04_generation_scripts/generate_MOE_missing.py` | Runs staged MOE generation and builds the MOE mixed package. | Core stage 1 generation. |
| `04_generation_scripts/generate_Big5_missing.py` | Runs staged Big5 generation. | Core stage 2 generation. |
| `04_generation_scripts/generate_Noto_missing.py` | Runs staged Noto generation. | Core stage 3 generation. |
| `05_quality_control_and_repair/check_noto_missing_outputs.py` | Verifies missing Noto outputs by codepoint. | Core QC check. |
| `05_quality_control_and_repair/normalize_noto_filenames.py` | Normalizes Noto filenames into a clean codepoint folder. | Important before vectorization. |
| `05_quality_control_and_repair/check_noto_normalized_blanks.py` | Detects unexpected blank outputs after normalization. | Core Noto QC step. |
| `05_quality_control_and_repair/find_blank_noto_svgs.py` | Finds visible blank SVGs after vectorization and builds a regeneration list. | Important repair trigger. |
| `05_quality_control_and_repair/regen_and_replace_noto_blanks.py` | Regenerates blank visible Noto glyphs and replaces them into the normalized dataset. | Strong evidence of real repair workflow. |
| `05_quality_control_and_repair/replace_current_visible_blanks_with_noto_fallback.py` | Replaces unrecoverable blank glyphs with Noto fallback renderings. | Core fallback mechanism. |
| `05_quality_control_and_repair/replace_bad_noto_with_real_noto_font.py` | Replaces a few especially bad symbol glyphs with deterministic fallback PNGs. | Core rare-case fallback. |
| `06_packaging/build_full_cumulative_packages.py` | Builds cumulative MOE / Big5 / Noto raster packages with source precedence. | Best packaging summary of the final pipeline. |
| `07_vectorization/cleaning.py` | Deduplicates and stages raster glyphs for vectorization. | Core vectorization prep. |
| `07_vectorization/potrace.py` | Converts PNG glyphs to SVG with Potrace. | Core vectorization step. |
| `07_vectorization/merge_svgfont.py` | Merges per-glyph SVGs into an SVG font, with fallback logic. | Core font-asset assembly step. |

## Helper

| Script | Why it is helper, not mainline | Notes |
| --- | --- | --- |
| `02_fontdiffuser_model/FontDiffuser_finetuning_local.py` | Convenience wrapper around data prep, dependency install, checkpoint setup, and training launch. | Useful, but still tied to the original local environment. |
| `03_character_lists/prepare_char_lists.py` | Consolidated list-prep helper covering several outputs at once. | Helpful overview script, but not the clearest source of truth before cleanup. |
| `03_character_lists/prepare_big5_missing.py` | Computes Big5 missing directly from `CP950.TXT`. | Similar role to the `_from_txt` variant; a slightly older path. |
| `06_packaging/package_big5_from_raw.py` | Packages a clean Big5-only raster folder from raw generation output. | Useful intermediate helper. |
| `06_packaging/check_progress.py` | High-level count/status helper. | Helpful for local tracking; includes stale assumptions. |
| `06_packaging/final_count_check.py` | Final consistency audit across lists, PNG packages, and SVG fonts. | Good audit helper; not a build step. |
| `06_packaging/audit_random_font_samples.py` | Generates visual audit sheets for random glyph samples. | Useful presentation and QA helper. |
| `07_vectorization/pickone.py` | Duplicate-check helper for vectorization staging. | Diagnostic, not a transform stage. |

## QA / Repair

| Script | Role in the repair workflow | Notes |
| --- | --- | --- |
| `05_quality_control_and_repair/add_blank_noto_spaces.py` | Creates blank PNGs for allowed space-like glyphs. | Practical workaround for invisible characters. |
| `05_quality_control_and_repair/find_last_modified_noto_49.py` | Uses file timestamps to identify the most recently changed Noto glyphs. | For late-stage triage. |
| `04_generation_scripts/generate_Noto_last_modified_visible.py` | Regenerates a timestamp-derived subset of visible bad glyphs. | Snapshot-specific repair helper. |
| `05_quality_control_and_repair/extract_noto_visible_blank_44.py` | Extracts a very specific current blank set from the Noto SVG output. | State-specific helper. |
| `05_quality_control_and_repair/generate_Noto_visible_blank_44.py` | Regenerates that exact 44-glyph blank subset. | Narrow repair script. |
| `05_quality_control_and_repair/merge_noto_last_modified_regen.py` | Merges selected regenerated glyphs back into the normalized Noto dataset. | Patch helper. |
| `05_quality_control_and_repair/inspect_two_noto_pngs.py` | Pixel-count inspection for two suspicious glyphs. | Diagnostic one-off. |
| `05_quality_control_and_repair/darken_two_noto_symbols.py` | Manually darkens two faint glyphs. | Very specific manual touch-up. |
| `05_quality_control_and_repair/darken_remaining_noto_symbols.py` | Manually darkens four additional faint glyphs. | Very specific manual touch-up. |
| `04_generation_scripts/generate_Noto_specific_bad_glyphs.py` | Regenerates a fixed set of known-bad Noto symbols. | Treated as repair because it targets exceptions, not the main batch. |

## Packaging

| Script | Role | Notes |
| --- | --- | --- |
| `06_packaging/build_full_cumulative_packages.py` | Main full-package builder. | Recommended packaging reference. |
| `06_packaging/package_big5_from_raw.py` | Packages a clean Big5-only raster folder from raw outputs. | Intermediate packaging helper. |
| `06_packaging/merge_moe_dataset.py` | Early MOE merge strategy that prefixes `hw_` and `gen_`. | Likely superseded by `generate_MOE_missing.py`. |

## Vectorization

| Script | Role | Notes |
| --- | --- | --- |
| `07_vectorization/cleaning.py` | Deduplicate and stage final PNGs. | Entry point before tracing. |
| `07_vectorization/pickone.py` | Duplicate check inside staged PNG folders. | Diagnostic helper. |
| `07_vectorization/potrace.py` | Raster-to-SVG conversion using `potrace.exe`. | Depends on external executable. |
| `07_vectorization/merge_svgfont.py` | Merge per-glyph SVGs into SVG font assets. | Falls back from `pico/` to raw Potrace output when needed. |

## Legacy / Experimental

| Script or folder | Why it is legacy / experimental | Notes |
| --- | --- | --- |
| `legacy_unused/colab_split_data.py` | Historical dataset-prep helper from the Colab/local hybrid workflow. | Still referenced by the training wrapper. |
| `legacy_unused/Copy_of_FontDiffuser_sample_local.py` | Older local sampling wrapper. | Superseded by staged generation scripts. |
| `legacy_unused/gradio_app.py` | Demo UI from the upstream FontDiffuser workflow. | Not part of the final batch pipeline. |
| `legacy_unused/prepare_noto_missing_generation_duplicate.py` | A misplaced duplicate of the Noto generation script that had been stored in `03_character_lists/`. | Archived during cleanup because it was misleading. |
| `legacy_unused/resize_300_oneoff.py` | One-off resize helper tied to an unrelated local path. | Not part of the final pipeline. |
| `notebooks/FontDiffuser_finetuning.ipynb` | Historical notebook version of the training workflow. | Useful provenance, but not the clean scripted path. |
| `notebooks/Copy_of_FontDiffuser_sample.ipynb` | Historical notebook version of the sampling workflow. | Useful provenance, but not the clean scripted path. |

## Suspicious or incomplete points

| Item | Why it is suspicious | Best interpretation |
| --- | --- | --- |
| `prepare_noto_missing_from_txt.py` before cleanup | It contained generation logic instead of character-list logic. | It was almost certainly a misfiled duplicate. |
| `sample.py` before cleanup | Character list loading used `.strip()`, which can drop space-like glyphs. | Likely contributed to Noto-stage missing/invisible edge cases. |
| `prepare_char_lists.py` before cleanup | Output filenames did not match several downstream scripts. | It was a useful consolidator, but not fully aligned with the later workflow. |
| `check_progress.py` and `final_count_check.py` | They contain count/path assumptions that do not fully agree with the later Noto scripts. | They are local audit helpers, not the canonical source of truth. |
| `merge_moe_dataset.py` | It prefixes filenames and ignores the later cumulative packaging strategy. | Likely an earlier packaging attempt. |
| `run_pico.py` | Referenced but missing from the repo. | External vector cleanup step not preserved here. |
| Final TTF/OTF export | Referenced indirectly by external `.ttf` usage, but no exporter is included here. | Final binary font packaging happened outside this repo. |
