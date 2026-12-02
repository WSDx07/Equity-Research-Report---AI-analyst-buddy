# Macy's verifier source review

Analysis date: December 2, 2026. Original verifier: 19 correct, 13 unsupported, 2 wrong. Original marks are retained in the saved verifier JSON. The following is a manual review, not a rerun of the verifier.

| Original report line / mark | Review and action | Saved evidence |
| --- | --- | --- |
| 7 / unsupported: 665 | Supported. The 10-K says the company operates 665 stores. The verifier lacked the full source line. | M_10-K_0001628280-26-021721.txt, line 146, Item 1 Business. |
| 14 / wrong: 1.2% and 1.6% | The amounts are management's full-year 2026 comparable-sales guidance. The original truncated quote did not match the cited line. Corrected the reviewed copy to cite the complete relevant statement on line 20. These are estimates, not achieved results. | M_EX-99.1_0001628280-26-076604.txt, lines 20, 49-65, 2026 Guidance. |
| 70 / unsupported: 130 basis points and 42.5% | Supported for Q3 2026 versus Q3 2025. The full source line states both figures. | Same release, lines 22 and 35, Third Quarter Results. |
| 71 / unsupported: $0.06 and $(0.06) | Supported for Q3 2026. GAAP EPS is positive $0.06; adjusted diluted EPS is negative $0.06. Adjusted EPS is a non-GAAP measure. | Same release, lines 22 and 37, Third Quarter Results. |
| 101 / unsupported: 2026 | This is a year identifying the capital-expenditure estimate, rather than a stand-alone numeric result. The broad absence claim only concerns excerpts; it is not proof that no further targets exist in all filings. | Original report line 101; release line 50, Guidance. |
| 109 / unsupported: 2, 4, 5, 8, 11, 13, 17 | These seven numbers identify research claims flagged by an automatic audit. They are identifiers, not company financial claims. Their underlying quote-mismatch issues remain unresolved and must not be treated as cleared. | Original report line 109 and insight_review_final.json. |

Additional correction: the report described the quarter as ending in early December. The 10-Q says October 31, 2026 (line 14). The earnings release reports total debt of $2.4 billion at the end of Q3 2026 (line 42), so claims that the filing lacks debt disclosure are too broad; the original XBRL extraction's missing field is a separate limitation.

The user verified in LSEG the regular-session close of $20.97 per share for December 2, 2026. This is the first post-filing close, not the pre-release close. The value is verified in LSEG by the user; a reader export and independent exchange comparison are not available. Do not use it as the pre-release price for the live view.
