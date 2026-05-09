# Hermes Agent Backup

Backup otomatis setup Hermes Agent — cron jobs, skills, scripts, dan konfigurasi.

## 📁 Struktur

```
hermes-backup/
├── README.md
├── cron/
│   └── jobs.json              # Cron job definitions (tokens redacted)
├── skills/
│   └── productivity/
│       ├── google-workspace/  # GSA auth, sheets API scripts
│       │   ├── scripts/
│       │   │   ├── gsa_auth.py      # JWT auth untuk service accounts
│       │   │   ├── google_api.py    # Sheets/Gmail/Drives API wrapper
│       │   │   └── setup.py         # OAuth2 setup (user-facing)
│       │   └── references/
│       │       ├── danking-gsa-setup.md    # Danking's specific setup
│       │       └── bawangmerahindo-cms-workflow.md
│       └── github/            # GitHub skill
├── docs/
│   ├── setup-2026-05-10.md   # Initial setup notes
│   └── pipeline-flow.md       # Content pipeline documentation
├── openclaw-config/          # OpenClaw workspace config (paths only)
└── .gitignore
```

## 🔑 Credentials (TIDAK di-backup ke repo)

### Google
- GSA Key: `/home/Danking/.openclaw/google-service-account.json`
- Spreadsheet: `16Nt9_ADzsdoq4VPaWiv9a2k1oFQQFzaZ0xlOzebrdko`

### WordPress
- URL: `https://bawangmerahindo.com`
- User: `adminwebex01`
- App Password: `WP_APP_PASSWORD_REDACTED` (WordPress Application Password)

### GitHub
- PAT: `github_pat_REDACTED`
- Repo: `donutdanking/bawang-merah-articles`

## 📅 Cron Jobs

### Auto Post Blog Harian (ID: 236ad12f2ea5)
- **Schedule:** `0 7,19 * * *` (07:00 & 19:00 WIB)
- **Skills:** google-workspace, github
- **Tugas:** Baca Calendar → fetch .md dari GitHub → post ke WordPress → set RankMath SEO → update sheet

### Cek Approval 21:00 (ID: 04bbd0e8b98d)
- **Schedule:** `0 21 * * *` (21:00 WIB)
- **Skills:** google-workspace, github
- **Tugas:** Cek Ideas tab → generate konten → push ke GitHub → update Calendar

## 🔄 Content Pipeline

```
Ideas (kolom H = approve judul)
    ↓
Agent generates konten ID+EN (800-1200 kata)
    ↓
Ideas (kolom I = approve konten)
    ↓
Masuk Calendar (ID → 07:00, EN → 19:00 besok)
    ↓
Auto Post Blog Harian (cron 07:00 & 19:00)
    ↓
Published + Analytics updated
```

## 🛠️ Restore Procedure

1. Clone repo
2. Copy skill files back ke `~/.hermes/skills/`
3. Copy `cron/jobs.json` back ke `~/.hermes/cron/jobs.json`
4. Setup credentials di tempatnya masing-masing
5. Restart gateway

## 📝 Catatan

- Backup date: 2026-05-10
- Hermes version: latest ( Mei 2026 )
- Gateway PID: 1078
- Scheduler: running sebagai daemon thread di gateway
