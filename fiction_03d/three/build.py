"""Rebuild the three novel excerpts from local inputs. See README.md."""
import hashlib
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

from lxml import html
from tokenizers import Tokenizer

HERE = Path(__file__).resolve().parent


def sha(data):
    return hashlib.sha256(data).hexdigest()


def jumper(epub):
    if sha(epub.read_bytes()) != "1c5e0e5b2f91b8bb5fde4e3b680e34e7ab34ce87c04491522cb59607b0e769a8":
        raise ValueError("Unexpected EPUB")
    with zipfile.ZipFile(epub) as z:
        for n in range(1, 21):
            name = f"OEBPS/sections/section{n+2:04}.xhtml"
            root = ET.fromstring(z.read(name))
            pars = ["".join(e.itertext()).strip() for e in root.iter() if e.tag.endswith("}p")]
            pars = [p for p in pars if p]
            if not pars[0].startswith(f"Chapter {n} -"):
                raise ValueError(name)
            yield {"chapter": n, "section": name}, pars[1:]


def escape(files):
    n = 0
    for path in files:
        tree = html.parse(str(path), html.HTMLParser(encoding="utf-8"))
        for a in tree.xpath("//article[@data-content]"):
            n += 1
            if a.get("data-author") != "Victor Fott":
                raise ValueError("Unexpected post")
            post = a.get("data-content")
            date = a.xpath(".//time/@datetime")[0][:10]
            body = a.xpath('.//div[@class="bbWrapper"]')[0].text_content()
            text = body.split("Author's note:", 1)[0].strip()
            if n in (1, 7):
                text, notes = re.split(r"\n_{10,}(?:\s*\n|$)", text, maxsplit=1)
                if n == 7 and not notes.strip().startswith("1 —"):
                    raise ValueError(post)
            pars = [p.strip() for p in text.splitlines() if p.strip()]
            yield {"chapter": n, "posted": date, "post": post}, pars


def prefix(chapters):
    data = bytearray()
    parts = []
    for info, pars in chapters:
        for i, p in enumerate(pars, 1):
            extra = (("\n\n" if data else "") + p).encode()
            if len(data) + len(extra) > 300_000:
                return bytes(data), dict(parts=parts, next_paragraph_with_separator_bytes=len(extra))
            if i == 1:
                parts.append(info)
            info["included_paragraphs"] = i
            data.extend(extra)
    raise ValueError("Source too short")


def main(epub, first, second, tokenizer, out):
    if sha(tokenizer.read_bytes()) != "aeb13307a71acd8fe81861d94ad54ab689df773318809eed3cbe794b4492dae4":
        raise ValueError("Unexpected tokenizer")
    tok = Tokenizer.from_file(str(tokenizer))
    pilot = HERE.parent / "open"
    priced = (pilot / "priced-in.txt").read_bytes()
    meta = json.loads((pilot / "priced-in.json").read_text())
    if sha(priced) != meta["sha256"]:
        raise ValueError("Pilot changed")
    works = {
        "priced-in": (priced, meta),
        "escape-to-normalcy": prefix(escape([first, second])),
        "void-jumper": prefix(jumper(epub)),
    }
    manifest = {}
    out.mkdir(parents=True, exist_ok=True)
    for title, (data, info) in works.items():
        text = data.decode()
        ids = tok.encode(text, add_special_tokens=False).ids
        if not (297_000 <= len(data) <= 300_000 < len(data)+info["next_paragraph_with_separator_bytes"]):
            raise ValueError(title)
        if tok.decode(ids, skip_special_tokens=False) != text or text.strip() != text:
            raise ValueError(title)
        if re.search(r"\r|\n{3}|\ufffd|\ufeff|Patreon|Author's note:", text):
            raise ValueError(title)
        info.update(bytes=len(data), sha256=sha(data), paragraphs=text.count("\n\n")+1,
                    qwen3_tokens=len(ids))
        manifest[title] = info
        (out / (title + ".txt")).write_bytes(data)
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
