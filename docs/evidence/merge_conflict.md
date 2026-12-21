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
$ git merge docs/disclaimer-swahili
Auto-merging api/triage.py
CONFLICT (content): Merge conflict in api/triage.py
Automatic merge failed; fix conflicts and then commit the result.

$ git status
UU api/triage.py        (both modified)

api/triage.py:
<<<<<<< HEAD
DISCLAIMER = "AfyaPlus gives guidance only, not medical advice."
=======
DISCLAIMER = "AfyaPlus gives non-diagnostic guidance only; a qualified health provider makes all clinical decisions. AfyaPlus hutoa mwongozo tu; mtoa huduma wa afya aliye hitimishu ndiye hufanya maamuzi ya kliniki."
>>>>>>> docs/disclaimer-swahili
```

## How I resolved it
I kept the full English sentence (it says who makes the clinical decision, which the short one lost)
and added the Kiswahili sentence from the second branch after it. Then I removed the markers,
ran `pytest -q` (all passed), `git add api/triage.py` and `git commit`.

## Log after the merge
```
$ git log --oneline --graph
*   88ab871 Merge branch 'docs/disclaimer-swahili': keep full disclaimer, add Kiswahili
|\
| * 938326c Add Kiswahili line to triage disclaimer
* | 8a0f102 Shorten triage disclaimer
|/
* 0e7d241 Week 6 platform: FastAPI + JWT + MCP + LangChain agent
* d7bfeda Add env template
* ccd9529 Initial commit: afyaplus-platform
```
