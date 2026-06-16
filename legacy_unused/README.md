# Legacy / Unused Files

This folder keeps scripts that were part of the original local workflow but are
not the recommended entry points for the cleaned GitHub version of the project.

Archived here on purpose:

- `prepare_noto_missing_generation_duplicate.py`
  - Misplaced under `03_character_lists/` in the original cleanup, but it is
    actually a duplicate of the Noto generation script.
- `PROJECT_FILE_LIST_snapshot.txt`
  - A generated file inventory snapshot from the audit process.
- `resize_300_oneoff.py`
  - A one-off resize helper tied to an unrelated local path and not part of the
    final font-generation pipeline.
- `colab_split_data.py`
  - Historical dataset-prep helper used by the training wrapper.
- `Copy_of_FontDiffuser_sample_local.py`
  - Older local sampling wrapper superseded by the staged generation scripts.
- `gradio_app.py`
  - Demo UI from the upstream FontDiffuser workflow, not used in the final
    batch pipeline.
