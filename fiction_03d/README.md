# Experiment 03D — Fiction openings

**Pending source copies.** This directory contains the selection and offline preparation code. No chapter text or final measurements are included. [Source records](sources.json) identify the five openings.

## Selection rule

1. Confirm the selected chapters first appeared on or after 2026-02-01 and before the dataset freeze. Check earlier publication elsewhere, including author posts and prior editions. Exclude reposts, declared AI-generated prose, and works with extensive status tables or other structured material. Resolve uncertain cases before scoring.
2. Use permitted copies in original chapter order. Start at the first narrative paragraph of the linked chapter. Keep dialogue, scene breaks, in-story interludes and punctuation. Omit titles, author notes, comments, navigation, ads and other site material. Use UTF-8 without BOM, LF line endings and one blank line between paragraphs and chapters. Do not rewrite the prose.
3. For each work keep the longest continuous prefix of complete paragraphs up to 300,000 bytes, counting separators and no trailing newline. Require at least 297,000 bytes or flag for review. Never pad, repeat, skip ahead or concatenate authors. Freeze the chapter URLs, publication dates, final paragraph index, byte count, SHA-256 and Qwen token count before any model comparisons. Publish metadata only unless redistribution is permitted.
4. Use the same frozen bytes across checkpoints. Report the unweighted mean of the five document bpb scores as the equal-author result and pooled bits divided by pooled bytes for comparison with 03C. Use 32,768-target non-overlapping blocks, keep tails and reset at document boundaries. For the separate 131,072-token YaRN comparison report actual maximum block length. A full-length test requires a separate longer contiguous sample if none reaches that token count.

This is a speculative-fiction sample from a single platform. It does not represent all English fiction. Royal Road estimates 275 words per page (https://www.royalroad.com/support/knowledgebase/83). Page counts are screening estimates only.


## Build locally

Use authorized UTF-8 plain-text copies. For each work, put one file per chapter in an input directory outside this checkout, e.g. `inputs/153387/001.txt`. Supply only the story body with paragraphs separated by blank lines. Keep meaningful internal line breaks. Remove site material and headings before running. Verify chronological order, original publication, authorship disclosures and prose suitability manually.

Add `chapters.json` inside each work directory with an ordered list like the following. Replace placeholders with verified first-publication dates and actual URLs. File numbering starts at 001 in list order.

```json
[{"url":"https://www.royalroad.com/fiction/153387/the-name-we-carve/chapter/3062978/chapter-1-into-the-mist","date":"YYYY-MM-DD"}]
```

Run from this directory with Python 3.10+ and the Phase C tokenizers dependency. Use the tokenizer.json from Qwen/Qwen3-32B revision 9216db5781bf21249d130ec9da846c4624c16137. The script checks its SHA-256. Use a fresh output path.

```sh
python3 build.py ../../inputs ../../private-output /path/to/tokenizer.json --freeze 2026-12-18
```

Keep both directories outside the public repository (adjust example paths accordingly). Provide enough chapters to reach the cutoff and at least one further paragraph when below the cap. The builder validates every work before writing, using 1-based chapter and paragraph indices. Compare token IDs with the actual model loader before scoring. Retain the manifest with the experiment and keep the excerpts private unless authorized to distribute them.
