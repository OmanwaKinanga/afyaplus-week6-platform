# Contributing to AfyaPlus Week 6 Platform

## Branches
- `main` is always working and tagged for releases (`v1.0.0`).
- Make a branch for each change: `feature/<short-name>`, `fix/<short-name>` or `docs/<short-name>`.
- Never commit straight to `main`.

## Before you push
1. `source venv/bin/activate`
2. `pytest -q` - all tests must pass (they use the stub model, no API key needed)
3. Never commit `.env`, keys or `logs/`. Only `.env.example` goes in git.
4. Small commits with clear messages, e.g. `feat: add /admin/stats`, `fix: 403 for receptionist on /triage`, `docs: curl evidence`.

## Pull requests
- Open a PR into `main`, say what changed and how you tested it (paste the pytest line or curl output).
- One teammate reviews before merge.
- If you change an API route, update `README.md` and `docs/evidence/curl_evidence.md`.

## Merge conflicts
1. Update your branch: `git checkout main`, `git pull`, `git checkout <your-branch>`, `git merge main`.
2. Git marks the clash with `<<<<<<<`, `=======`, `>>>>>>>`. Open the file and keep the right lines
   (sometimes both), then delete the markers.
3. Run `pytest -q` again.
4. `git add <file>` and `git commit` (the default merge message is fine).
5. If you are not sure which version is right, ask the other author before committing.

A real example of this is in `docs/evidence/merge_conflict.md`.

## Releases
- Bump `VERSION` in `api/version.py`, then tag: `git tag -a v1.0.1 -m "..."` and `git push origin v1.0.1`.
- Docker image tag must match: `docker build -t afyaplus-platform:1.0.1 .`
