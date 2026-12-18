import io
import os
import sys
import time

import fitz
import pytesseract
from PIL import Image

pdf, start, end, outdir, engine, lang = (
    sys.argv[1],
    int(sys.argv[2]),
    int(sys.argv[3]),
    sys.argv[4],
    sys.argv[5],
    sys.argv[6],
)
os.makedirs(outdir, exist_ok=True)

PROMPT = (
    "यो स्क्यान गरिएको पेजमा भएको सबै पाठ हुबहु लेख। नेपाली (देवनागरी) र अङ्ग्रेजी दुवै राख्नू। "
    "अनुच्छेदबीच एउटा खाली लाइन राख्नू। शीर्षक भए त्यसअघि '# ' राख्नू। "
    "आफ्नो तर्फबाट कुनै टिप्पणी, व्याख्या वा अनुवाद नथप्नू। पेजमा पाठ छैन भने केही नलेख्नू।"
)

client = None
if engine == "gemini" and os.environ.get("GEMINI_API_KEY"):
    from google import genai

    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")


def ocr_tesseract(img):
    return pytesseract.image_to_string(img, lang=lang)


def ocr_gemini(img):
    from google.genai import types

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    last = None
    for attempt in range(5):
        try:
            r = client.models.generate_content(
                model=MODEL,
                contents=[
                    types.Part.from_bytes(data=buf.getvalue(), mime_type="image/png"),
                    PROMPT,
                ],
            )
            return (r.text or "").strip()
        except Exception as e:
            last = e
            time.sleep(10 * (attempt + 1))
    raise RuntimeError(f"Gemini failed: {last}")


doc = fitz.open(pdf)
for n in range(start, min(end, len(doc))):
    path = os.path.join(outdir, f"p{n + 1:06d}.txt")
    if os.path.exists(path):
        continue
    pix = doc[n].get_pixmap(dpi=200)
    img = Image.open(io.BytesIO(pix.tobytes("png")))
    try:
        text = ocr_gemini(img) if client else ocr_tesseract(img)
        if client:
            time.sleep(4)
    except Exception as e:
        print(f"Page {n + 1}: Gemini failed, using Tesseract ({e})", file=sys.stderr)
        text = ocr_tesseract(img)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Page {n + 1} done")
