<!-- SOP-004-A08 Operating and service guide (appendix to SOP-004; revised with it)
     One per product, for the person who uses and looks after a unit (not the person who builds it).
     Keep it short: one or two pages. Outline at G2, completed at G3, issued with the units at G4.
     Write only what is known; mark the rest "not decided". Delete these comments, and write "none"
     under a heading that does not apply rather than leaving it empty. -->

# <PN> <product name>: operating and service guide

| | |
|---|---|
| Product | `<PN>` rev `<X>` |
| Guide status | Draft (G2 outline) / Draft (completed at G3) / Issued YYYY-MM-DD |
| Software it runs with | name and version, or "none" |
| Written from | the records this guide draws on (requirements, risks, build, tests) |

## 1. What it is for
<!-- One or two sentences: what the unit does and who uses it. From plan.yaml and the requirements. -->

## 2. What it is not for
<!-- Uses the design does not cover, and any statement a risk control relies on
     (e.g. "monitoring only; not a certified alarm"). -->

## 3. Warnings and conditions of use
<!-- One line each. Every risk whose control is a label or an instruction (risks.csv) appears here
     with its RISK id, and so does every condition found while building and testing. -->

| Condition or warning | Why | Label on the unit | Source |
|---|---|---|---|
| | | yes / no | RISK-nnn, REQ-nnn, build B00n, TP-nnn |

## 4. Setting up and starting
<!-- Where it goes, power, network, what the user does, how long before it is ready. -->

## 5. Normal operation
<!-- What normal looks like (indicators, typical readings), how to get the output or data,
     and what the unit does by itself after a power cut. -->

## 6. If something is wrong

| What you see | Likely cause | What to do |
|---|---|---|
| | | |

## 7. Service
<!-- What may need replacing or redoing, how to reach it, the tools, and the check that shows the
     unit is good afterwards (name the test procedure step). A change to a unit after release is
     entered in builds/unit_history.csv (SOP-006). -->

| Task | When | Steps | Check afterwards |
|---|---|---|---|
| | | | |

## 8. Software
<!-- What the unit needs to run, its version and where it is kept. Software beyond what the
     hardware is released with is its own item and cites this product's revision. -->

## 9. Disposal
<!-- Batteries, electronics, data on the unit. "Electronics recycling; erase the storage" is enough. -->
