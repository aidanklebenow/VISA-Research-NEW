# Requirements Map

| Marker | Requirement | Code and evidence |
| --- | --- | --- |
| REQ[CAP-01] | Start and operate the Python web app from the README | `app.py`, `requirements.txt`, browser evidence |
| REQ[CAP-02] | Pass corporate value into a portfolio review rule | `decision.evaluate` calls `sleeve.valuation_cap`. The price-flow, screen and contradiction tests cover the same rule. |
| REQ[CAP-03] | Refuse missing data and impossible inputs | `decision.evaluate`, missing-data and invalid-input tests |
| REQ[CAP-04] | Use AI to interpret source evidence and guard the response | `evidence_review.request_studio_review` and `validate_response`, evidence guard test and validation record |
| REQ[CAP-05] | Human-owned mandate, investment action and system-use vote | `app.py` and decision memo |
