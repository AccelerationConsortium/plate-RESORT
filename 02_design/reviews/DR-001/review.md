---
id: DR-001
gate: G0 + G1            # balanced level: scope and requirements in one approval
ecrs: []
prepared_by: design-agent (Claude Code, Claude Opus 5.5)
prepared_on: 2026-12-10
date: 2026-12-10
participants:
  humans: [kc]
  agents: ["design-agent (Claude Opus 5.5)", "review-agent (fresh Claude Code session, same model)"]
conversation: "Claude Code desktop session on plate-resort, 2026-12-10 (not committed)"
decision: approved
---

# DR-001: G0 scope and G1 requirements (package and minutes)

## Scope
| Record | Where |
|---|---|
| Plan (G0) | `00_planning/plan.yaml` |
| Roles (G0) | `roles.yaml` (kc holds every role) |
| Requirements (G1) | `01_requirements/requirements.yaml`, REQ-001 to REQ-013 (REQ-011 is the software item) |
| Risks (G1) | `01_requirements/risks.csv`, RISK-001 to RISK-008 |
| Findings | `02_design/reviews/findings.csv`, F-001 to F-008 |
| Deviation | `deviations/DEV-001.md` (design before G0/G1) |

Checked against Fusion `assembly_plate_resort_v3` v10 (base `assembly_bottom_housing` v44, tower
`Tower 600 mm 40 plates` v6) and `02_design/design_notes.md`.

**Review copy:** kc read and commented on a copy in Claude Docs
(https://claude.ai/artifact/G6LU68nx7swMx2qwVJtaiU), 2026-12-10. This file is the record; each
comment's outcome is below.

## Decisions (pre-filled)
| # | Decision | Recommendation | Reason |
|---|---|---|---|
| D1 | Involvement level | Balanced: G0 + G1 now, G2 before the order, G3 + G4 together | Custom part numbers can be allocated now |
| D2 | Product and scope | PST-A-0001 = base PST-A-0002 + tower PST-A-0003 (first configuration 4 x 10 on 600 mm rails); other tower configurations, standalone hotel, control software, robot integration out | The design is modular; each configuration built gets its own PN |
| D3 | Problem statement | Accept the goal and problem in `plan.yaml` | Written from kc's description and the GitHub README |
| D4 | Agent-proposed limits | Accept as first guesses: REQ-001 1 mm, REQ-002 0.5 mm, REQ-003 0.2 mm a week, REQ-006 55 C, REQ-007 20 N, REQ-008 1 mm, REQ-012 0.5 s | Each has a stated reason; re-checked at G3 |
| D5 | Lip ring on every build | Yes, with the deck inserts always present | Nothing touches in running; one BOM |

## Gate checklist
### G0
- Problem and users: `plan.yaml` problem (D3).
- Kept to needs: yes; part choices are in the design notes, not the requirements.
- In and out of scope: `plan.yaml` scope (D2).
- Make or buy: `plan.yaml` make_buy.
- Who approves and builds: kc (`roles.yaml`).
- Adopted design: as found in `02_design/as_found/` (2026-12-03), kept unedited. The as-found
  inventory is not started: action A-001.
### G1
- Measurable: every requirement has a number or a pass or fail.
- Source of each number: in each `source`; agent-proposed ones in D4.
- Items: all hardware except REQ-011 (software, released by itself).
- Verification: each has one; REQ-001, REQ-004, REQ-007, REQ-009 and REQ-012 are physical tests
  (kc: the key functions are tested physically); REQ-002 by FEA only (kc: deflection is hard to
  measure).
- Environment, power, safety, standards: lab room (REQ-006); E-stop connection (REQ-012); pinch
  (RISK-004); tipping (RISK-007); SBS footprint (REQ-008).
- Serious risks (severity 4): RISK-002, RISK-005, RISK-007, each with a control.
- Unnecessary requirement: none.

## Independent findings
A fresh agent session with no memory of the design work raised F-001 to F-008 (2026-12-10).

| # | Finding | Recommendation |
|---|---|---|
| F-001 | REQ-001 checked by the motor-shaft encoder, which cannot see drive play | Accept: physical test at the tray, limit in mm |
| F-002 | REQ-002 left 40 kg deep-well open; deep-well plates do not fit the shelf gap | Accept: deep-well out of scope; design load from kc's 100-plate maximum |
| F-003 | Pinch by the drive rated severity 3, no force limit | Accept in part: severity 3, likelihood 1 (no pinch point on the base); Tic current limit set for the heaviest tower with margin; E-stop connection (REQ-012) |
| F-004 | RISK-002 controls belong to items not in this release | Accept: transferred to software and integrator; hardware control kept |
| F-005 | No power requirement despite the 5 V under-voltage | Reject as a requirement: the bring-up checks the throttle flag; REQ-006 covers throttling |
| F-006 | REQ-006 names a test that does not exist; "motor held" conflicts | Accept: REQ-006 restated as one hour as in service |
| F-007 | REQ-007 mixes bolted and freestanding | Accept: REQ-007 with the base bolted down |
| F-008 | REQ-008 "reachable by the gripper" needs the robot | Accept: REQ-008 is geometry; reach is REQ-001 and REQ-009 |

## Changes from kc's comments on the review copy (2026-12-10)
- REQ-001: no column count; "0.2deg also seems to tight"; became the key column-to-column test,
  physical ("this should be a physical test"; robot arm or camera).
- REQ-002: 100 standard SBS plates fully loaded is the maximum; FEA is enough.
- REQ-005 split: "just say can bolt to a deck"; Ethernet backup became REQ-010; remote access to
  the controller became REQ-011 (software).
- REQ-008: modular ("multiple number of columns multiple number of trays"); REQ-009 added for slot
  pitch, "relax to 1mm".
- All requirements made generic ("review all your specs to make it more generalized").
- REQ-012 E-stop connection ("just having the connection on the panel to wire an e-stop is good
  enough"); REQ-013 alignment marks (24 at 15 deg suits 4 and 6 columns).
- RISK-004: no pinch point on the base; the hazard is the tower's sweep. RISK-008: fallbacks if
  REQ-001 fails.
- Tray redesign deferred (FI-001); controller carrier PCB deferred (FI-002).

## Open items
- A-001: start `02_design/as_found/inventory.csv`; design-agent; before G2.
- DEV-001: approval by kc as quality lead.
- Time spent 2026-12-04 to 12-10 to be logged in `worklog.md`.

## Minutes
### Decisions
| # | Disposition | Reason or action |
|---|---|---|
| D1 | accept | kc, 2026-12-10: "yes switch to blaanced" |
| D2 | accept | as recommended; covered by the approval below |
| D3 | accept | as recommended; covered by the approval below |
| D4 | accept | as recommended; covered by the approval below |
| D5 | accept | as recommended; covered by the approval below |

### Independent findings
| # | Disposition | Reason |
|---|---|---|
| F-001, F-002, F-004, F-006, F-007, F-008 | accept | as recommended |
| F-003 | accept in part | severity stays 3; current limit and E-stop connection instead of a force test |
| F-005 | reject | the bring-up checks the controller's throttle flag; REQ-006 covers throttling |

### Approval (SOP-001 §7)
- **Question asked:** "Approve DR-001 (G0 + G1) and DEV-001 as summarized in the message? (DR-001: plan.yaml, REQ-001 to REQ-013 and RISK-001 to RISK-008 as in git; D2 to D5 accepted as recommended; F-001 to F-008 dispositioned as recommended, F-003 accepted in part, F-005 rejected; action A-001. DEV-001: design work 2026-12-04 to 12-10 before G0 and G1.)"
- **Answer:** "the risks and drequimrenets doc still looks empty but i reviewed the combined doc and it looks good. plan looks good i dont love how i get quoted in some of the docs and would just rather of the information straight but whatever. otherwise design review is good. deviation we can accept we can move this all together as we were updating the qms as we go along"
- **By / when:** kc, 2026-12-10 11:52 EST, Claude Code desktop session on plate-resort (not committed)
- **Note:** kc read the requirements and risks in the review copy; the .yaml and .csv file previews showed empty in the app.
