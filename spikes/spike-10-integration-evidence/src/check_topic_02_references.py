import json
from pathlib import Path
import re


REPO_ROOT = Path(__file__).resolve().parents[3]
TOPIC_DOCUMENTS = (
    "docs/research/spike-10-integration-evidence/topics/数据格式选择矩阵.md",
    "docs/research/spike-10-integration-evidence/topics/topic-02-ledger.md",
    "docs/research/spike-10-integration-evidence/topics/topic-02-counterexamples.md",
    "docs/research/spike-10-integration-evidence/scenarios/topic-02-handoff.md",
    "docs/research/spike-10-integration-evidence/comparisons/数据格式选择矩阵.md",
    "docs/research/spike-10-integration-evidence/comparisons/topic-02-options.md",
    "docs/research/spike-10-integration-evidence/findings/数据格式选择矩阵.md",
)
EXPECTED_MISSING_SYNTHETIC_REFERENCES = frozenset(
    {
        "docs/research/spike-10-integration-evidence/__synthetic_missing__.json",
        "docs/research/spike-10-integration-evidence/__synthetic_missing__.md",
    }
)
REPOSITORY_REFERENCE_RE = re.compile(
    r"(?<![\w./-])"
    r"(?P<path>(?:docs|spikes|openspec)/[\w./-]+)"
    r"(?P<locator>:\d+(?:-\d+)?(?:,\d+(?:-\d+)?)*)?"
)
EXTERNAL_LINK_RE = re.compile(
    r"\b[a-z][a-z0-9+.-]*://[^\s<>`\"')\]}]+",
    re.IGNORECASE,
)


def _line_number(text, offset):
    return text.count("\n", 0, offset) + 1


def _reference_row(path, locations):
    return {"path": path, "locations": sorted(locations)}


def check_documents(
    repo_root,
    documents=TOPIC_DOCUMENTS,
    expected_missing=EXPECTED_MISSING_SYNTHETIC_REFERENCES,
):
    repo_root = Path(repo_root).resolve()
    references = {}
    external_links = []
    diagnostics = []

    for document in documents:
        document_path = repo_root / document
        if not document_path.is_file():
            diagnostics.append(
                {
                    "code": "missing_topic_document",
                    "location": document,
                    "path": document,
                    "message": f"Topic document does not exist: {document}",
                }
            )
            continue

        text = document_path.read_text(encoding="utf-8")
        for match in REPOSITORY_REFERENCE_RE.finditer(text):
            path = match.group("path")
            location = f"{document}:{_line_number(text, match.start())}"
            references.setdefault(path, set()).add(location)
        for match in EXTERNAL_LINK_RE.finditer(text):
            location = f"{document}:{_line_number(text, match.start())}"
            url = match.group(0)
            external_links.append({"url": url, "location": location})
            diagnostics.append(
                {
                    "code": "external_link_in_evidence",
                    "location": location,
                    "path": url,
                    "message": (
                        "External links are not accepted as evidence in the "
                        "scoped topic documents."
                    ),
                }
            )

    repository_rows = []
    expected_missing_rows = []
    existing_path_count = 0
    missing_path_count = 0
    repository_reference_count = 0
    expected_missing_reference_count = 0

    for path in sorted(references):
        locations = references[path]
        if path in expected_missing:
            expected_missing_rows.append(_reference_row(path, locations))
            expected_missing_reference_count += len(locations)
            if (repo_root / path).exists():
                diagnostics.append(
                    {
                        "code": "expected_missing_synthetic_path_exists",
                        "location": sorted(locations)[0],
                        "path": path,
                        "message": (
                            "Synthetic counterexample path must remain missing: "
                            f"{path}"
                        ),
                    }
                )
            continue

        row = _reference_row(path, locations)
        repository_rows.append(row)
        repository_reference_count += len(locations)
        candidate = repo_root / path
        resolved_candidate = candidate.resolve()
        try:
            resolved_candidate.relative_to(repo_root)
        except ValueError:
            missing_path_count += 1
            diagnostics.append(
                {
                    "code": "repository_path_outside_root",
                    "location": sorted(locations)[0],
                    "path": path,
                    "message": f"Repository reference escapes the repository: {path}",
                }
            )
            continue

        if candidate.exists():
            existing_path_count += 1
        else:
            missing_path_count += 1
            diagnostics.append(
                {
                    "code": "missing_repository_path",
                    "location": sorted(locations)[0],
                    "path": path,
                    "message": f"Repository reference does not exist: {path}",
                }
            )

    diagnostics.sort(
        key=lambda diagnostic: (
            diagnostic["code"],
            diagnostic["location"],
            diagnostic["path"],
        )
    )
    external_links.sort(key=lambda link: (link["location"], link["url"]))
    return {
        "topic": "topic-02",
        "documents": list(documents),
        "external_link_policy": "rejected_in_scoped_evidence_documents",
        "repository_references": repository_rows,
        "expected_missing_synthetic_references": expected_missing_rows,
        "external_links": external_links,
        "summary": {
            "document_count": len(documents),
            "repository_path_count": len(repository_rows),
            "repository_reference_count": repository_reference_count,
            "existing_repository_path_count": existing_path_count,
            "missing_repository_path_count": missing_path_count,
            "expected_missing_synthetic_path_count": len(expected_missing_rows),
            "expected_missing_synthetic_reference_count": (
                expected_missing_reference_count
            ),
            "external_link_count": len(external_links),
            "diagnostic_count": len(diagnostics),
        },
        "diagnostics": diagnostics,
        "status": "fail" if diagnostics else "pass",
    }


def main():
    report = check_documents(REPO_ROOT)
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    return 1 if report["diagnostics"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
