"""Build private 03D excerpts from verified, locally supplied chapter bodies."""
import argparse
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re

CAP = 300_000
TOKENIZER_SHA = "aeb13307a71acd8fe81861d94ad54ab689df773318809eed3cbe794b4492dae4"


def excerpt(work, folder, freeze):
    chapters = json.loads((folder / "chapters.json").read_text(encoding="utf8"))
    if not chapters or chapters[0]["url"] != work["first_url"]:
        raise ValueError(f"{folder}: incorrect opening")
    data = bytearray()
    used = []
    seen = set()
    for i, row in enumerate(chapters, 1):
        url = row["url"]
        if url in seen or not url.startswith(work["url"] + "/chapter/"):
            raise ValueError(f"{folder}: duplicate or mismatched chapter {i}")
        seen.add(url)
        if not date(2026, 2, 1) <= date.fromisoformat(row["date"]) <= freeze:
            raise ValueError(f"{folder}: date outside selection at {i}")
        raw = (folder / f"{i:03}.txt").read_bytes()
        body = raw.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n").strip("\n")
        if not body.strip():
            raise ValueError(f"{folder}: empty chapter {i}")
        for j, paragraph in enumerate(re.split(r"\n(?:[ \t]*\n)+", body), 1):
            piece = (b"\n\n" if data else b"") + paragraph.encode()
            if len(data) + len(piece) > CAP:
                if len(data) < 297_000:
                    raise ValueError(f"{folder}: short excerpt requires review")
                return bytes(data), used
            if j == 1:
                used.append(dict(url=url, date=row["date"], chapter=i,
                                 source_sha256=sha256(raw).hexdigest()))
            data.extend(piece)
            used[-1]["last_paragraph"] = j
            if len(data) == CAP:
                return bytes(data), used
    raise ValueError(f"{folder}: provide more chapters to establish the cutoff")


def main():
    from tokenizers import Tokenizer

    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("inputs", "output", "tokenizer"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--freeze", type=date.fromisoformat, required=True)
    args = parser.parse_args()
    if sha256(args.tokenizer.read_bytes()).hexdigest() != TOKENIZER_SHA:
        raise ValueError("Unexpected tokenizer.json")
    tokenizer = Tokenizer.from_file(str(args.tokenizer))
    works = json.loads(Path(__file__).with_name("sources.json").read_text(encoding="utf8"))
    docs = {}
    records = []
    for work in works:
        key = work["id"]
        data, chapters = excerpt(work, args.inputs / key, args.freeze)
        ids = tokenizer.encode(data.decode(), add_special_tokens=False).ids
        if tokenizer.decode(ids, skip_special_tokens=False).encode() != data:
            raise ValueError(f"{key}: tokenizer round trip failed")
        docs[key] = data
        records.append(dict(id=key, chapters=chapters, bytes=len(data),
                            sha256=sha256(data).hexdigest(), tokens=len(ids)))
    args.output.mkdir(parents=True, exist_ok=False)
    for key, data in docs.items():
        (args.output / f"{key}.txt").write_bytes(data)
    manifest = dict(freeze=args.freeze.isoformat(), tokenizer_sha256=TOKENIZER_SHA,
                    documents=records)
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n",
                                               encoding="utf8")


if __name__ == "__main__":
    main()
