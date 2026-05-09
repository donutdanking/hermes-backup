# Danking's Google Workspace — GSA & Cron Setup Reference

## Current Auth Mode

Danking uses **GSA (Google Service Account)** for all cron jobs, NOT OAuth2 user credentials.

- **gws account:** `openclaw-drive@pure-fold-493713-s2.iam.gserviceaccount.com`
- **Spreadsheet ID:** `16Nt9_ADzsdoq4VPaWiv9a2k1oFQQFzaZ0xlOzebrdko`
- **Auth check:** `gws sheets list --account openclaw-drive@pure-fold-493713-s2.iam.gserviceaccount.com`

## Gmail Setup

Gmail uses himalaya skill (App Password method), NOT google-workspace skill.
See `himalaya` skill for email operations.

## REDACTED TOKEN PITFALL ⚠️

When credentials are stored with UI redaction (e.g. in OpenClaw config UI or similar tools), 
GitHub PATs get masked as `github…NaVv` or `githubpat_BQL…NaVv`.

**This is NOT a valid token — the token is MISSING, not hidden.**

When setting up cron jobs that need GitHub access:
1. Always provide the FULL token value
2. Never trust UI that shows truncated/redacted tokens as "stored correctly"
3. If a cron job fails with "token invalid" and the config shows `github…NaVv`, the token was 
   redacted by the UI and is actually missing — must supply a fresh valid token

## WordPress Credentials (for cron jobs)

- **URL:** https://bawangmerahindo.com
- **User:** adminwebex01  
- **Pass:** Opz4 J5Ub M6C1 2xeh uHEG NNYp
- **RankMath endpoint:** https://bawangmerahindo.com/wp-json/rankmath/v1/updateMeta
- **Posts endpoint:** https://bawangmerahindo.com/wp-json/wp/v2/posts

## GitHub Repo for Articles

- **Repo:** `donutdanking/bawang-merah-articles`
- **Pattern:** `artikel-[no]-id-[slug].md`, `artikel-[no]-en-[slug].md`
- **Branches:** Article files are on a published branch, not main
- **Blob URL format:** `https://github.com/donutdanking/bawang-merah-articles/blob/{commit_hash}/artikel-[no]-id-[slug].md`

## Cron Job Context (what cron jobs need)

The two migrated cron jobs need:
1. GitHub PAT (full, not redacted) — to push/pull article files
2. gws access to spreadsheet — already configured via GSA
3. WordPress Basic Auth — already configured

When cron jobs fail, verify GitHub PAT first (it's the most likely to be redacted/missing).