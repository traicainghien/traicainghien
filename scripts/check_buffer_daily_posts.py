"""Verify today's project Instagram and Threads posts against Buffer's final state."""

import json
from datetime import date
from pathlib import Path
from urllib import request

ROOT = Path(__file__).resolve().parents[1]
TODAY = date.today().strftime("%d/%m")
QUERY = "query ProjectPost($id: PostId!) { post(input: {id: $id}) { id status externalLink } }"


def main():
    token = next(line.split("=", 1)[1].strip().strip("\"'")
                 for line in (ROOT / ".env.local").read_text(encoding="utf-8").splitlines()
                 if line.startswith("BUFFER_API_KEY="))
    for channel in ("instagram", "threads"):
        history = json.loads((ROOT / "scripts" / f"{channel}_history.json").read_text(encoding="utf-8"))
        for post in history.get("posts", []):
            if TODAY not in post.get("slot", ""):
                continue
            post_id = post.get("post_id")
            if not post_id or post_id.startswith("prev_"):
                continue
            body = json.dumps({"query": QUERY, "variables": {"id": post_id}}).encode()
            req = request.Request("https://api.buffer.com", data=body,
                                  headers={"Content-Type": "application/json",
                                           "Authorization": f"Bearer {token}"})
            with request.urlopen(req, timeout=20) as response:
                result = json.load(response)
            data = (result.get("data") or {}).get("post") or {}
            errors = result.get("errors") or []
            print(json.dumps({"channel": channel, "slot": post.get("slot"), "id": post_id,
                              "status": data.get("status"), "external_link": data.get("externalLink"),
                              "query_error_code": ((errors[0].get("extensions") or {}).get("code") if errors else None)},
                             ensure_ascii=False))


if __name__ == "__main__":
    main()
