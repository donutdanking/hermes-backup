# BawangMerahIndo.com CMS Workflow

## WordPress REST API (Primary Posting Method)

WordPress xmlrpc.php and wp-admin endpoints return 403 on this server. 
**Use the REST API instead.**

### Auth: Application Password (NOT account password)
- User: `adminwebex01`
- Password: `WP_APP_PASSWORD_REDACTED` — this is a WordPress Application Password, generated at: WP Admin → Users → Application Passwords
- Endpoint: `https://bawangmerahindo.com/wp-json/wp/v2/posts`
- Category ID for articles: `64`

### Post an article (Python)
```python
import base64, requests, markdown, re
from datetime import date

WP_URL = 'https://bawangmerahindo.com/wp-json/wp/v2'
WP_USER = 'adminwebex01'
WP_PASS = 'WP_APP_PASSWORD_REDACTED'  # Application Password
CAT_NEWS = 64

def md_to_html(md_text):
    return markdown.markdown(md_text, extensions=['extra'])

def extract_excerpt(html):
    plain = re.sub(r'<[^>]+>', ' ', html)
    plain = re.sub(r'\s+', ' ', plain).strip()
    lines = [l.strip() for l in plain.split('.') if len(l.strip()) > 30]
    for l in lines:
        if 'bawang merah indo' not in l.lower()[:40] and 'oleh:' not in l.lower()[:10] and 'by:' not in l.lower()[:5]:
            excerpt = l[:155]
            if len(l) > 155: excerpt += '...'
            return excerpt
    return plain[:155] + ('...' if len(plain) > 155 else '')

def post_article(title, md_content, slug, lang):
    html = md_to_html(md_content)
    excerpt = extract_excerpt(html)
    seo_suffix = '| Bawang Merah Indonesia' if lang == 'id' else '| Indonesian Shallot Supplier'
    
    post_data = {
        'title': title,
        'content': html,
        'excerpt': excerpt,
        'status': 'publish',
        'categories': [CAT_NEWS],
        'slug': slug,
    }
    r = requests.post(f'{WP_URL}/posts', auth=(WP_USER, WP_PASS),
        headers={'User-Agent': 'BMCP-AutoPost/1.0'}, json=post_data, timeout=30)
    return r.json()

# Example: post article #1 ID
result = post_article(
    title='4 Varietas Bawang Merah Unggulan Indonesia yang Wajib Kamu Kenali',
    md_content=md_text,
    slug='4-varietas-bawang-merah-unggulan-indonesia-id',
    lang='id'
)
print(result.get('id'), result.get('link'))
```

### Get existing posts (verify auth)
```python
import requests
r = requests.get('https://bawangmerahindo.com/wp-json/wp/v2/posts?per_page=1', 
    auth=('adminwebex01', 'WP_APP_PASSWORD_REDACTED'),
    headers={'User-Agent': 'BMCP-AutoPost/1.0'}, timeout=30)
print(r.status_code, r.json()[0]['id'])
```

## Google Sheets API (via GSA)

Do NOT use `gws` CLI — it's not installed in this environment.
Use `gsa_auth.py` + direct Sheets REST API.

### Get fresh GSA token
```python
import subprocess
token = subprocess.check_output([
    'python3', 
    '/home/Danking/.hermes/skills/productivity/google-workspace/scripts/gsa_auth.py', 
    'get-token'
]).decode().strip()
```

### Update Calendar row status (PATCH via requests)
```python
import requests
headers = {'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'}
SHEET_ID = '16Nt9_ADzsdoq4VPaWiv9a2k1oFQQFzaZ0xlOzebrdko'

# Update Calendar D14 to "Published"
url = f'https://sheets.googleapis.com/v4/spreadsheets/{SHEET_ID}/values/Calendar!D14?valueInputOption=RAW'
r = requests.put(url, headers=headers, json={'values': [['Published']]}, timeout=30)
print(r.status_code)  # 200 = success
```

### Append to Published sheet
```python
# Get current last row
r = requests.get(f'https://sheets.googleapis.com/v4/spreadsheets/{SHEET_ID}/values/Published!A:A', 
    headers=headers, timeout=30)
existing = r.json().get('values', [])
next_row = len(existing) + 1

# Append rows
append_url = f'https://sheets.googleapis.com/v4/spreadsheets/{SHEET_ID}/values/Published!A{next_row}:F{next_row+1}?valueInputOption=RAW'
rows = {
    'values': [
        ['Article Title', 'Blog', 'https://example.com/post-url', str(date.today()), 'ID', 'Auto-published'],
    ]
}
r2 = requests.put(append_url, headers=headers, json=rows, timeout=30)
print(r2.json())  # {'updatedRows': 1, 'updatedCells': 6} = success
```

## GitHub: Fetch Article Content

```python
import base64, requests

GH_TOKEN = 'github_pat_REDACTED'
GH_REPO = 'donutdanking/bawang-merah-articles'

def gh_get_content(path):
    url = f'https://api.github.com/repos/{GH_REPO}/contents/{path}'
    r = requests.get(url, headers={
        'Authorization': f'Bearer {GH_TOKEN}',
        'Accept': 'application/vnd.github.v3+json'
    }, timeout=30)
    return base64.b64decode(r.json()['content']).decode('utf-8')

# Example
md = gh_get_content('artikel/artikel-1-id-4-varietas-bawang-merah-unggulan.md')
```

## Cron Job Failure Recovery (Manual Override)

When cron jobs fail to post articles, follow this sequence:

1. **Check Calendar** for scheduled posts with `Status = Scheduled`
2. **Fetch article .md** from GitHub repo `donutdanking/bawang-merah-articles/artikel/`
3. **Post via WP REST API** with Application Password auth
4. **Update Google Sheets**:
   - PATCH Calendar row status to `Published`
   - PUT append to Published sheet

**Never try xmlrpc.php** — it returns 403 on this server.
**Never use gws CLI** — not installed in this environment.
**Always use Application Password** for WP, not the account password.

## Spreadsheet IDs & Sheet Names

| Item | Value |
|------|-------|
| Spreadsheet ID | `16Nt9_ADzsdoq4VPaWiv9a2k1oFQQFzaZ0xlOzebrdko` |
| Ideas sheet | `sheetId: 0` |
| Calendar sheet | `sheetId: 866171106` |
| Published sheet | `sheetId: 726312628` |
| Analytics sheet | `sheetId: 986054999` |

Calendar columns: Date | Title | Platform | Status | Assigned To | Language | Notes | Post Time (WIB)
Published columns: Title | Platform | URL | Date | Language | Status