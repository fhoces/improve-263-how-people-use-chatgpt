# Choices made in the build (row 263, "How People Use ChatGPT")

## Action 4: the A.1 prompt (2026-12-09)
- Typed from the rendered PDF page 43 (Appendix A.1, Work/Non Work). Lines the PDF wraps with an arrow sign are joined with one space.
- The two answer lines are indented on the page; the file keeps an indent of three spaces, read off the page by eye (the exact whitespace cannot be recovered from a PDF).
- Checks: the file holds "(1) likely part of work", "(0) likely not part of work" and "the only acceptable responses are 1 and 0" (one hit each).
- Compared with the short version in the body (PAPER lines 525 to 528): same question sentence and same answer lines. The body writes "e.g.," with a comma and curly quotes; the appendix writes "e.g." with straight quotes. The file follows the appendix, which the paper calls the full prompt (footnote 21).

## Action 5: the weights (adviser's answer, 2026-12-09)
Default reading proposed by the plan, of PAPER lines 347 to 348 and 544: for day d, weight of each sampled message = (exact total messages on day d) / (sampled messages on day d), so that the weighted count of each day equals its exact total; the non-work count of day d = total of day d times the share of sampled messages of day d labelled 0. Supported by the Table 1 note (PAPER line 152).

Adviser's answer (the coordinating agent, Opus, 2026-12-09): confirmed, one reading, not Stop 3. Lines 347 to 348 ("adjust our sampling weights to maintain a fixed ratio with aggregate messages sent") and line 544 ("reweighted to reflect total message volumes on a given day") both describe weights that make each day's weighted count equal its exact total.

- The paper gives no formula. The weights below are our reading.
- Default (switch value `day_total`): equal weights within a day, weight = day total / sampled messages that day. Non-work count of day d = total of day d times that day's share labelled 0.
- Within-day refinement, ours, not in the paper: if the labelled sample has a `sampling_rate` column, each message is weighted by 1 / rate within its day, then the weights are rescaled so the day sums to its exact total. When the rate is constant within a day this gives the same table as the default.
- Third switch value (`equal`): equal weights across all days (pooled unweighted share over the window).

## Action 8: the sample window
- Default: 15 May 2024 to 26 June 2025 (footnote 14, PAPER line 320; Figure 6 note, PAPER line 544). Accepted by the adviser.
- Parameter: the body says "May 2024 to July 2025" (PAPER line 340); the end date can be set to 31 July 2025. The size is printed as "approximately one million" (PAPER line 305) and "approximately 1.1 million" (PAPER line 338).

## Actions 6 to 9: other choices in the code (ours; the paper does not say)
- Request layout (build_request.py, --layout): default the prompt as a system message followed by the context and the target as chat messages; alternative, one text transcript after the prompt.
- Truncation applies to every message in the request, the target included ("each message", PAPER line 388).
- Context counts messages of either role, up to 10 before the target.
- An answer other than "1" or "0" (after stripping white space) is a missing label; missing labels are dropped from the daily share (table1.py reports how many labelled messages were used).
- Counts in Table 1 are 7-day means of daily counts; the default share is the ratio of those means, so printed shares agree with printed counts.
- With --weights equal, the share is pooled over the window's messages and applied to the mean daily total.
