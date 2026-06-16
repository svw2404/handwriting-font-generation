# Pipeline Overview

## Summary

The real workflow is:

1. Build coverage lists from the original handwritten seed set and target character standards.
2. Fine-tune FontDiffuser on the personalized handwriting style.
3. Generate missing glyphs in stages: MOE, then Big5, then Noto.
4. Audit counts and failure cases, especially in the Noto stage.
5. Regenerate or replace blank / malformed glyphs.
6. Build cumulative raster packages.
7. Clean and deduplicate PNGs for vectorization.
8. Convert PNGs to SVG with Potrace.
9. Merge SVG glyphs into SVG font assets.

## Why the pipeline was staged

### Handwritten seed -> MOE

MOE is a smaller, more common character set. It is a sensible first expansion target because:

- it covers frequent characters
- it stays closer to the handwritten seed distribution
- it is easier to audit than a full long-tail font set

This is the stage where the project proves the personalized style can generalize at all.

### MOE -> Big5

Big5 extends coverage to a much broader traditional Chinese set. This is a harder generation stage, but still within the main script domain of the project.

Using Big5 after MOE makes sense because:

- the pipeline already has common characters covered
- the remaining characters are less frequent but still structurally related
- failure rates are higher than MOE but still manageable before the Noto long tail

### Big5 -> Noto

Noto is the hardest stage because it includes a broader and stranger long tail:

- rare ideographs
- phonetic symbols
- punctuation and layout symbols
- non-CJK codepoints and mixed-script edge cases
- blank or nearly invisible glyphs

This is where pure model quality stops being enough. The repo shows that practical engineering became necessary:

- count checks
- blank detection
- filename normalization
- regeneration lists
- fallback replacement
- manual spot fixes

## Real execution order

## 1. Seed glyph inventory

Main scripts:

- `03_character_lists/make_written_list_from_images.py`
- `01_original_input/README.md`

Purpose:

- scan the handwritten glyph folder
- infer characters from filenames such as `U+4E00.png`
- write the seed coverage list

Expected source:

- raw handwritten glyph crops in a local folder such as `...\\my_font`

## 2. Target list preparation

Main scripts:

- `03_character_lists/make_moe_from_ods.py`
- `03_character_lists/make_big5_from_txt.py`
- `03_character_lists/prepare_big5_missing_from_txt.py`
- `03_character_lists/prepare_noto_missing_from_txt.py`
- `03_character_lists/prepare_char_lists.py`

Purpose:

- extract MOE target characters from an ODS file
- extract official Big5 characters from `CP950.TXT`
- derive missing lists by subtracting already covered characters
- produce Noto long-tail targets from a full Noto list

Important note:

`prepare_char_lists.py` is a consolidated helper, but the repo also contains more direct single-purpose scripts that better match the final downstream filenames.

## 3. Fine-tune FontDiffuser

Main scripts:

- `02_fontdiffuser_model/train.py`
- `02_fontdiffuser_model/download_ckpt.py`
- `02_fontdiffuser_model/FontDiffuser_finetuning_local.py`
- `legacy_unused/colab_split_data.py`
- `notebooks/FontDiffuser_finetuning.ipynb`

Purpose:

- download the base pretrained checkpoints
- prepare FontDiffuser train-format data
- launch fine-tuning
- save the finetuned checkpoint set under `global_step_5000`

Important practical detail:

The training wrapper still assumes an external FontDiffuser working directory and external training assets. The notebook history shows this started as a Colab-style or local-hybrid workflow and was later adapted to Windows paths.

## 4. Generate missing MOE glyphs

Main script:

- `04_generation_scripts/generate_MOE_missing.py`

What it does:

- copies finetuned checkpoints into the FontDiffuser `ckpt/` folder
- copies a chosen style reference image
- batches the missing MOE list
- calls `sample.py`
- resizes generated PNGs
- builds the final MOE package by combining original handwritten glyphs with generated ones

Why this stage matters:

This is the first cumulative package, so it represents the earliest usable personalized font dataset.

## 5. Generate missing Big5 glyphs

Main script:

- `04_generation_scripts/generate_Big5_missing.py`

What it does:

- generates only the missing Big5 characters
- resizes outputs into a final Big5 package
- does not merge original handwriting here because cumulative packaging happens later

## 6. Generate missing Noto glyphs

Main script:

- `04_generation_scripts/generate_Noto_missing.py`

What it does:

- generates only the missing Noto characters
- preserves space-like glyph handling at the list-prep layer
- resizes outputs into the Noto final folder

Important caveat:

The repository contains evidence of a count mismatch in the Noto stage: some scripts expect `6595`, while the verified generation script documents `6594`. This is a real reproducibility wrinkle, not something to hide.

## 7. Quality control and repair

Main scripts:

- `05_quality_control_and_repair/check_noto_missing_outputs.py`
- `05_quality_control_and_repair/normalize_noto_filenames.py`
- `05_quality_control_and_repair/check_noto_normalized_blanks.py`
- `05_quality_control_and_repair/find_blank_noto_svgs.py`
- `05_quality_control_and_repair/regen_and_replace_noto_blanks.py`
- `05_quality_control_and_repair/replace_current_visible_blanks_with_noto_fallback.py`
- `05_quality_control_and_repair/replace_bad_noto_with_real_noto_font.py`

Supporting one-off repair scripts:

- `generate_Noto_last_modified_visible.py`
- `generate_Noto_visible_blank_44.py`
- `extract_noto_visible_blank_44.py`
- `find_last_modified_noto_49.py`
- `merge_noto_last_modified_regen.py`
- `darken_two_noto_symbols.py`
- `darken_remaining_noto_symbols.py`
- `inspect_two_noto_pngs.py`
- `add_blank_noto_spaces.py`

What this stage proves:

The project was not just "run inference and trust the outputs." It had to become a quality-controlled generation system.

Operational evaluation in this repo is mainly:

- coverage checks
- blank detection
- duplicate detection
- final count validation
- manual visual QA
- fallback replacement where generation was not reliable enough

## 8. Build cumulative raster packages

Main scripts:

- `06_packaging/build_full_cumulative_packages.py`
- `06_packaging/package_big5_from_raw.py`
- `06_packaging/final_count_check.py`
- `06_packaging/check_progress.py`
- `06_packaging/audit_random_font_samples.py`

What cumulative packaging means:

The project does not treat every generated glyph as equally authoritative.

Source precedence in `build_full_cumulative_packages.py` is:

1. original handwritten glyphs
2. MOE mixed package
3. Big5 generated package
4. Noto normalized package

This means the final full package keeps the most personal glyph available for each codepoint and only falls back to generated data when needed.

## 9. Clean PNGs for vectorization

Main scripts:

- `07_vectorization/cleaning.py`
- `07_vectorization/pickone.py`

Purpose:

- deduplicate codepoint filenames
- choose one PNG per codepoint
- stage final raster glyphs for tracing

## 10. Vectorize and merge font assets

Main scripts:

- `07_vectorization/potrace.py`
- `07_vectorization/merge_svgfont.py`

Purpose:

- trace each PNG to SVG with Potrace
- merge per-glyph SVG paths into a single SVG font
- preserve blank codepoints when required
- fall back from `pico/` to raw Potrace output if needed

Important missing step:

The repo references an external `run_pico.py` cleanup step, but that script is not present here. So the exact refinement from Potrace SVGs to cleaned `pico/` SVGs is not fully captured in this repository.

Another missing step:

`merge_svgfont.py` produces an SVG font, but this repo does not contain the final SVG-to-TTF/OTF conversion step. The existence of externally referenced `.ttf` files shows that binary font export happened outside the code preserved here.

## External dependencies the repo still assumes

- raw handwriting dataset folder
- `CP950.TXT`
- `MOE4808.ods`
- `NotoSansTC-ExtraLight.ttf`
- external FontDiffuser working directory
- finetuned checkpoints
- `Noto_Sans_TC_JPG` reference dataset for training prep
- `potrace.exe`
- `run_pico.py`
- final SVG-to-TTF packaging outside this repo

## Biggest pipeline truth

The real technical achievement here is not only "I fine-tuned a diffusion model."

It is:

- taking a generative model into a large-coverage font workflow
- designing staged coverage expansion
- detecting where the model breaks
- building repair and fallback machinery
- preserving usable outputs all the way to vector assets
