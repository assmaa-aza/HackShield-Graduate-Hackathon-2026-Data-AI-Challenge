from pathlib import Path
import json
import tempfile
import unittest

from vericlaim.decision import blind_arbiter
from vericlaim.evidence import Evidence, EvidenceError, EvidenceStore
from vericlaim.extractors import classify, validate_file
from vericlaim.pipeline import process_official_dataset

ROOT=Path(__file__).resolve().parents[1]

class VeriClaimTests(unittest.TestCase):
    def test_official_four_cases(self):
        reports=process_official_dataset(ROOT)
        self.assertEqual([r["decision"]["decision"] for r in reports],["covered","needs_human_review","needs_human_review","not_covered"])
        self.assertIn("C-02",reports[3]["decision"]["policy_references"])
        self.assertTrue(reports[1]["decision"]["review_reasons"])

    def test_classification_and_unsupported_input(self):
        self.assertEqual(classify(Path("claim.json")),"form")
        with self.assertRaisesRegex(ValueError,"invalid_input"): classify(Path("claim.exe"))

    def test_missing_input(self):
        with self.assertRaisesRegex(ValueError,"invalid_input"): validate_file(ROOT/"missing.pdf",ROOT)

    def test_evidence_schema_and_unique_ids(self):
        store=EvidenceStore("CLM-SYN-X")
        e=Evidence("ev-form-a","form","claim.json#/a","a=1",1.0,{"a":1})
        store.add(e)
        with self.assertRaisesRegex(EvidenceError,"duplicate"): store.add(e)
        with self.assertRaisesRegex(EvidenceError,"confidence"): Evidence("ev-form-b","form","x","x",1.1).validate()

    def test_citation_validation(self):
        store=EvidenceStore("CLM-SYN-X")
        with self.assertRaisesRegex(EvidenceError,"citation_invalid"): store.validate_citations(["ev-form-missing"])

    def test_blind_arbiter_rejects_unknown_reference(self):
        result=blind_arbiter([],{"decision":"covered","reason":"ok","supporting_evidence_ids":["ev-unknown"],"policy_references":["C-01"],"fraud_risk":{"score":0,"band":"low"},"inconsistencies":[],"review_reasons":[]})
        self.assertEqual(result["decision"],"needs_human_review")
        self.assertIn("citation_invalid",result["review_reasons"])

    def test_blind_arbiter_rejects_unverified_clause(self):
        result=blind_arbiter([],{"decision":"not_covered","reason":"excluded","supporting_evidence_ids":[],"policy_references":["C-999"],"fraud_risk":{"score":0,"band":"low"},"inconsistencies":[],"review_reasons":[]})
        self.assertEqual(result["decision"],"needs_human_review")
        self.assertIn("citation_invalid",result["review_reasons"])

    def test_expected_clause_integrity_and_case_three_contradiction(self):
        r=process_official_dataset(ROOT)
        self.assertIn("C-01",r[2]["decision"]["policy_references"])
        self.assertTrue(r[2]["inconsistencies"])
        ids={e["evidence_id"] for e in r[0]["evidence"]}
        self.assertTrue(set(r[0]["decision"]["supporting_evidence_ids"]).issubset(ids))

    def test_unreadable_svg_quality_state(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); f=root/"empty.svg"; f.write_text("<svg/>",encoding="utf-8")
            from vericlaim.extractors import add_svg_evidence
            with self.assertRaisesRegex(ValueError,"low_quality"):
                add_svg_evidence(EvidenceStore("CLM-X"),f)

if __name__=="__main__": unittest.main()
