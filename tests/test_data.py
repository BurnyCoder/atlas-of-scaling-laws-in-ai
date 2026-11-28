"""Gate tests on the real curated data (offline; run in CI).

Global context: these tests fail the build if any source file is invalid, breaks the curation
policy, or contains a quote/constant/tabulated point without a passing verdict for its *current*
content in results/verification.json (protocol §5). They make `atlas verify` mandatory before merge.
"""

from atlas.load import ROOT, load_all
from atlas.verify import freshness_errors, load_verdicts


def test_all_sources_validate():
    atlas = load_all()
    assert atlas.sources, "no sources found"


def test_every_item_has_a_fresh_passing_verdict():
    atlas = load_all()
    verdicts = load_verdicts(ROOT / "results" / "verification.json")
    errors = freshness_errors(atlas.sources, verdicts)
    assert errors == [], "\n".join(errors)


def test_no_metadata_problems_recorded():
    import json

    data = json.loads((ROOT / "results" / "verification.json").read_text(encoding="utf-8"))
    assert data["metadata_problems"] == [], data["metadata_problems"]


def test_dataset_files_match_recorded_sha256():
    import hashlib
    import re

    readme = (ROOT / "data" / "external" / "README.md").read_text(encoding="utf-8")
    rows = re.findall(r"\| `([^`]+)` \|[^|]+\|[^|]+\| `([0-9a-f]{64})` \|", readme)
    assert rows, "no dataset rows parsed from data/external/README.md"
    for rel, digest in rows:
        data = (ROOT / "data" / "external" / rel).read_bytes()
        assert hashlib.sha256(data).hexdigest() == digest, rel


def test_screening_record_names_existing_sources():
    """Review M13: every dropped item in data/screening.yaml names an existing source, a stage and a reason."""
    from atlas.load import ROOT
    from atlas.yamlio import load_yaml

    record = load_yaml(ROOT / "data" / "screening.yaml")
    for item in record["dropped"]:
        assert (ROOT / "data" / "sources" / f"{item['source']}.yaml").exists(), item
        assert item["stage"] in {"curation", "recheck"} and item["reason"], item
