# Personalized Chinese Handwriting Font Generation

This repository documents a personalized Chinese handwriting-style font generation pipeline built around a fine-tuned FontDiffuser model.

Starting from a relatively small handwritten glyph set, the project expands character coverage in stages:

`handwritten seed -> MOE -> Big5 -> Noto -> QA/repair -> packaging -> vectorization`

The interesting part is not only the diffusion model. A large part of the real work was operational:

- preparing character coverage lists
- batching large-scale glyph generation
- detecting missing and blank outputs
- regenerating failed glyphs
- replacing unrecoverable cases with fallbacks
- normalizing filenames and counts
- packaging cumulative datasets
- vectorizing cleaned glyph rasters into font assets

This is a generative systems project, not a classification project.

## What this repo contains

- FontDiffuser fine-tuning and sampling code
- character-list preparation scripts
- staged generation scripts for MOE, Big5, and Noto
- Noto-focused QA and repair utilities
- dataset packaging scripts
- raster cleanup, Potrace conversion, and SVG font merge scripts
- documentation explaining the real pipeline and its limits

## What this repo does not contain

Some critical assets were intentionally excluded because they are private, large, or tied to the original local environment:

- raw personal handwriting crops
- large generated glyph folders
- trained checkpoints
- external reference datasets used during training prep
- external vector cleanup utilities such as `run_pico.py`
- final binary font export steps outside SVG merge

Because of that, this repository is best understood as:

- a clean source-code and documentation release
- a strong engineering/portfolio artifact
- not a one-command fully reproducible release

## Repository layout

```text
01_original_input/                 Notes on the original glyph source
02_fontdiffuser_model/             Training, sampling, config, and model code
03_character_lists/                Character list preparation and missing-list scripts
04_generation_scripts/             Staged batch generation scripts
05_quality_control_and_repair/     Detection, regeneration, fallback, and cleanup scripts
06_packaging/                      Dataset merge, count-check, and package builders
07_vectorization/                  PNG dedupe, Potrace conversion, and SVG font merge
legacy_unused/                     Archived duplicates, demos, and one-off utilities
notebooks/                         Historical notebook workflow snapshots
docs/                              Pipeline, script map, and project explanation
```

## Recommended reading order

- [docs/PIPELINE.md](docs/PIPELINE.md)
- [docs/SCRIPTS.md](docs/SCRIPTS.md)
- [docs/PROJECT_EXPLANATION.md](docs/PROJECT_EXPLANATION.md)

## Current repo status

This cleaned version is honest about the original workflow:

- many scripts still contain hardcoded absolute Windows paths from the original environment
- some helper scripts assume external folders that are not in this repo
- the final Noto stage required practical QA, fallback replacement, and manual judgment
- a few helper scripts have inconsistent expected counts because the local workflow evolved over time

The repository has still been organized to make the engineering story easy to understand, and the most misleading duplicate files were archived instead of deleted.

## Install notes

Use `requirements.txt` as the main dependency list.

PyTorch should be installed in a way that matches your CUDA or CPU environment:

- [PyTorch install selector](https://pytorch.org/get-started/locally/)

The code was clearly developed in a Windows + local GPU workflow. Some scripts also assume:

- `potrace.exe`
- a prepared FontDiffuser working directory
- local font/input/output folders outside this repo

## Limitations

- Rare or symbol-heavy glyphs can fail, go blank, or vectorize poorly.
- Some Noto characters were replaced with fallback renderings from a standard font.
- The pipeline is only partially reproducible without the original datasets, checkpoints, and external tools.
- The repo still reflects a real local workflow rather than a fully parameterized production package.

## Why this is still a strong project

The value of this repository is that it shows an end-to-end generative pipeline under realistic constraints:

- model fine-tuning
- staged coverage expansion
- large-batch generation orchestration
- failure detection and repair
- cumulative packaging
- vectorization and font assembly

That makes it a much stronger AI engineering artifact than a notebook-only demo or a pure training script release.
