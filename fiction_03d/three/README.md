# Experiment 03D — Three novel openings

Use only the three .txt files here. The identical Priced In excerpt in the [pilot](../open/) is included here for convenience. Count it once. The sample contains adult material, including graphic violence and explicit sexual content.

| Text | Author | Chapters | UTF-8 bytes | Qwen3 tokens | License |
|---|---|---:|---:|---:|---|
| [Priced In](priced-in.txt) | Lorenzo Hagerty | 1–18 | 299,991 | 71,610 | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [Escape to Normalcy](escape-to-normalcy.txt) | Victor Fott | 1–16 | 299,953 | 64,136 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) |
| [Void Jumper](void-jumper.txt) | Jack Elias Oscar | 1–11 | 299,753 | 70,179 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| Total | | | 899,697 | 205,925 | |

Each excerpt starts at the opening of chapter 1 and ends partway through the last listed chapter. Keep the longest prefix of whole paragraphs up to 300,000 bytes. Use LF with one blank line between paragraphs and no trailing newline. Exclude front matter, headings, author notes, footnotes outside the narrative and promotion. Preserve narrative repetition. The [manifest](manifest.json) records hashes, stopping points and the size of the next paragraph including its separator.

## Sources and limits

- Lorenzo Hagerty, [Priced In](https://archive.org/details/priced-in-free-pdf), first edition 2026-12-14. CC0 on pages ii and iv. See the [PDF extraction notes](../open/README.md) for layout heuristics.
- Victor Fott, [Escape to Normalcy (SCP)](https://www.royalroad.com/fiction/191240/escape-to-normalcy-scp), based on the [SCP Foundation](https://scp-wiki.wikidot.com/) by its contributing authors. Fott releases the derivative story under CC BY-SA 3.0. This excerpt uses the author's SpaceBattles posts dated 2026-09-18 through 2026-09-30 and retains the same license. The shared setting may expose familiar names and lore.
- Jack Elias Oscar, [Void Jumper](https://playstail.itch.io/void-jumper), EPUB released 2026-03-03. The author declares no generative AI use. The copyright line spans 2024–2026. Earlier availability remains unresolved.

These dates document the sampled editions. They cannot establish absence from training data or independent human authorship. Report per-book scores and flag Void Jumper separately in any analysis of memorization. Two of the three books are speculative fiction. The three-author mean is exploratory.

## Rebuild

Use Python 3.12, lxml 6.1.1 and tokenizers 0.22.2. Begin in this directory. Use the regular Void Jumper EPUB from the author link above and the [pinned tokenizer](https://huggingface.co/Qwen/Qwen3-32B/resolve/9216db5781bf21249d130ec9da846c4624c16137/tokenizer.json). The script reads the existing pilot for Priced In. To recreate that input from scratch, follow the pilot instructions.

```sh
set -eu
d=$(mktemp -d)
url=https://forums.spacebattles.com/threads/escape-to-normalcy-scp.1335032/reader/
curl -fsSL "$url" -o "$d/first.html"
curl -fsSL "${url}page-2" -o "$d/second.html"
python3 build.py "Void Jumper.epub" "$d/first.html" "$d/second.html" tokenizer.json "$d/out"
for name in priced-in.txt escape-to-normalcy.txt void-jumper.txt manifest.json
do
    cmp "$name" "$d/out/$name"
done
```

Live posts may change. Use the committed bytes for scoring. Token counts exclude special tokens. Reset context per novel and use non-overlapping blocks at each checkpoint's maximum supported context, including the final partial block. Report the arithmetic mean of three per-novel bits-per-byte scores and the pooled bit count divided by 899,697.
