# Merge conflict evidence

To practise the workflow in CONTRIBUTING.md I made two branches that both changed the same line
(the triage disclaimer in `api/triage.py`), merged one, then resolved the conflict on the second.

## Steps
1. `git checkout -b docs/disclaimer-short` and changed the disclaimer to a short version, committed.
2. `git checkout main`, `git checkout -b docs/disclaimer-swahili` and added a Kiswahili line to the same disclaimer, committed.
3. Merged `docs/disclaimer-short` into `main` (fast forward, no problem).
4. Merged `docs/disclaimer-swahili` into `main` -> **CONFLICT in api/triage.py**.

## What git showed
```
PASTE_GIT_OUTPUT_HERE
```

## How I resolved it
I kept the full English sentence (it says who makes the clinical decision, which the short one lost)
and added the Kiswahili sentence from the second branch after it. Then I removed the markers,
ran `pytest -q` (all passed), `git add api/triage.py` and `git commit`.

## Log after the merge
```
PASTE_GIT_LOG_HERE
```
