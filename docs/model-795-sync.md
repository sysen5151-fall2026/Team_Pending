# Innoslate model 795 targeted synchronization

Source: `copy.xml`, exported 2026-12-06 00:58:06 UTC as recorded by the export (timezone not specified in the XML). Audited Git baseline: `2265b99ed169f61c7ab69763b47034498cc734d3`.

| Model evidence | Implementation target |
|---|---|
| F.4.6 Check Release Before Publishing; I_39RKAJ3YJ8GEB_B1WKVY8QF49T7 | `brm/guardrails.py`, `dist/release-guardrail.js` (`BRM.checkRelease`), `dist/app.js` maintenance check/publish |
| HMS 2.1.7; I_8XXG18X1W8K0Q_B2F2YQC306CSN | G1–G5 gate; `tests/test_risk_guardrail.py` |
| DEC.1 / ADR-001; I_BC6MZHEE96JCR_8FWQZ21K0EEDE | Published lookup in planner/conservation/review; independent maintenance/workbench candidate state |
| R.1 / TEST.R1 / VT.8 / VT.9 | New unit/parity tests support release control; historical test results are not proof of this patch's execution |
| DEC.4 | Correct UI grid label to approximate 2.7 × 3.3 km |
| DEC.6 | F.4.6 exists in XML relationships; original F.4 IDEF0 layout remains to be redrawn in Innoslate |

Release criteria: G1 k 0.05–1, z 1–5, weights 0–1, reach 0.5–15 km, suitability and sensitivity 0–1; G2 risk = 1 − quality, quality ≤ suitability and class consistent with thresholds; G3 k between 0.25 and 1 times maximum degradation; G4 no class exceeds 80%; G5 class changes below 25% relative to the previous published grid unless explicitly acknowledged. G5 acknowledgement cannot override other checks or mismatched cell sets. Initial migration validates the bundled snapshot without a prior drift reference. The batch gate checks before writing outputs; a blocked run leaves previous files intact. This is not a transactional filesystem or concurrent server implementation.

The static browser demo only simulates publication in the current session. Shared publication requires a passing batch, a reviewed commit of the generated output, and deployment. Repository access is not authenticated application role enforcement. The remaining 795 model reconciliation (DEC.2, 3, 5, 7, 8, 9, 10; true CRS/grid and real-data claims; UI acceptance; exact diagrams and verification records) must be completed separately. Do not represent the migration as full model or stakeholder validation.
