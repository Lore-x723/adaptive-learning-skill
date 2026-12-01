# Adaptive Learning Skill v0.2

A reusable Codex Skill for prerequisite diagnosis, evidence-based mastery updates, deterministic adaptive planning and local spaced review. No additional model API is required.

Built incrementally on v0.1. Python handles validation, DAG planning, evidence deduplication and SQLite transactions; Codex performs semantic extraction, tutoring and rubric grading.

## Run
Python 3.10+. Windows: double-click `start.cmd` (Demo), or run `start.cmd -Real` for your personal database. `ALS_DB` overrides the real database path. Optional PDF dependency:
```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python scripts/als.py --db demo.sqlite3 demo
python dashboard/server.py --db demo.sqlite3
```
Visit http://127.0.0.1:3000. Select a learner, course, goal and time budget. The read-only dashboard polls the actual SQLite database every five seconds. The SVG graph supports zoom, pan, edges and node inspection.

## Install
Copy the whole directory into your project at `.agents/skills/adaptive-learning-skill`, or use `scripts/install-skill.ps1 -ProjectPath C:\YourProject`. Check `/skills` in Codex, then invoke `$adaptive-learning-skill`. See [Windows/Codex acceptance instructions](docs/WINDOWS-CODEX-ACCEPTANCE.md). Actual Windows and human Codex sessions have NOT been verified here.

Includes determinant and quantum-mechanics cases with two synthetic learner profiles each. These are executed demonstrations, not human learning outcomes. PDF tests generate and parse a real two-page PDF and persist page-level provenance.

v0.2 adds ID/content deduplication (including concurrent retries), mastered-but-due planning, stronger validation, local launchers and interactive visualization. Opening v0.1 databases builds indexes without rewriting historical states; old duplicate evidence is reported, not retroactively recalculated. Back up your database before upgrading. Deduplication is textual, not semantic.

The scheduler is SM-2 inspired, not complete SM-2 or FSRS. No OCR or arbitrary C-code execution. MIT licensed. See [Chinese guide](README.md), [algorithm](references/adaptive-algorithm.md), [test report](docs/test-report.txt) and [release checklist](docs/RELEASE.md).
