#!/usr/bin/env python3
"""Deploy vesper-af to Vercel via REST API (no GitHub needed)."""
import os, json, base64, sys

VERCEL_TOKEN = os.environ.get("VERCEL_TOKEN", "")
PROJECT_DIR = r"C:\Users\Administrator\Downloads\Shopee\vesper-af"

def collect_files(root):
    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        for fn in filenames:
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root).replace("\\", "/")
            if "__pycache__" in rel or ".pyc" in rel or rel == "deploy.py":
                continue
            with open(full, "rb") as f:
                data = f.read()
            ext = os.path.splitext(fn)[1]
            if ext in (".py", ".txt", ".json", ".html", ".css", ".js", ".md", ".yml", ".yaml"):
                try:
                    files.append({"file": rel, "data": data.decode("utf-8")})
                except:
                    files.append({"file": rel, "data": base64.b64encode(data).decode(), "encoding": "base64"})
            else:
                files.append({"file": rel, "data": base64.b64encode(data).decode(), "encoding": "base64"})
    return files

def deploy():
    files = collect_files(PROJECT_DIR)
    print(f"Collected {len(files)} files")

    body = {
        "name": "vesper-af",
        "target": "production",
        "files": files,
        "projectSettings": {
            "framework": None,
            "buildCommand": None,
            "outputDirectory": None
        }
    }

    import requests
    r = requests.post(
        "https://api.vercel.com/v13/deployments",
        headers={
            "Authorization": f"Bearer {VERCEL_TOKEN}",
            "Content-Type": "application/json"
        },
        json=body,
        timeout=60
    )

    if r.status_code in (200, 201):
        data = r.json()
        url = data.get("url", "?")
        aliases = data.get("alias", [])
        print(f"\n✅ DEPLOY SUCCESS!")
        print(f"   URL     : https://{url}")
        print(f"   Admin   : https://{url}/")
        print(f"   Aliases : {aliases}")
        return url
    else:
        print(f"\n❌ DEPLOY FAILED ({r.status_code})")
        print(r.text[:2000])
        return None

if __name__ == "__main__":
    deploy()
