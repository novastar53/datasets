# Post-2026 Qwen3 contamination-control corpus

This corpus contains six institutional reports first published after 1 January 2026 and downloaded on 18 December 2026. The Qwen3 family was released in April 2025, so these documents post-date the model release by more than nine months. This is a practical contamination control, not proof that no earlier draft or syndicated source entered training data.

The `raw/` directory contains the downloaded PDFs. The `text/` directory contains `pdftotext -layout` extraction, preserving page-oriented layout where possible. The raw PDFs are authoritative; extracted text is a convenience artifact and should be checked for PDF extraction errors before scoring.

## Sources

| File | Publication date | Source |
|---|---|---|
| `sdg_report_2026.pdf` | 2026 | UN Statistics Division, *The Sustainable Development Goals Report 2026* |
| `world_investment_report_2026.pdf` | 2026 | UNCTAD, *World Investment Report 2026* |
| `trade_development_report_2026.pdf` | 2026 | UNCTAD, *Trade and Development Report 2026* |
| `annual_threat_assessment_2026.pdf` | 14 March 2026 | Office of the Director of National Intelligence, *Annual Threat Assessment 2026* |
| `ustr_trade_estimate_2026.pdf` | 2026 | Office of the U.S. Trade Representative, *National Trade Estimate Report 2026* |
| `uscc_annual_report_2026.pdf` | 18 November 2026 | U.S.-China Economic and Security Review Commission, *2026 Annual Report to Congress* |

## Reproduction

```bash
for f in post2026_corpus/raw/*.pdf; do
  pdftotext -layout "$f" "post2026_corpus/text/$(basename "${f%.pdf}").txt"
done
sha256sum post2026_corpus/raw/*.pdf post2026_corpus/text/*.txt
```

