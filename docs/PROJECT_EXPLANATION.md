# Project Explanation

## Short version

This project takes a small set of my own handwritten Chinese glyph samples and turns them into a much larger handwriting-style font dataset using conditional diffusion, practical quality control, and font-building utilities.

It started as a machine learning problem, but it became an AI engineering problem:

- how to expand coverage safely
- how to detect silent failures
- how to recover from bad generations
- how to preserve personalized glyphs wherever possible
- how to turn thousands of raster outputs into usable font assets

## What the project actually is

This is not a classification project.

The core model is a conditional diffusion model based on FontDiffuser. The model generates glyph images conditioned on:

- the target character content
- the reference handwriting style

The model was fine-tuned on a personalized handwriting style, then used to generate missing glyphs across increasingly difficult target sets.

## Why the staging matters

The project did not jump straight from a small handwritten dataset to a full long-tail font.

It used:

- `handwritten seed -> MOE`
- `MOE -> Big5`
- `Big5 -> Noto`

This makes engineering sense because each stage increases difficulty:

- MOE is smaller and more common
- Big5 expands traditional Chinese coverage significantly
- Noto introduces a larger long tail and more unusual symbols

The later the stage, the more likely the model is to produce:

- blanks
- faint strokes
- malformed symbols
- unstable rare glyphs

So the pipeline adds more QA and fallback logic as coverage increases.

## What was technically hard

The hard part was not only training the model.

The hard part was building a usable system around it:

- extracting and normalizing the target character sets
- automating generation in large batches
- checking whether every requested codepoint actually appeared
- detecting blank or nearly blank outputs
- re-running only the failed subsets
- handling space-like and invisible glyphs correctly
- replacing unrecoverable failures with deterministic fallbacks
- keeping handwritten originals ahead of generated fallbacks in cumulative packages
- converting the final raster dataset into vector font assets

## How the project was evaluated

Evaluation in this repository is practical and operational rather than benchmark-heavy.

The main evaluation methods are:

- coverage checks
- output count validation
- blank-glyph detection
- duplicate detection
- manual visual QA
- fallback replacement where generation was not reliable enough

That is honest to the real task. For a font-generation pipeline, usable coverage and failure recovery matter more than a single academic score.

## What this says about the project

This project is strong because it shows:

- generative AI model adaptation
- dataset and target-list engineering
- staged rollout design
- long-tail failure handling
- reproducibility tradeoff awareness
- packaging and delivery thinking beyond the model itself

In other words, it is closer to a real AI product or research engineering pipeline than a single notebook experiment.

## Limitations

The repository also has real limitations, and they should be stated directly:

- raw handwriting input data is not included
- trained checkpoints are not included
- several scripts still contain hardcoded absolute Windows paths
- some helper scripts reflect intermediate local workflow states
- the exact external `run_pico.py` cleanup step is missing
- final SVG-to-TTF/OTF export is not fully preserved in this repo
- rare Noto glyphs still needed fallback replacement or manual correction

So this is not a perfect reproducibility package.

It is better described as:

- a cleaned source-of-truth code release
- a defensible portfolio project
- a strong engineering narrative around generative font creation

## How to explain it in an interview or presentation

One good explanation is:

"I started from a limited set of personalized handwritten glyphs and fine-tuned FontDiffuser to reproduce that writing style. Instead of trying to generate a full Chinese font in one step, I expanded coverage in stages from MOE to Big5 to Noto, because the long tail becomes much harder and less stable. The most important engineering work was not just training the model, but building the validation and repair pipeline: coverage checks, blank detection, targeted regeneration, fallback replacement, cumulative packaging, and vectorization into font assets. That made the project much more like a real generative systems workflow than a simple model demo."

## Why it is portfolio-worthy

If development stopped today, the project is still meaningful because it demonstrates:

- a real generative AI use case
- clear problem decomposition
- honest handling of imperfect model behavior
- end-to-end pipeline ownership
- practical delivery thinking from raw data to final asset
