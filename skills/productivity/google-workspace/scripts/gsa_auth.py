#!/usr/bin/env python3
"""GSA (Service Account) authentication for Google Workspace APIs.
Handles JWT-based auth using Google Service Account key - for cron job contexts.
"""

import argparse
import json
import time
import base64
import urllib.request
import urllib.parse
from pathlib import Path

GSA_KEY_PATH = Path.home() / ".openclaw" / "google-service-account.json"
TOKEN_CACHE = Path.home() / ".hermes" / "gsa_token_cache.json"

def load_gsa_key():
    if not GSA_KEY_PATH.exists():
        raise FileNotFoundError(f"GSA key not found at {GSA_KEY_PATH}")
    with open(GSA_KEY_PATH) as f:
        return json.load(f)

def get_access_token():
    token = get_cached_token()
    if token:
        return token
    
    from cryptography.hazmat.primitives import hashes, serialization, asymmetric
    sa = load_gsa_key()
    private_key = serialization.load_pem_private_key(sa["private_key"].encode(), password=None)
    
    now = int(time.time())
    header_b64 = base64.urlsafe_b64encode(json.dumps({"alg": "RS256", "typ": "JWT"}).encode()).decode().rstrip("=")
    claim_b64 = base64.urlsafe_b64encode(json.dumps({
        "iss": sa["client_email"],
        "scope": "https://www.googleapis.com/auth/spreadsheets https://www.googleapis.com/auth/drive.readonly",
        "aud": "https://oauth2.googleapis.com/token",
        "exp": now + 3600, "iat": now
    }).encode()).decode().rstrip("=")
    
    payload = f"{header_b64}.{claim_b64}"
    signature = base64.urlsafe_b64encode(
        private_key.sign(payload.encode(), asymmetric.padding.PKCS1v15(), hashes.SHA256())
    ).decode().rstrip("=")
    
    jwt = f"{payload}.{signature}"
    req = urllib.request.Request(
        "https://oauth2.googleapis.com/token",
        data=urllib.parse.urlencode({"grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer", "assertion": jwt}).encode(),
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    resp = json.loads(urllib.request.urlopen(req, timeout=30).read())
    token = resp["access_token"]
    save_cached_token(token, resp.get("expires_in", 3600))
    return token

def get_cached_token():
    if not TOKEN_CACHE.exists():
        return None
    with open(TOKEN_CACHE) as f:
        cached = json.load(f)
    if time.time() < cached["expires_at"] - 60:
        return cached["access_token"]
    return None

def save_cached_token(token, expires_in):
    TOKEN_CACHE.parent.mkdir(parents=True, exist_ok=True)
    with open(TOKEN_CACHE, "w") as f:
        json.dump({"access_token": token, "expires_at": time.time() + expires_in}, f)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="GSA auth for Google Workspace")
    sub = parser.add_subparsers(dest="cmd")
    
    p_token = sub.add_parser("get-token", help="Get access token")
    p_sheets = sub.add_parser("sheets-get", help="Get sheet data")
    p_sheets.add_argument("sheet_id")
    p_sheets.add_argument("range", nargs="?", default="Sheet1!A1:Z100")
    
    args = parser.parse_args()
    
    if args.cmd == "get-token":
        print(get_access_token())
    elif args.cmd == "sheets-get":
        token = get_access_token()
        req = urllib.request.Request(
            f"https://sheets.googleapis.com/v4/spreadsheets/{args.sheet_id}/values/{args.range}",
            headers={"Authorization": f"Bearer {token}"}
        )
        print(json.dumps(json.loads(urllib.request.urlopen(req, timeout=30).read()), indent=2))
    else:
        parser.print_help()