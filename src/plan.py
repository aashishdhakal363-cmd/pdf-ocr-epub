import json
import os
import sys

import fitz

pdf, size = sys.argv[1], int(sys.argv[2])
total = len(fitz.open(pdf))
chunks = [
    {"i": k, "start": s, "end": min(s + size, total)}
    for k, s in enumerate(range(0, total, size))
]
if len(chunks) > 250:
    sys.exit("Too many chunks (GitHub limit is 256). Increase chunk_pages.")

matrix = json.dumps({"include": chunks})
print(f"Total {total} pages, {len(chunks)} chunks")
with open(os.environ["GITHUB_OUTPUT"], "a") as f:
    f.write(f"matrix={matrix}\n")
