# ALS — Adaptive Learning Skill

**An adaptive learning engine**

[中文](README.md) · [v0.2.0](https://github.com/Lore-x723/adaptive-learning-skill/tree/v0.2.0) · [MIT](LICENSE)

[![ALS tests](https://github.com/Lore-x723/adaptive-learning-skill/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/Lore-x723/adaptive-learning-skill/actions/workflows/tests.yml)

ALS helps university students study independently. Given a challenging topic or source, it uses a prerequisite graph and recorded assessment evidence to identify gaps, plan the next step within the available time, and revise the plan after assessment. Learners can resume with their locally saved state and review schedule.

## Features

| Feature | Implementation in v0.2 |
| --- | --- |
| Agent Skills workflow | Codex follows [SKILL.md](SKILL.md) to parse sources, diagnose gaps, teach, assess one question at a time, and give feedback. |
| Sources and prerequisites | Python extracts Markdown/TXT line numbers or PDF text-layer page numbers and a file hash. Codex drafts the graph from the source. Python validates the directed acyclic graph (DAG) and its prerequisites. |
| Evidence-driven learner state | Mastery, confidence, and assessment history are stored by learner and course. Evidence IDs and normalized question–answer fingerprints deduplicate retries. A SQLite transaction saves the event and state together. |
| Planning and review | Plans combine diagnosis, target, passed prerequisites, reviews due, and a time budget. They mark which tasks are ready and which depend on further assessment. |
| Local dashboard | Seven views cover overview, graph, path, diagnosis, assessments, review, and profile. The graph supports zoom, pan, and node inspection. The dashboard checks SQLite for changes every five seconds. |

## Screenshots

These screenshots show the running dashboard with synthetic demo assessment records. The dashboard UI is currently in Chinese.

**Learning overview** · View learner state and tasks that are ready.

![ALS learning overview](assets/dashboard-overview.png)

**Adaptive path** · View task order, estimated duration, and prerequisites.

![ALS adaptive learning path](assets/dashboard-path.png)

**Interactive graph** · Explore quantum mechanics prerequisites, mastery, and node details.

![ALS quantum mechanics graph](assets/dashboard-quantum-graph.png)

## Architecture

```mermaid
flowchart LR
    U["Material, goals, and answers"] --> A["Codex Agent Skills workflow"]
    A --> L["Model: semantic extraction, teaching, scoring"]
    L --> P["Python: DAG validation, state, decisions"]
    P <--> S[("Local SQLite")]
    S --> D["Read-only HTTP dashboard"]
    P -->|"Ready tasks and reasons"| A
```

Codex interprets materials, asks questions, and scores answers against a rubric. Given structured inputs, Python computes mastery updates, deduplication, prerequisite order, time budgets, and review dates deterministically. The engine, CLI, and dashboard run independently without an extra model API key. Interactive tutoring needs a Codex environment that supports Agent Skills and can run local scripts.

## Core algorithms

- **DAG and planning.** Validate the graph and gather the target and all of its prerequisites. Select tasks by topological order and priority, enforce the time budget, and recalculate after recording an assessment.
- **Mastery and confidence.** Unassessed nodes start in an unknown state. Scores and hints update mastery. Independent evidence builds heuristic confidence. Current mastery thresholds are 75/100 and 0.6 confidence.
- **Evidence deduplication.** Check explicit evidence IDs per learner and course, and compare Unicode- and whitespace-normalized question–answer fingerprints per node. One transaction handles concurrent retries and state updates.
- **Spaced review.** A simplified SM-2-inspired scheduler puts due prerequisites on the target's path back into the plan.

See the [algorithm reference](references/adaptive-algorithm.md) for formulas, priorities, and migration behavior.

## Quick start

You need Git and Python 3.10+. These Python commands work from Windows PowerShell, macOS, or Linux. Substitute `python3` if your system uses that command. The requirements file installs `pypdf` for PDF support and its regression test.

```sh
git clone https://github.com/Lore-x723/adaptive-learning-skill.git
cd adaptive-learning-skill
python -m pip install -r requirements.txt
python scripts/doctor.py
python scripts/als.py --db als-demo.sqlite3 demo
python scripts/als.py --db als-demo.sqlite3 plan demo-beginner determinants --target determinant --minutes 30
python dashboard/server.py --db als-demo.sqlite3
```

Open [127.0.0.1:3000](http://127.0.0.1:3000). On Windows you can also double-click `start.cmd` or run `.\start.cmd` from PowerShell. This launcher uses a dedicated demo database. To run the automated tests, use `python -m unittest discover -s tests -v`.

**Use in Codex.** Clone the repository into `.agents/skills/adaptive-learning-skill` under the workspace you will open in Codex. Windows users with an existing checkout can run `powershell -NoProfile -ExecutionPolicy Bypass -File scripts/install-skill.ps1 -ProjectPath <workspace-path>`. Enter `$adaptive-learning-skill` in Codex and provide a source, goal, and time budget. For example, ask to study the determinant example in 30 minutes, starting with prerequisite diagnosis. See the [installation and user guide](docs/USER-GUIDE.md).

## Teaching cases

Run `demo` first, then compare learners with the same target and budget. Switch learners in the dashboard or run `python scripts/als.py --db als-demo.sqlite3 plan <learner> <course> --target <target> --minutes <budget>`.

| Case | Course / target / budget | Prerequisites need work | Prerequisites supported by evidence |
| --- | --- | --- | --- |
| [Linear algebra: determinants](examples/linear-algebra/source.md) | `determinants` / `determinant` / 30 min | `demo-beginner` starts with rational arithmetic | `demo-advanced` starts with 2×2 determinants |
| [Quantum mechanics: wavefunctions and stationary states](examples/quantum-mechanics/lesson.md) | `quantum-v1` / `stationary` / 90 min | `demo-qm-beginner` starts with mathematical prerequisites such as complex modulus squared | `demo-qm-advanced` starts with wavefunctions and probability |

## Testing and validation

- Local regression tests on Windows with Python 3.14 passed all 29 tests with zero skips. The headless Edge browser acceptance check also passed.
- GitHub Actions runs Python 3.10 and 3.12 on Ubuntu and Windows. The badge above shows the current `main` status.
- See the [validation scope and reproduction steps](docs/VALIDATION.md). macOS and a live end-to-end Codex tutoring session remain unverified.

## Status and limitations

ALS v0.2 is a local, single-user MVP. Mastery and confidence are heuristics awaiting educational calibration. Open-ended scoring and semantic extraction require human review. PDFs need a text layer. Scanned pages need external OCR. Deduplication covers normalized text. Semantic paraphrases and recalculation of legacy duplicates are outside its current scope. Review scheduling is simplified, the dashboard is for local use, and profiles cover one course at a time. Real-world learning outcomes remain unverified.

Priorities include a live Codex tutoring walkthrough, macOS validation, more traceable cases, and evaluating scoring consistency and learning metrics. [Roadmap](docs/ARCHITECTURE.md)

## Standards, license, and contribution

The project follows the Agent Skills Specification and OpenAI's skill-building guidance through the standard skill directory layout, YAML frontmatter, on-demand reference loading, and modular scripts. [Agent Skills Specification](https://agentskills.io/specification) · [OpenAI skill-building guide](https://learn.chatgpt.com/docs/build-skills)

ALS is MIT-licensed. Issues, feature suggestions, and pull requests are welcome. [MIT License](LICENSE) · [Issues](https://github.com/Lore-x723/adaptive-learning-skill/issues) · [Pull requests](https://github.com/Lore-x723/adaptive-learning-skill/pulls) · [Changelog](CHANGELOG.md)
