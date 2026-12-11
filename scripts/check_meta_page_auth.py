"""Read-only status of the project's Meta credentials; never print a token."""

from __future__ import annotations

import json
from pathlib import Path
from urllib import parse, request, error


ROOT = Path(__file__).resolve().parents[1]
PAGES = {
    "trai_cai_nghien": "1232949796570940",
    "tram_tich_cuc": "1510006125521990",
}
KEYS = ("FB_PAGE_ACCESS_TOKEN", "FB_PAGE_TOKEN", "FB_USER_TOKEN")


def read_env():
    values = {}
    for line in (ROOT / ".env.local").read_text(encoding="utf-8").splitlines():
        if "=" not in line or line.lstrip().startswith("#"):
            continue
        key, value = line.split("=", 1)
        if key in KEYS:
            values[key] = value.strip().strip("\"'")
    return values


def graph(path: str, token: str, fields: str):
    params = parse.urlencode({"fields": fields, "access_token": token})
    req = request.Request(f"https://graph.facebook.com/v20.0/{path}?{params}")
    try:
        with request.urlopen(req, timeout=15) as response:
            return {"http": response.status, "data": json.load(response)}
    except error.HTTPError as exc:
        try:
            body = json.load(exc)
        except (ValueError, OSError):
            body = {}
        api_error = body.get("error") or {}
        return {"http": exc.code, "code": api_error.get("code"),
                "subcode": api_error.get("error_subcode")}
    except (OSError, ValueError) as exc:
        return {"error": type(exc).__name__}


def check():
    values = read_env()
    for key in KEYS:
        token = values.get(key, "")
        if not token:
            print(json.dumps({"key": key, "configured": False}))
            continue
        identity = graph("me", token, "id")
        summary = {"key": key, "configured": True,
                   "token_valid": identity.get("http") == 200,
                   "http": identity.get("http"), "code": identity.get("code"),
                   "subcode": identity.get("subcode")}
        print(json.dumps(summary))
        for label, page_id in PAGES.items():
            result = graph(page_id, token, "id,name,can_post")
            data = result.get("data") or {}
            print(json.dumps({"key": key, "page": label,
                              "can_read": result.get("http") == 200,
                              "can_post": data.get("can_post"),
                              "http": result.get("http"), "code": result.get("code"),
                              "subcode": result.get("subcode")}))
        if key == "FB_USER_TOKEN" and identity.get("http") == 200:
            accounts = graph("me/accounts", token, "id,access_token,tasks")
            listed = (accounts.get("data") or {}).get("data") or []
            for label, page_id in PAGES.items():
                match = next((page for page in listed if page.get("id") == page_id), {})
                page_token = match.get("access_token") or ""
                page_check = graph(page_id, page_token, "id,name,can_post") if page_token else {}
                print(json.dumps({"key": key, "page": label,
                                  "listed_in_accounts": bool(match),
                                  "account_has_page_token": bool(match.get("access_token")),
                                  "derived_token_http": page_check.get("http"),
                                  "derived_token_can_post": (page_check.get("data") or {}).get("can_post"),
                                  "accounts_http": accounts.get("http"),
                                  "accounts_code": accounts.get("code")}))
            for label, page_id in PAGES.items():
                result = graph(page_id, token, "id,access_token,tasks")
                data = result.get("data") or {}
                print(json.dumps({"key": key, "page": label,
                                  "can_derive_page_token": bool(data.get("access_token")),
                                  "http": result.get("http"), "code": result.get("code")}))


if __name__ == "__main__":
    check()
