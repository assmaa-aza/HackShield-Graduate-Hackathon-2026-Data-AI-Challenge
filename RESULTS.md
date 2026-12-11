# RESULTS — VeriClaim (cas synthétiques officiels)

Résultats mesurés en exécutant `python -m vericlaim.cli`.

- Dossiers traités : 4 (avec décision attendue : 2)
- Précision de décision : **100%**
- Taux de revue humaine : **50%**
- Temps de traitement : moyenne 9.09 ms, max 15.63 ms par dossier
- Coût estimé : 0 € (règles déterministes, aucun appel API)

## Détail par dossier

| Claim | Attendu | Obtenu | OK | Risque fraude | ms |
|---|---|---|---|---|---|
| CLM-SYN-001 | covered | covered | oui | low (0) | 15.633 |
| CLM-SYN-002 | n/a | needs_human_review | — | medium (0.4) | 6.05 |
| CLM-SYN-003 | n/a | needs_human_review | — | high (1.0) | 9.212 |
| CLM-SYN-004 | not_covered | not_covered | oui | low (0) | 5.468 |

## Matrice de confusion (lignes = attendu, colonnes = obtenu)

| attendu \ obtenu | covered | not_covered |
|---|---|---|
| covered | 1 | 0 |
| not_covered | 0 | 1 |

## Limites

- Données synthétiques uniquement ; 4 dossiers officiels, donc peu de généralisation prouvée.
- Pertinence des clauses par règles liées aux identifiants de clause, sans recherche sémantique.
- Les images SVG synthétiques sont lues via leur libellé, pas par vision par ordinateur.
- Le score de fraude est une heuristique à poids documentés, non un modèle validé.
