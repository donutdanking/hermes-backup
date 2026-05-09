# Content Pipeline — bawangmerahindo.com

## Overview

Automated content workflow untuk blog bawangmerahindo.com, menggunakan Hermes Agent + Google Sheets + GitHub + WordPress.

## Pipeline Flow

```
┌─────────────────────────────────────────────────────────────┐
│  STEP 1: Ideas Tab — Approval Judul                        │
├─────────────────────────────────────────────────────────────┤
│  Kolom E (Status) = 'Idea'                                │
│  Kolom H (Approval Title/Topic) = TRUE / ✅ / 'TRUE'       │
│                                                             │
│  → Agent auto-generates:                                    │
│    - Konten ID (800-1200 kata)                             │
│    - Konten EN (800-1200 kata)                             │
│  → Status updated: 'Idea' → 'Writing'                       │
│  → Files pushed to GitHub                                   │
│  → Status updated: 'Writing' → 'Written'                    │
│  → GitHub links stored in Kolom J (ID) & K (EN)            │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  STEP 2: Ideas Tab — Approval Konten                       │
├─────────────────────────────────────────────────────────────┤
│  Kolom E (Status) = 'Written'                              │
│  Kolom I (Approval Artikel) = TRUE / ✅ / 'TRUE'           │
│  BELUM ada di Calendar                                     │
│                                                             │
│  → Ditambahkan ke Calendar sheet:                           │
│    - Baris 1: [besok, judul ID, bawangmerahindo.com,      │
│                 Scheduled, Dan, ID, catatan, 07:00]         │
│    - Baris 2: [besok, judul EN, bawangmerahindo.com,       │
│                 Scheduled, Dan, EN, catatan, 19:00]         │
│  → Status updated: 'Written' → 'Scheduled'                  │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  STEP 3: Calendar — Scheduled Posts                        │
├─────────────────────────────────────────────────────────────┤
│  Cron "Auto Post Blog Harian" jalan @ 07:00 & 19:00 WIB    │
│                                                             │
│  Cek Calendar: Date = HARI INI & Post Time = jam skrg       │
│                                                             │
│  → Fetch .md dari GitHub                                   │
│  → Convert Markdown → HTML                                  │
│  → Extract excerpt (meta description)                       │
│  → POST ke WordPress (status: publish)                     │
│  → Set RankMath SEO meta                                   │
│  → Update Calendar: 'Scheduled' → 'Published'              │
│  → Append ke Published sheet                               │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  STEP 4: Published + Analytics                             │
├─────────────────────────────────────────────────────────────┤
│  Published sheet: [Judul, Platform, URL, Tanggal,           │
│                    Bahasa, Catatan]                         │
│                                                             │
│  Analytics sheet: [Judul, "Blog", 0, 0, 0, 0,             │
│                   "YYYY-MM-DD - YYYY-MM-DD"]                │
└─────────────────────────────────────────────────────────────┘
```

## Google Sheets Structure

### Ideas Tab
| Column | Content                    |
|--------|---------------------------|
| A      | No                        |
| B      | Date                      |
| C      | Topic/Title (ID)          |
| D      | Topic/Title (EN)          |
| E      | Status (Idea/Writing/Written/Scheduled/Published) |
| F      | Author                    |
| G      | Notes                     |
| H      | Approval Title (TRUE/✅)   |
| I      | Approval Artikel (TRUE/✅) |
| J      | GitHub Link (ID)          |
| K      | GitHub Link (EN)          |

### Calendar Tab
| Column | Content            |
|--------|--------------------|
| A      | Date               |
| B      | Title              |
| C      | Platform           |
| D      | Status             |
| E      | Assigned To        |
| F      | Language           |
| G      | Notes              |
| H      | Post Time (WIB)    |

### Published Tab
| Column | Content    |
|--------|------------|
| A      | Title      |
| B      | Platform   |
| C      | URL        |
| D      | Date       |
| E      | Language   |
| F      | Notes      |

## Cron Jobs

### Auto Post Blog Harian
- **ID:** `236ad12f2ea5`
- **Schedule:** `0 7,19 * * *` (07:00 & 19:00 WIB)
- **Skills:** google-workspace, github

### Cek Approval 21:00
- **ID:** `04bbd0e8b98d`
- **Schedule:** `0 21 * * *` (21:00 WIB)
- **Skills:** google-workspace, github

## Credentials

| Service | Credential | Path/Value |
|---------|-----------|-------------|
| Google Sheets | Spreadsheet ID | `16Nt9_ADzsdoq4VPaWiv9a2k1oFQQFzaZ0xlOzebrdko` |
| Google GSA | Key file | `/home/Danking/.openclaw/google-service-account.json` |
| WordPress | URL | `https://bawangmerahindo.com` |
| WordPress | User | `adminwebex01` |
| WordPress | App Password | `Opz4 J5Ub M6C1 2xeh uHEG NNYp` |
| GitHub | PAT | `github_pat_11CDC5NQY05...NaVf` |
| GitHub | Repo | `donutdanking/bawang-merah-articles` |

## SEO Requirements

- Keyword utama di 100 kata pertama
- H2, H3 subheadings
- Paragraf pertama = ringkasan (untuk meta description)
- Internal links ke artikel terkait
- CTA di akhir artikel
