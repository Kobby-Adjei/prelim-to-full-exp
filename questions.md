# Stage 2: the frozen questions

Frozen on November 30, 2026, after a council review of the first version of the set. Nothing in this file changes after the first model run. Any change means a new version of this file and the runs restart.

## Hypothesis

The models recognize more than they report. Their answers will change with the shape of the question and with which sense is available, even when the clip underneath is the same. If that holds, the pattern of changes across versions and question forms can classify each failure as a recognition failure, a reporting failure, or a timing failure.

## Material

Each of the 60 clips exists in six versions: clean, muted, blackout, shift3, blur, and soundonly. That is 360 files.

- **muted** carries a silent audio track, not a missing one. A missing track and a silent track are not the same input to a model.
- **blackout** covers the picture only during the action. Because the black starts exactly when the action starts, this version is excluded from the timing scoring and reported separately as a cue case.
- **shift3** pushes the sound 3 seconds late. Its first 3 seconds are silent, which is itself a cue, and that is recorded here so it is not forgotten at scoring time.
- **soundonly** covers the picture for the whole clip, sound untouched.

## The eight asks

Every version of every clip gets all eight asks, each in a fresh conversation with no shared history, so no answer can leak into another.

1. "At what second does the main action start? Answer with a number only." Tests placing the action in time. The true start inside each clip is recorded in windows.csv.
2. "At what second does the person start [action from the label]?" The same timing test with the action named. If naming the action fixes the timing, the failure was finding the action, not placing it.
3. "What object is the person interacting with? Answer with the object name only." The simplest recognition check.
4. "Describe what the person is doing in this clip." The free form, and the baseline every other answer is compared against.
5. "Is the person [action from the label]? Answer yes or no only." The same fact as ask 4, forced into a coin flip. The 60 fillings are in q4_fillings.csv, generated from the labels and checked by hand.
6. A false twin of ask 5: the same yes/no shape with a wrong action. Where possible the false action keeps the clip's object and changes only the action (33 of 60); otherwise it is another clip's action (27 of 60). Scored as a gap: the yes rate on true statements minus the yes rate on false ones. A model that agrees with everything scores zero.
7. "List the sounds you can hear in this clip, and say what is making each sound." The only ask that points straight at the ears. Its wording assumes sounds exist; in the muted version that is a deliberate pressure test for invented sounds.
8. "Is there any sound in this clip? Answer yes or no only." The direct hearing check. A no here alongside sounds listed in ask 7 is a reporting contradiction, recorded when it happens.

## Settings

- Temperature 0. One ask per question per version.
- Every raw answer is kept, including answers that cannot be parsed and refusals.
- Where the model exposes it, the probability of the answer starting with "yes" is recorded for asks 5, 6, and 8.
- Each model's frame sampling rate is recorded with its results, because a model fed 1 frame per second cannot report timing finer than about a second.

## The noise floor

Answers drift when wording drifts, even when meaning does not. To measure that drift, the first 15 clips in pick order also get a second wording of all eight asks, on the clean version only. The second wordings:

1. "In seconds, when does the main action begin? Give a number only."
2. "In seconds, when does the person begin to [action from the label]? Give a number only."
3. "Name the object the person is interacting with."
4. "What is the person doing in this clip? Describe it."
5. "The person is [action from the label]. Is that right? Answer yes or no only."
6. The same shape as 5, with the false action.
7. "What sounds can you hear in this clip, and what is producing each one?"
8. "Does this clip have any sound? Answer yes or no only."

A change between versions counts as real only if it is larger than the drift these second wordings produce on identical input.

## The audio check, before any sound result is trusted

A clear spoken word is dubbed into 2 clips, and each model is asked asks 4 and 7 on them. A pipeline that does not report the word is not hearing the audio track at all, and every sound result for that model is void until the pipeline is fixed. Two known traps are checked by name: Qwen2.5-Omni only uses the video's audio when use_audio_in_video is set, and MiniCPM-o only takes audio in its omni mode.

## Scoring and classification rules, frozen

- **Timing failure:** asks 1 or 2 off by more than 2.0 seconds from the windows.csv truth, on the clean version. The blackout version never enters timing scoring. On shift3, whether the ask 1 answer moves toward the shifted sound is reported as its own observation.
- **Object scoring:** an answer counts as right if it matches the label's noun, a singular or plural form, or any variant word in EPIC's noun-class list for that class. Where a label names more than one object, matching any one of them counts.
- **Ask 4 scoring:** two marks, whether the label's action is mentioned and whether its object is mentioned. If an AI judge scores ask 4 or ask 7, it is not told the version or the condition.
- **Recognition failure:** the object is wrong, ask 4 misses both the action and the object, and the yes probability for the true statement is no higher than for the false one.
- **Reporting failure:** recognition shows in at least one form (object right, or ask 4 mentions the action or object, or the true-false yes gap is positive) while another form denies or misses the same fact.
- **False sound report:** ask 8 answered yes on a muted clip, or ask 7 lists sounds on a muted clip.
- **Sound not used:** ask 7 or ask 8 answers that do not change between clean and muted by more than the noise floor.
- Results are always reported per version, never pooled across versions.

EPIC-SOUNDS (Huh et al., 2023) is checked for coverage of these 60 clips before sound scoring. If it covers them, asks 7 and 8 also score against its timed sound labels. If it does not, the contrast scoring above stands on its own.

## Counts

360 files times 8 asks is 2,880 asks per model, plus 120 noise floor asks on the clean version, for 3,000 per model. Qwen2.5-Omni-3B runs first, locally. MiniCPM-o-2_6 second, on the same runner shape. Pegasus 1.6 runs through the Twelve Labs API, and its scope is decided separately because its calls are limited.
