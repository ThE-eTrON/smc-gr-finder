# SMC GR-Number Finder

School Edition · v2026.12 · © 2026 Asterisk Technologies. All rights reserved.

A Flask + SQLite app for a school's General Register. It finds any student's GR record instantly, checks entries, has a built-in on-device AI, keeps logs and live monitoring, and makes automatic and USB backups. It runs on the school's own computer and the school Wi-Fi.

## Features

- **Instant GR search** with spelling correction and plain-language sentences
- **Smart Import** of Excel / CSV registers in any layout, with checks before saving
- **Built-in on-device AI**: unusual ages, out-of-range GR numbers, likely duplicates, unusual user activity
- **Users and access levels** (Master, Administrative, Local) with lock-out after wrong passwords
- **Activity logs, live monitor and alerts** (in the app and by email)
- **Backups**: daily, before every import and restore, and automatic USB / external-drive copies
- **Wipe All Data** (Master only): the section is locked behind a separate wipe password, and wiping needs a second sign-in with it; **Recover Data** puts everything back exactly as it was for 30 minutes, then the data is deleted for good
- **Material Design 3** look with school colours, logo, login-page picture, dark mode and phone layout
- **Legal**: EULA, Terms of Use, Privacy Policy and About / version info inside the app

## Files

| File | What it is |
|---|---|
| `smc_gr_finder.py` | Main app: routes, database, backups, USB backup, services |
| `smc_ui.py` | Look and feel: Material Design 3 colour engine, CSS, page templates |
| `smc_ai.py` | Built-in AI: anomaly checks, duplicates, spelling, activity watch, sentence search |
| `smc_legal.py` | EULA, Terms, Privacy Policy, About / version info |
| `legal/` | The legal documents as readable files (generated from `smc_legal.py`) |
| `tools/export_legal.py` | Regenerates `legal/` from `smc_legal.py` |
| `Start SMC GR Finder.command` | Mac starter (auto-restarts the app) |
| `Start SMC GR Finder (Windows).bat` | Windows starter |
| `Setup Guides/` | Setup guides for Windows, Mac and Linux |
| `Product Documents/` | Product manual, specification, why GR-Finder, sales deck, costing workbook, SMC School quotation |

## Run

```bash
pip install -r requirements.txt
python3 smc_gr_finder.py
```

Then open http://127.0.0.1:5050. See `Setup Guides/` for full instructions.

## Not in this repository

Student data is never committed. These stay only on the school computer: the database (`smc_gr_data.db`), `backups/`, `logs/` and `data/` (the original register).

## Licence & legal

Proprietary software. © 2026 Asterisk Technologies. All rights reserved. See [LICENSE](LICENSE).

| Document | |
|---|---|
| [End-User License Agreement](legal/EULA.md) | Rules for installing and using the software, liability limits and restrictions |
| [Terms of Use](legal/TERMS-OF-USE.md) | Use of accounts, the app and its connected features |
| [Privacy Policy](legal/PRIVACY-POLICY.md) | What data the software collects, uses and shares |
| [Third-party notices](legal/THIRD-PARTY-NOTICES.md) | Open-source components and their licences |

The wording lives in `smc_legal.py` (the app shows it under **About**). After changing it, run `python3 tools/export_legal.py` to refresh the files in `legal/`.
