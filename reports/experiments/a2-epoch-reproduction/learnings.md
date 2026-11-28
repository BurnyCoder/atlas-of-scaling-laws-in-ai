# A2 learnings

- **Living datasets need a frozen comparison.** Epoch's CSV changes daily. Reproducing a 2024 estimate therefore needs the date cut-off of the original analysis, and even then the revised data differ. Committing the exact file with its sha256 makes the atlas's own numbers reproducible, even though the 2024 numbers can only be approximated.
- **The result depends on the selection.** Restricting to "frontier" models raises the growth rate noticeably. Any growth rate quoted without its selection rule is underspecified.
