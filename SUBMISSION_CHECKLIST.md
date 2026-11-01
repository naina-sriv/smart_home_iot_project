# Final Submission Checklist - status

| # | Item | Status |
|---|---|---|
| 1 | Source code saved and accessible | Done - this folder. **You:** push to GitHub |
| 2 | README.md (description, setup, usage) | Done. **You:** add demo video link |
| 3 | Problem Statement in /docs | Done - docs/Problem_Statement.docx |
| 4 | SRS in /docs | Done - docs/SRS.docx |
| 5 | Architecture diagram in /docs | Done - docs/figures/ (DFD L0, block diagram, wiring) |
| 6 | Unit, system tests and results documented | Done - docs/test_results.csv + Report section 5. Dashboard logic checks MT01-MT05 recorded in Report 5.2 |
| 7 | requirements.txt | Done |
| 8 | No hard-coded credentials | Done - enforced by test ST09; secrets only via env vars |
| 9 | Final presentation deck in /docs | Done - docs/Final_Presentation.pptx |
| 10 | Live demo video saved and linked | **You** - script below |
| 11 | Contributors (optional) | Individual project |
| 12 | Mentor reviewed and approved | **You** - send Synopsis + Report to Raveendra Reddy Medam |
| 13 | Tagged v1.0 | **You** - commands below |
| 14 | Project report submitted via portal | **You** - upload docs/Project_Report.docx (or .pdf) |
| 15 | Peer review feedback incorporated | **You** |

## Before you submit - things only you can do
- Tick the four declarations and sign/date the synopsis; confirm or edit the AI-tool disclosure appendix.
- Optionally create the Telegram bot (README) and screenshot one real alert.

## Git commands
```
git init && git add . && git commit -m "Smart home IoT project v1.0"
git branch -M main && git remote add origin <your-repo-url> && git push -u origin main
git tag -a v1.0 -m "Final submission" && git push origin v1.0
```

## Demo video script (3-4 minutes)
1. Introduce the problem and architecture slide (30 s).
2. Terminal: `python scripts/run_tests_report.py` -> 27 tests pass (20 s).
3. Terminal: `python -m smarthome.pipeline` -> summary numbers (20 s).
4. Dashboard: replay slider, alert banner, trends, change threshold, filter room, download alert log (90 s).
5. Telegram tab: send test alert (dry run, or real if bot is set up) (20 s).
6. Show fault-injection slide: 100 % vs 50 % (30 s).
7. State limitations and next steps (20 s).
