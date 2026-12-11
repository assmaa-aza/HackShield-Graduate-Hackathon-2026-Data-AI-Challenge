"""Evidence contract and citation validation."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
import re
from typing import Any, Iterable


class EvidenceError(ValueError):
    """An invalid evidence record or reference was produced."""


@dataclass(frozen=True)
class Evidence:
    evidence_id: str
    source_type: str
    source_ref: str
    claim: str
    confidence: float
    attributes: dict[str, Any] = field(default_factory=dict)
    status: str = "validated"

    def validate(self) -> None:
        if not re.fullmatch(r"ev-[a-z0-9-]+", self.evidence_id):
            raise EvidenceError(f"invalid evidence_id: {self.evidence_id}")
        if self.source_type not in {"form", "image", "pdf", "audio", "contract"}:
            raise EvidenceError(f"unsupported source_type: {self.source_type}")
        if not self.source_ref or not self.claim:
            raise EvidenceError("source_ref and claim are required")
        if not isinstance(self.confidence, (int, float)) or not 0 <= self.confidence <= 1:
            raise EvidenceError("confidence must be between 0 and 1")
        if self.status not in {"validated", "uncertain", "rejected"}:
            raise EvidenceError(f"invalid evidence status: {self.status}")

    def to_dict(self) -> dict[str, Any]:
        self.validate()
        return asdict(self)


class EvidenceStore:
    def __init__(self, claim_id: str):
        if not claim_id:
            raise EvidenceError("claim_id is required")
        self.claim_id = claim_id
        self._records: dict[str, Evidence] = {}

    def add(self, evidence: Evidence) -> None:
        evidence.validate()
        if evidence.evidence_id in self._records:
            raise EvidenceError(f"duplicate evidence_id: {evidence.evidence_id}")
        self._records[evidence.evidence_id] = evidence

    def validate_citations(self, citations: Iterable[str]) -> None:
        missing = sorted(set(citations) - self._records.keys())
        if missing:
            raise EvidenceError("citation_invalid: " + ", ".join(missing))
        rejected = [c for c in citations if self._records[c].status != "validated"]
        if rejected:
            raise EvidenceError("citation_invalid: non-validated evidence " + ", ".join(rejected))

    def records(self, validated_only: bool = False) -> list[dict[str, Any]]:
        values = self._records.values()
        if validated_only:
            values = (e for e in values if e.status == "validated")
        return [e.to_dict() for e in values]

    def ids(self) -> set[str]:
        return set(self._records)
