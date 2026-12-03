# Contributing to AfyaPlus Platform

1. Fork the repo and create a branch: `git checkout -b feat-your-change`
2. Keep commits small and semantic (`feat:`, `fix:`, `docs:`).
3. Run `python -m py_compile` on changed files before pushing.
4. Open a PR against `main` with a clear description and test steps.
5. At least one review from a teammate before merging.

## Merge conflict policy
If two PRs touch the same file, the second author rebases on `main`
and resolves conflicts before re-requesting review.
