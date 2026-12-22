"""
Publish one rendered carousel to Instagram with the official Instagram API (content publishing).

Needs an Instagram Professional account (Business or Creator) and these environment variables:
    IG_USER_ID        your Instagram professional account ID
    IG_ACCESS_TOKEN   long-lived access token with instagram_business_content_publish permission
    IMAGE_BASE_URL    public https URL of the folder that holds the JPGs (Instagram downloads them from here)
Optional:
    GRAPH_HOST        graph.instagram.com (Instagram Login, default) or graph.facebook.com (Facebook Login)
    API_VERSION       default v27.0

Usage:
    python publish.py out/async-await-in-c            # publish
    python publish.py out/async-await-in-c --dry-run  # show what would be sent, publish nothing
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


def call(method: str, url: str, params: dict) -> dict:
    data = urllib.parse.urlencode(params).encode()
    if method == "GET":
        req = urllib.request.Request(f"{url}?{data.decode()}")
    else:
        req = urllib.request.Request(url, data=data, method="POST")
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")
            if e.code >= 500 and attempt < 3:  # transient Meta errors: back off and retry
                time.sleep(5 * 2 ** attempt)
                continue
            sys.exit(f"Instagram API error {e.code}: {body}")
    sys.exit("Instagram API kept failing; try again later.")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", help="folder made by render.py, e.g. out/async-await-in-c")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    folder = Path(args.folder)
    jpgs = sorted(folder.glob("*.jpg"))
    if not 2 <= len(jpgs) <= 20:
        sys.exit(f"A carousel needs 2-20 JPGs; found {len(jpgs)} in {folder}")
    caption = (folder / "caption.txt").read_text(encoding="utf-8") if (folder / "caption.txt").exists() else ""

    base = os.environ.get("IMAGE_BASE_URL", "").rstrip("/")
    urls = [f"{base}/{urllib.parse.quote(j.name)}" for j in jpgs]

    if args.dry_run:
        print("Would publish a carousel with:")
        for u in urls:
            print("  ", u)
        print("Caption:\n" + caption)
        return

    ig = os.environ["IG_USER_ID"]
    token = os.environ["IG_ACCESS_TOKEN"]
    if not base.startswith("https://"):
        sys.exit("IMAGE_BASE_URL must be a public https URL")
    api = f"https://{os.environ.get('GRAPH_HOST', 'graph.instagram.com')}/{os.environ.get('API_VERSION', 'v27.0')}"

    # 1) one container per slide
    children = []
    for u in urls:
        res = call("POST", f"{api}/{ig}/media", {"image_url": u, "is_carousel_item": "true", "access_token": token})
        children.append(res["id"])
        print("slide container", res["id"])

    # 2) the carousel container
    res = call("POST", f"{api}/{ig}/media", {
        "media_type": "CAROUSEL", "children": ",".join(children), "caption": caption, "access_token": token})
    carousel = res["id"]

    # 3) wait until Instagram has processed it
    for _ in range(30):
        status = call("GET", f"{api}/{carousel}", {"fields": "status_code", "access_token": token}).get("status_code")
        if status == "FINISHED":
            break
        if status in ("ERROR", "EXPIRED"):
            sys.exit(f"Carousel container failed with status {status}")
        time.sleep(5)
    else:
        sys.exit("Timed out waiting for Instagram to process the carousel")

    # 4) publish
    res = call("POST", f"{api}/{ig}/media_publish", {"creation_id": carousel, "access_token": token})
    print("Published! Instagram media id:", res["id"])


if __name__ == "__main__":
    main()
