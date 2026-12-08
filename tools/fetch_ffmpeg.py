"""Download imageio-ffmpeg wheel and extract the bundled ffmpeg binary."""

import json
import urllib.request
import zipfile
from pathlib import Path

root = Path(r"C:\Users\27670\Desktop\运动\zeppos")
dl = root / "tools" / ".deps_dl"
deps = root / "tools" / ".deps"
dl.mkdir(parents=True, exist_ok=True)
deps.mkdir(parents=True, exist_ok=True)

meta = json.loads(urllib.request.urlopen(
    urllib.request.Request("https://pypi.org/pypi/imageio-ffmpeg/json", headers={"User-Agent": "dsh"}),
    timeout=30,
).read().decode())

version = meta["info"]["version"]
print("latest", version)
url = None
for f in meta["releases"][version]:
    name = f["filename"]
    if name.endswith(".whl") and ("win_amd64" in name or "win_arm64" in name):
        url = f["url"]
        print("wheel", name)
        break
if not url:
    raise SystemExit("no windows wheel found")

whl = dl / url.split("/")[-1]
if not whl.exists():
    urllib.request.urlretrieve(url, whl)
print("downloaded", whl, f"{whl.stat().st_size/1024/1024:.1f} MB")

with zipfile.ZipFile(whl) as z:
    z.extractall(deps)

cands = list(deps.rglob("ffmpeg-win-*.exe")) + list(deps.rglob("ffmpeg*.exe"))
print("ffmpeg candidates:", [str(c) for c in cands[:5]])
