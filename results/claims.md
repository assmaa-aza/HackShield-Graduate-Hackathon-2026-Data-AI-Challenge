# VeriClaim — rapports synthétiques

Faits extraits et inférences du système sont présentés séparément.

## CLM-SYN-001

**Décision :** `covered` — The collision is within policy dates and collision damage is included.
**Risque (heuristique) :** low (0.00)
**Clauses :** C-01, C-03, C-04, C-05

### Faits extraits

- `ev-form-claims-json-incident-date-626e52` (claims.json#/incident/date) : incident_date=2026-11-17
- `ev-form-claims-json-incident-type-1b283d` (claims.json#/incident/type) : incident_type=collision
- `ev-form-claims-json-incident-description-c014bf` (claims.json#/incident/description) : incident_description=Lateral impact while parking.
- `ev-form-claims-json-estimated-amount-eur-3763ee` (claims.json#/estimated_amount_eur) : estimated_amount_eur=1850
- `ev-form-claims-json-policy-id-1a8fb1` (claims.json#/policy_id) : policy_id=POL-SYN-AUTO-001
- `ev-image-damage-left-side-svg-svg-label-99a0c0` (damage-left-side.svg#svg-label) : Synthetic SVG label: Illustration synthetique d'un dommage lateral Vehicule vu de cote avec une zone rouge sur la portiere avant gauche. DONNEE SYNTHETIQUE - DOMMAGE LATERAL Zone a analyser : portiere avant gauche
- `ev-doc-repair-estimate-txt-text-41a7d2` (repair-estimate.txt#text) : Extracted fields: {"amount_eur": 1850, "document_date": "2026-11-18"}
- `ev-clause-auto-policy-synthetic-md-c-01-6ab683` (auto-policy-synthetic.md#C-01) : C-01 Collision damage: Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event.
- `ev-clause-auto-policy-synthetic-md-c-02-18567f` (auto-policy-synthetic.md#C-02) : C-02 Mechanical failure: Mechanical failure without an insured collision is excluded from `collision_damage` coverage.
- `ev-clause-auto-policy-synthetic-md-c-03-95af01` (auto-policy-synthetic.md#C-03) : C-03 Evidence requirement: The claimant must provide a description of the incident and reasonable evidence of the damage. Missing evidence does not prove fraud; it requires human review.
- `ev-clause-auto-policy-synthetic-md-c-04-6067c6` (auto-policy-synthetic.md#C-04) : C-04 Fraud review: Material contradictions between the declared date, the damage description, the repair estimate and available history require a fraud review. A fraud signal is not, by itself, proof of fraud.
- `ev-clause-auto-policy-synthetic-md-c-05-5957cb` (auto-policy-synthetic.md#C-05) : C-05 Deductible: When a covered claim is accepted, the deductible stated in the policy is subtracted from the eligible repair amount.

### Incohérences

- Aucune détectée.

### Limites

- Synthetic data only; SVG labels are not general image understanding.
- Clauses use deterministic keyword rules; no semantic retrieval or external model.

## CLM-SYN-002

**Décision :** `needs_human_review` — Material cross-document inconsistencies require human verification.
**Risque (heuristique) :** medium (0.40)
**Clauses :** C-01, C-03, C-04, C-05

### Faits extraits

- `ev-form-claims-json-incident-date-626e52` (claims.json#/incident/date) : incident_date=2026-11-20
- `ev-form-claims-json-incident-type-1b283d` (claims.json#/incident/type) : incident_type=collision
- `ev-form-claims-json-incident-description-c014bf` (claims.json#/incident/description) : incident_description=Front impact at low speed.
- `ev-form-claims-json-estimated-amount-eur-3763ee` (claims.json#/estimated_amount_eur) : estimated_amount_eur=4200
- `ev-form-claims-json-policy-id-1a8fb1` (claims.json#/policy_id) : policy_id=POL-SYN-AUTO-002
- `ev-image-damage-front-bumper-svg-svg-label-30214d` (damage-front-bumper.svg#svg-label) : Synthetic SVG label: Vue avant synthetique sans dommage notable Vehicule vu de face avec un pare-chocs intact. DONNEE SYNTHETIQUE - VUE AVANT Pare-chocs avant : aucun dommage notable
- `ev-clause-auto-policy-synthetic-md-c-01-6ab683` (auto-policy-synthetic.md#C-01) : C-01 Collision damage: Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event.
- `ev-clause-auto-policy-synthetic-md-c-02-18567f` (auto-policy-synthetic.md#C-02) : C-02 Mechanical failure: Mechanical failure without an insured collision is excluded from `collision_damage` coverage.
- `ev-clause-auto-policy-synthetic-md-c-03-95af01` (auto-policy-synthetic.md#C-03) : C-03 Evidence requirement: The claimant must provide a description of the incident and reasonable evidence of the damage. Missing evidence does not prove fraud; it requires human review.
- `ev-clause-auto-policy-synthetic-md-c-04-6067c6` (auto-policy-synthetic.md#C-04) : C-04 Fraud review: Material contradictions between the declared date, the damage description, the repair estimate and available history require a fraud review. A fraud signal is not, by itself, proof of fraud.
- `ev-clause-auto-policy-synthetic-md-c-05-5957cb` (auto-policy-synthetic.md#C-05) : C-05 Deductible: When a covered claim is accepted, the deductible stated in the policy is subtracted from the eligible repair amount.

### Incohérences

- A collision with a repair amount is declared, but the image shows no notable damage. (preuves : ev-form-claims-json-estimated-amount-eur-3763ee, ev-image-damage-front-bumper-svg-svg-label-30214d)

### Limites

- Synthetic data only; SVG labels are not general image understanding.
- Clauses use deterministic keyword rules; no semantic retrieval or external model.

## CLM-SYN-003

**Décision :** `needs_human_review` — Material cross-document inconsistencies require human verification.
**Risque (heuristique) :** high (1.00)
**Clauses :** C-01, C-03, C-04, C-05

### Faits extraits

- `ev-form-claims-json-incident-date-626e52` (claims.json#/incident/date) : incident_date=2026-11-25
- `ev-form-claims-json-incident-type-1b283d` (claims.json#/incident/type) : incident_type=collision
- `ev-form-claims-json-incident-description-c014bf` (claims.json#/incident/description) : incident_description=Major damage reported after an alleged overnight incident.
- `ev-form-claims-json-estimated-amount-eur-3763ee` (claims.json#/estimated_amount_eur) : estimated_amount_eur=9800
- `ev-form-claims-json-policy-id-1a8fb1` (claims.json#/policy_id) : policy_id=POL-SYN-AUTO-003
- `ev-image-damage-left-side-svg-svg-label-99a0c0` (damage-left-side.svg#svg-label) : Synthetic SVG label: Illustration synthetique d'un dommage lateral Vehicule vu de cote avec une zone rouge sur la portiere avant gauche. DONNEE SYNTHETIQUE - DOMMAGE LATERAL Zone a analyser : portiere avant gauche
- `ev-doc-repair-estimate-txt-text-41a7d2` (repair-estimate.txt#text) : Extracted fields: {"amount_eur": 1850, "document_date": "2026-11-18"}
- `ev-clause-auto-policy-synthetic-md-c-01-6ab683` (auto-policy-synthetic.md#C-01) : C-01 Collision damage: Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event.
- `ev-clause-auto-policy-synthetic-md-c-02-18567f` (auto-policy-synthetic.md#C-02) : C-02 Mechanical failure: Mechanical failure without an insured collision is excluded from `collision_damage` coverage.
- `ev-clause-auto-policy-synthetic-md-c-03-95af01` (auto-policy-synthetic.md#C-03) : C-03 Evidence requirement: The claimant must provide a description of the incident and reasonable evidence of the damage. Missing evidence does not prove fraud; it requires human review.
- `ev-clause-auto-policy-synthetic-md-c-04-6067c6` (auto-policy-synthetic.md#C-04) : C-04 Fraud review: Material contradictions between the declared date, the damage description, the repair estimate and available history require a fraud review. A fraud signal is not, by itself, proof of fraud.
- `ev-clause-auto-policy-synthetic-md-c-05-5957cb` (auto-policy-synthetic.md#C-05) : C-05 Deductible: When a covered claim is accepted, the deductible stated in the policy is subtracted from the eligible repair amount.

### Incohérences

- Declared claim amount differs materially from repair estimate. (preuves : ev-form-claims-json-estimated-amount-eur-3763ee, ev-doc-repair-estimate-txt-text-41a7d2)
- The supporting document is dated before the incident. (preuves : ev-form-claims-json-incident-date-626e52, ev-doc-repair-estimate-txt-text-41a7d2)

### Limites

- Synthetic data only; SVG labels are not general image understanding.
- Clauses use deterministic keyword rules; no semantic retrieval or external model.

## CLM-SYN-004

**Décision :** `not_covered` — The policy's verified mechanical-failure exclusion applies.
**Risque (heuristique) :** low (0.00)
**Clauses :** C-02, C-03, C-04, C-05

### Faits extraits

- `ev-form-claims-json-incident-date-626e52` (claims.json#/incident/date) : incident_date=2026-11-28
- `ev-form-claims-json-incident-type-1b283d` (claims.json#/incident/type) : incident_type=mechanical_failure
- `ev-form-claims-json-incident-description-c014bf` (claims.json#/incident/description) : incident_description=Engine failure without a collision.
- `ev-form-claims-json-estimated-amount-eur-3763ee` (claims.json#/estimated_amount_eur) : estimated_amount_eur=3100
- `ev-form-claims-json-policy-id-1a8fb1` (claims.json#/policy_id) : policy_id=POL-SYN-AUTO-004
- `ev-doc-repair-estimate-txt-text-41a7d2` (repair-estimate.txt#text) : Extracted fields: {"amount_eur": 1850, "document_date": "2026-11-18"}
- `ev-clause-auto-policy-synthetic-md-c-01-6ab683` (auto-policy-synthetic.md#C-01) : C-01 Collision damage: Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event.
- `ev-clause-auto-policy-synthetic-md-c-02-18567f` (auto-policy-synthetic.md#C-02) : C-02 Mechanical failure: Mechanical failure without an insured collision is excluded from `collision_damage` coverage.
- `ev-clause-auto-policy-synthetic-md-c-03-95af01` (auto-policy-synthetic.md#C-03) : C-03 Evidence requirement: The claimant must provide a description of the incident and reasonable evidence of the damage. Missing evidence does not prove fraud; it requires human review.
- `ev-clause-auto-policy-synthetic-md-c-04-6067c6` (auto-policy-synthetic.md#C-04) : C-04 Fraud review: Material contradictions between the declared date, the damage description, the repair estimate and available history require a fraud review. A fraud signal is not, by itself, proof of fraud.
- `ev-clause-auto-policy-synthetic-md-c-05-5957cb` (auto-policy-synthetic.md#C-05) : C-05 Deductible: When a covered claim is accepted, the deductible stated in the policy is subtracted from the eligible repair amount.

### Incohérences

- Aucune détectée.

### Limites

- Synthetic data only; SVG labels are not general image understanding.
- Clauses use deterministic keyword rules; no semantic retrieval or external model.
