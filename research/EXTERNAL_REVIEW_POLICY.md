# Manual mathematical review

ChatGPT or a human reviewer may review submissions directly using repository access, without a paid scoring API. Record the exact theorem, assumptions, original attribution, pinned source revision, proof steps checked, unresolved gaps, and verification receipts. Distinguish source screening, proof audit, formal checking and independent verification. Never claim a check was executed without its receipt.

## Review record

- reviewer: actual reviewer identity or model label
- significanceScore: 0–100, separate from the leaderboard score
- proofStatus: unreviewed, source-screened, audit-incomplete, gap-found, or independently-verified
- verificationReceipts: links to independent proof reviews or reproducible formal checks, including assumptions and tool versions
- limitations: explicit outstanding issues

Set externalReviewRequired: true on new external claims. Use the existing manual-score option for the ordinary registry rubric (not significance). External claims remain needs-review until independent verification receipts are recorded. A score alone is insufficient. Existing historical rankings are not changed. Related corollaries must cite their parent result and avoid double-counting novelty. Do not promote via direct JSON edits to bypass the gate.

The reviewer may edit review records through a GitHub draft PR. Run the existing scorer locally with --manual-score and no --llm, then regenerate exports and run regression tests before publication. This policy does not disable existing workflows or establish independent verification merely by adding a receipt URL.
