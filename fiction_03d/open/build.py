"""Recreate the 03D pilot from pinned local PDF and tokenizer files."""
import argparse
import hashlib
import json
from pathlib import Path
import re

import pymupdf
from tokenizers import Tokenizer


def digest(data):
    return hashlib.sha256(data).hexdigest()


def paragraphs(doc, priced):
    current = ""
    chapter = 0
    for i in (range(6, 240) if priced else range(20, 202)):
        page = doc[i]
        opening = priced and re.search(r"^Chapter (\d+)\s*$", page.get_text()[:80], re.M)
        if opening:
            chapter = int(opening[1])
        margin = (36 if i % 2 else 54) if priced else (62 if i % 2 else 51)
        prev = None
        for b in page.get_text("dict")["blocks"]:
            for line in b.get("lines", []):
                x, y = line["bbox"][:2]
                s = " ".join("".join(span["text"] for span in line["spans"]).split())
                if not s or (priced and not (50 < y < 590)) or (not priced and y >= 540):
                    continue
                if opening and y < 280 or (not priced and i == 20 and s in ("AUTOBIOGRAPHICAL NOVEL", "◆")):
                    continue
                new = (x > margin + 9 or opening) if prev is None else y - prev > (17 if priced else 20)
                if new and current:
                    yield current, end, part
                    current = ""
                if current and not current.endswith("-"):
                    current += " "
                current += s
                prev, end, part = y, i + 1, chapter or None
    if current:
        yield current, end, part


def build(pdf, tokenizer, priced):
    expected = ("368fcd91f005756e7d55818815324f5483d83b166578cfc3cb4db40bb579c69a" if priced else
                "ce0437208116c1a7e422159fbe6d768dd9f4989da5a527b43ef906a859b44e65")
    raw = pdf.read_bytes()
    if digest(raw) != expected or digest(tokenizer.read_bytes()) != "aeb13307a71acd8fe81861d94ad54ab689df773318809eed3cbe794b4492dae4":
        raise ValueError("Unexpected source or tokenizer SHA-256")
    data = bytearray()
    count = 0
    with pymupdf.open(stream=raw, filetype="pdf") as doc:
        for p, page, chapter in paragraphs(doc, priced):
            add = (("\n\n" if data else "") + p).encode()
            if len(data) + len(add) > 300_000:
                break
            data.extend(add)
            count += 1
            last, ch = page, chapter
        else:
            raise ValueError("Source exhausted")
    if len(data) < 297_000:
        raise ValueError("Short excerpt")
    tok = Tokenizer.from_file(str(tokenizer))
    ids = tok.encode(data.decode(), add_special_tokens=False).ids
    if tok.decode(ids, skip_special_tokens=False).encode() != data:
        raise ValueError("Token round trip failed")
    return data, dict(source_sha256=expected, last_pdf_page=last, last_chapter=ch,
                      paragraphs=count, bytes=len(data), next_paragraph_with_separator_bytes=len(add),
                      sha256=digest(data), qwen3_tokens=len(ids))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("tokenizer", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--marusic", action="store_true")
    args = parser.parse_args()
    data, metadata = build(args.pdf, args.tokenizer, not args.marusic)
    print(json.dumps(metadata, indent=2))
    args.output.write_bytes(data)
