# A2 learnings

- **Living datasets need a frozen comparison.** Epoch's CSV changes daily. Reproducing a 2024 estimate therefore needs the date cut-off of the original analysis, and even then the revised data differ. Committing the exact file with its sha256 makes the atlas's own numbers reproducible, even though the 2024 numbers can only be approximated.
- **The result depends on the selection.** Restricting to "frontier" models raises the growth rate noticeably. Any growth rate quoted without its selection rule is underspecified.
- **Use the source's own definition before comparing.** The first frontier variant used the CSV's `Frontier model` flag and was described as "consistent with Epoch's finding", although it lies outside Epoch's published frontier interval. Epoch defines the frontier as the running top ten by training compute (its Table A8). Implemented that way and cut at the blog's date (post hoc), the estimate falls inside the published interval.
- **Read published values from the verified entry.** The published growth rates were first typed into the analysis code. They are now read from `sevilla2024compute.yaml`, whose values are verified against the source.
