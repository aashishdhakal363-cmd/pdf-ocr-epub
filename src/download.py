import os
import shutil
import sys

import requests

src, out = sys.argv[1], sys.argv[2]

if src.startswith("http"):
    if "drive.google.com" in src or "docs.google.com" in src:
        import gdown

        gdown.download(url=src, output=out, fuzzy=True, quiet=True)
    else:
        with requests.get(src, stream=True, timeout=120) as r:
            r.raise_for_status()
            with open(out, "wb") as f:
                for chunk in r.iter_content(1 << 20):
                    f.write(chunk)
else:
    shutil.copy(src, out)

if not os.path.exists(out) or os.path.getsize(out) == 0:
    sys.exit("PDF download failed. Check that the link is public.")
print("PDF ready:", os.path.getsize(out) // 1024, "KB")
