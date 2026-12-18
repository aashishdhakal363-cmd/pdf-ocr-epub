import glob
import html
import os
import re
import sys

from ebooklib import epub

pages_dir, out, title = sys.argv[1], sys.argv[2], sys.argv[3]
per = int(sys.argv[4]) if len(sys.argv) > 4 else 20

files = sorted(glob.glob(os.path.join(pages_dir, "p*.txt")))
if not files:
    sys.exit("No pages found.")

CSS = "body{font-family:serif;line-height:1.7} h2{margin:1.2em 0 .6em} p{margin:.6em 0}"


def to_html(text):
    out_html = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = [l.strip() for l in block.strip().split("\n") if l.strip()]
        if not lines:
            continue
        if lines[0].startswith("# "):
            out_html.append(f"<h2>{html.escape(lines[0][2:].strip())}</h2>")
            lines = lines[1:]
        if lines:
            out_html.append("<p>" + html.escape(" ".join(lines)) + "</p>")
    return "\n".join(out_html)


book = epub.EpubBook()
book.set_identifier(f"ocr-{abs(hash(title))}")
book.set_title(title)
book.set_language("ne")
css = epub.EpubItem(uid="css", file_name="style.css", media_type="text/css", content=CSS)
book.add_item(css)

chapters = []
for idx in range(0, len(files), per):
    group = files[idx : idx + per]
    body = "\n".join(
        to_html(open(f, encoding="utf-8").read()) for f in group
    ).strip() or "<p></p>"
    num = idx // per + 1
    ch = epub.EpubHtml(title=f"भाग {num}", file_name=f"ch{num:03d}.xhtml", lang="ne")
    ch.content = f"<h1>भाग {num}</h1>\n{body}"
    ch.add_item(css)
    book.add_item(ch)
    chapters.append(ch)

book.toc = chapters
book.add_item(epub.EpubNcx())
book.add_item(epub.EpubNav())
book.spine = ["nav", *chapters]
epub.write_epub(out, book)
print("EPUB ready:", out, f"({len(files)} pages)")
