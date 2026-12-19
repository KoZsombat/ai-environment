# Risk tiers

Map the change to one tier from the spec before verification. The tier decides which evidence the gate requires; a missing required artifact fails the gate.

| Tier | Typical change | Required evidence | Gate |
| --- | --- | --- | --- |
| low | typo, docs, pure helper | static checks and focused test | `check-evidence.sh` accepts test output |
| ui | screen, form, client flow | screenshot at 1440 and 390 or short video, plus console/log artifact | `check-evidence.sh --tier ui` |
| api | endpoint, contract, integration | real client request/response or contract output | `check-evidence.sh --tier api` |
| data | schema, migration, auth, money, permissions | test output plus threat/data note and backup or rollback evidence | `check-evidence.sh --tier data` |

Pick the highest tier the change touches. A UI feature cannot pass without runtime visual evidence; a missing tier artifact is refused with `no runtime evidence`, never reported as passed. State the tier in the verification report and link each artifact from the PR evidence table.
