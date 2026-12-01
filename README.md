# prelim-to-full-exp

Project K, the full experiment. The preliminary studies live in the earlier repo: https://github.com/Kobby-Adjei/project-k

## What this is

I study failure attribution in audio-visual multimodal models: when a model that can watch and listen gives a wrong answer, I want a repeatable way to say which part failed. Did the model fail to recognize the information, fail to report what it recognized, or fail to place it in time?

The preliminary studies found the failures one at a time. This repo holds the full experiment, which tests them in three connected stages:

- **Stage 1** builds the test set: a fairly picked pool of kitchen clips, plus controlled changed versions of each clip.
- **Stage 2** runs three models on every version: Pegasus 1.6, Qwen2.5-Omni-3B, and MiniCPM-o-2_6. Each clip is asked about in more than one form.
- **Stage 3** classifies the failures from the answers: contradictory reporting, dependence on the picture, false sound reports, and timing errors.

## Stage 1: the clip pool

The clips come from EPIC-KITCHENS-100, a public dataset of kitchen videos with human-written labels. Each label names one short action, who did it, and the second it starts and stops. The dataset is CC BY-NC 4.0, for non-commercial research. The clips themselves are not in this repo. Anyone with access to the dataset can rebuild them exactly with the scripts here.

### The pick

`pick.py` reads the training label file (67,218 labeled moments) and picks 60 moments by a fixed rule:

1. Keep only moments that run 2.5 to 10 seconds.
2. Shuffle what is left, with the random seed fixed at 42.
3. Walk the shuffled list. Skip a moment if its action is already picked, and skip it if its person already has 4 picks.
4. Stop at 60.

The result is 60 clips covering 60 different actions across 22 different people, saved in `pick60.csv`. Because the seed is fixed, running `pick.py` again on the same label file produces the identical 60 in the identical order.

### The cuts

`cut.py` cuts each picked moment straight from the dataset files hosted by the University of Bristol, asking the server for only the seconds needed. Each clip holds a lead-in before the action, the whole action, and 4 seconds after it ends. The lead-in varies from 3 to 8 seconds, set by a fixed rule from the clip's ID, so the action does not start at the same second in every clip. The exact window of every clip is recorded in windows.csv. The extra room protects the action from being sliced by a slightly early or late human label, and it gives the model the lead-up and the settle to judge against.

Each video's true address is read from the dataset's own file map (`md5.csv` in the official epic-kitchens-download-scripts repo). Older videos and newer videos sit under different roots and path shapes; the map settles which.

### The changed versions

`versions.py` and `blur.py` make four changed copies of every clip:

- **muted**: the sound is replaced by a silent track. If the answers do not change, the sound was never part of them.
- **blackout**: the picture is covered in black during the action only, sound untouched.
- **shift3**: the sound is pushed 3 seconds late, so it no longer lines up with the picture.
- **blur**: the picture is heavily blurred, sound untouched. This version follows a suggestion from Dr. Andrew Ross, to test how much of the answer depends on fine visual detail.
- **soundonly**: the picture is covered in black for the whole clip, sound untouched. Whatever a model can name here, it got from listening.

## How to rerun Stage 1

You need Python 3 (standard library only), ffmpeg, the EPIC-KITCHENS-100 training label file, and the official download-scripts repo beside these scripts. Then, from this folder:

```
python3 pick.py
python3 cut.py
python3 versions.py
python3 blur.py
```

Every script skips work that is already done, so an interrupted run can simply be started again. The first build ran on ffmpeg 4.4.2.

## Status

Stage 1 is complete: 60 clips cut, and five changed versions of each, 300 files in total. The Stage 2 questions, settings, and scoring rules are frozen in questions.md. The model runs come next.
