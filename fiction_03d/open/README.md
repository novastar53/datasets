# Experiment 03D — Narrative prose pilot

One public excerpt and one locally reproducible candidate as of 2026-12-18. The five-author sample is incomplete. Keep pilot scores separate from the planned comparison. The [original selection](../sources.json) remains a separate proposal.

| Work | Edition evidence | UTF-8 bytes | Qwen3 tokens | Availability |
|---|---|---:|---:|---|
| [Priced In](https://archive.org/details/priced-in-free-pdf), Lorenzo Hagerty | First edition dated 2026-12-14 on page iv | 299,991 | 71,610 | [Text](priced-in.txt) · [Measurements](priced-in.json) |
| [My Metaphysics of Love and Longing](https://doi.org/10.5281/zenodo.22903008), Bartul Marušić | English version deposited 2026-09-22, Croatian original dated 2026 | 299,924 | 69,317 | Local build only · [Measurements](marusic.json) |

Hagerty dedicates the book to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) on pages ii and iv. The excerpt runs from chapter 1 into chapter 18. It includes short in-story messages and market quotes.

Zenodo lists [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for Marušić's work. Its autobiographical novel opens with quoted song lyrics whose separate reuse rights are unclear. Keep the text local. The extraction starts on printed page 20 and ends before the poem and essays. Some Croatian characters appear corrupted in the PDF text layer. Review those characters, translation provenance and original publication timing before inclusion.

Edition dates reduce the risk of training exposure. They cannot rule out earlier drafts or reused passages. Neither source has been independently verified as entirely human-written. Both need provenance review before freezing the benchmark.

## Reproduce and check

Run in this directory with Python 3.12 and a fresh environment. Use a temporary directory for source files and locally generated texts.

```sh
set -eu
python3 -m pip install pymupdf==1.26.6 tokenizers==0.22.2
d=$(mktemp -d)
curl -fLsS https://huggingface.co/Qwen/Qwen3-32B/resolve/9216db5781bf21249d130ec9da846c4624c16137/tokenizer.json -o "$d/tokenizer.json"
curl -fLsS https://archive.org/download/priced-in-free-pdf/PRICED-IN-free-PDF.pdf -o "$d/priced.pdf"
python3 build.py "$d/priced.pdf" "$d/tokenizer.json" "$d/priced.txt" > "$d/priced.json"
cmp priced-in.json "$d/priced.json"
cmp priced-in.txt "$d/priced.txt"
curl -fLsS https://zenodo.org/api/records/22903008/files/Book_Bartul_Marusic_Metaph.pdf/content -o "$d/marusic.pdf"
python3 build.py --marusic "$d/marusic.pdf" "$d/tokenizer.json" "$d/marusic.txt" > "$d/marusic.json"
cmp marusic.json "$d/marusic.json"
```

The builder checks PDF and tokenizer hashes. It removes front matter, running headers, page numbers and chapter headings, collapses horizontal whitespace and joins wrapped lines. Vertical spacing and indentation determine paragraph boundaries, including across pages. These layout heuristics can misclassify breaks. Each output is a continuous prefix ending at the last inferred complete paragraph within 300,000 bytes, separated by two LF characters without a final newline. No padding or repetition. Page numbers in JSON are one-based PDF positions.

Token counts exclude special tokens. The builder checks byte-exact decoding. For evaluation, verify token IDs against the model loader, reset context between works and use each model's maximum supported non-overlapping blocks with a final partial block.
