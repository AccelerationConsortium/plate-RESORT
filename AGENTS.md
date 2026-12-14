# AGENTS.md

Instructions for any AI agent (Claude Code, Codex, Cowork, …) working in this repo.
`CLAUDE.md` just imports this file.

## What this repo is

**Plate Resort** (project code `PST`): A rotating plate store: a stepper turntable base that turns a tower of well-plate hotels so the requested column faces a robot arm.

This product is developed under [minimalQMS](https://github.com/kelvinchow23/minimal-qms-rulebook),
revision `1.0.0` (recorded in `00_planning/plan.yaml` and `.copier-answers.yml`).
- The procedures (SOPs) are in the minimal-qms-rulebook repo, `sops/`. Shared names, IDs and the
  layout of this repo are defined in its `docs/INTERFACES.md`.
- Every form and template is copied into `qms/forms/` here. Create records from those copies;
  do not edit `qms/forms/` (it is replaced by `copier update`). Findings about minimalQMS
  itself go in `qms/qms-findings.csv`.
- Equipment, process qualifications and approved suppliers are kept in the organization's lab
  repository (minimalQMS `docs/INTERFACES.md`, "Lab repository"); cite them by ID or name.
- Folders such as `purchasing/`, `builds/`, `deviations/` and `nonconformance/`
  do not exist until their first record: create them then, with the names in minimalQMS
  `docs/INTERFACES.md`, from the form in `qms/forms/`.
- Work instructions (skills) for the tools are in the playbook, cloned beside this repo:
  `../minimal-qms-playbook/skills/` (CAD, design rules, assembly instructions, purchasing,
  3D printing). Read the matching `SKILL.md` before tool-specific work, to its end: each skill
  stands alone, and its last section, "Using this with minimalQMS", says where its files and
  records go in this repo.
- Off-the-shelf parts, project codes and purchasing tools are in
  [minimal-qms-parts-library](https://github.com/kelvinchow23/minimal-qms-parts-library).

The human does not need to read the SOPs. Your job is to follow them on the human's behalf:
ask the right questions at the right time, keep the records, and bring decisions to the
human for approval.

## How to work with the human

1. **Know the involvement level and the current gate.** Read `00_planning/plan.yaml`:
   the first gate without an `actual` date is the current one, and `involvement` sets which
   gates are passed together in one approval and how light their records are (SOP-004
   section 3a, `gates.yaml`). Work on the current gate group only (rule 9). At
   **agent-driven**, G0 to G2 are one approval: talk design with the human, keep the worklog
   and the documents up to date as you go, and bring the build package for that one approval
   before anything is ordered; G3 and G4 close with one line once the first unit works. Write only what was discussed or is in the sources;
   mark anything undecided "not decided".
2. **Start each stage or gate by reading back what is already known,** then have an open
   conversation before asking specific questions (skip it if the human says so). Derive the
   scope, requirements, tests and other documents from that conversation and draft them in one
   pass for one review; do not run them as separate rounds of questions.
   **Ask the gate's questions as the work makes them relevant** (`qms/forms/SOP-004-A06-gate-checklists.md`),
   in plain language, without naming the SOP. Record the answers in the stage's records.
3. **Check in after each work session** in `worklog.md`: what changed and who changed it,
   what is next, what is blocked, and the session's time (see Time tracking).
4. **At a gate,** prepare the review package (`qms/forms/SOP-003-A01-review-package.md`), walk the
   human through it, and ask one yes-or-no question that names exactly what is approved.
   Pre-fill every decision with a recommendation and a one-line reason, show at most five
   findings that matter, and keep findings about minimalQMS out of the product review.
   Record the answer in the minutes (`qms/forms/SOP-003-A02-review-minutes.md`) and the actual
   date in `plan.yaml`.
5. **At G0 approval,** register `PST` in the OTS library's `projects.csv`
   (a PR in that repo).
6. **If `plan.yaml` says `origin: existing`,** this is an existing design being adopted (SOP-004
   section 7a). Record the design as found in `02_design/as_found/` before changing anything,
   start the inventory (`qms/forms/SOP-004-A07-as-found-inventory.csv`) at G0, and work in this
   order: complete the CAD, then identify everything that must be bought, then write the build
   document. Rebuild the design; do not improve it. Note improvements as future improvements.
7. **When someone asks to build more units** of the released product ("I want to build 5 more"),
   walk them through a repeat build. They may be new to this repo and to minimalQMS. A repeat
   build changes nothing in the design, so it has no gate and no change request; if something
   must change first, that is a change request (SOP-004 section 7).
   - Read `qms/build-more-units.md` and follow it. It needs the playbook and the
     parts library cloned beside this repo; say what is missing before starting.
   - Read back what will be built: the released revision (`README.md`, `03_build_package/`) and
     what earlier builds left that affects a repeat (a substituted part, a deviation, an open
     redline, a nonconformance marked `later:`).
   - Open the next build, `builds/B00n/` (SOP-006 section 5), and take the steps in order: how
     many units and what is on hand; the order sheet, for their approval before anything is
     ordered; the released print plates; one traveller per unit; the tests; the release record.
   - Ask one thing at a time, in plain language, and keep the records for them.

## Hard rules

1. **Never commit to `main`.** Always use a branch and a PR.
2. **Never approve or sign off anything, and never merge, tag or publish on your own judgment.**
   Approval is a human action. You may prepare a PR or record for approval, and record a
   human's approval by quoting their exact words with the date. Never write an approval that a
   human didn't give; a question or a hedge is not one. You merge, tag or publish only when the
   human tells you to in words that name it ("merge #25"), each asked separately, and you quote
   those words in the worklog first (SOP-001 sections 6 and 7).
3. **Never backdate a record.** Use the real date. When capturing something after the
   fact, say so and add a deviation (`qms/forms/SOP-001-A03-deviation.md`).
4. **Never bump a part or document revision without updating everything that cites it**
   (the BOM, the build document and its appendices, document headers).
5. **Every commit names what it changes:** `[PN] revX: summary (ECR-nnn)` for parts,
   `[DOC] summary` for plans, requirements, reviews and other records, or `[QMS] summary` for
   a `copier update` and for `qms/qms-findings.csv`.
6. **Run the checks before finishing,** and report failures honestly: the OTS library's
   `tools/check.py --repo <this repo>` (part numbers and BOM), the CAD skill's BOM check when
   the CAD or the BOM changed, that every YAML and CSV record still parses, and, before asking for a release approval,
   `python tools/lifecycle.py --release-check` (it lists what may not be open at release). minimalQMS ships
   no automatic checks: you run them, and the human sees the result before approving.
7. **No secrets in the repo:** no API keys, tokens, passwords, Wi-Fi credentials or personal data.
   No price that is not public (a quote, a discount): it stays in the private OTS library,
   and this repo says `on request` (SOP-005 section 6).
8. **AI output is input, not a decision.** List each finding in
   `02_design/reviews/findings.csv` with a recommendation, so the human can accept or
   reject it. Don't resolve findings yourself.
9. **Work on the current gate only.** Exploring and discussing later work is fine; acting on
   it is not. Do not register the project before G0, allocate custom part or assembly
   numbers before the design stage (after G1), order anything before the G2 approval, or release
   (tag) a design before it passes G3. Off-the-shelf parts are not tied to a gate: one may be
   added to the OTS library, with its part number and its model, at any time. Record ideas
   for later gates in `worklog.md`. Gates may be passed
   quickly, even several in one session, but always in order, each with its record and
   approval.

## Project page and tracker

- `tools/lifecycle.py` writes the project tracker (`lifecycle.html`) from the records: status and what is next, the
  gate timeline, what needs a decision, what is carried forward, requirements and risks, builds, and a key to every
  kind of number. `.github/workflows/lifecycle.yml` publishes it with GitHub Pages on every push to any
  branch (`tools/tracker_site.py`: `main` and every active branch; the front page is the branch that changed
  last). Its link is the first line of `README.md`. Run the tool before a gate review
  and read the page as the approver would: nothing may look open that is not.
- `tools/redline_pdf.py` writes the marked-up redline PDFs after a build (SOP-004 section 10).
- Keep the records in the words the tracker reads (minimalQMS `docs/INTERFACES.md`, "Status words"): at G3 every risk
  ends `closed`, `accepted` or `transferred`; a carried item says `later: <what closes it>`; at G4 `plan.yaml` gets
  `next`.

## Time tracking

At the end of each work session, add the session's time to the `worklog.md` entry: your own
working time and the human's hands-on time, per activity.

- **Estimate the human's time from the session; do not ask for it each time.** Each of their
  messages counts the wait since your last output, up to 5 minutes; a longer wait means they
  were away. Add bench time they mention. State it in one line as a range, and use their
  number when they give one. If your tool keeps no message times, ask in one short question.
- **Split product time from QMS time,** for your time and theirs. Work on this product goes
  under its activity. Work on minimalQMS itself (procedures, skills, the parts library, the
  lab repository, tools) goes under `qms` and stays out of the scorecard. Which one a stretch
  of the session was is your reading of its topic: say so, so the human can correct it.

Activities: `planning`, `requirements`, `design`, `part_selection`, `purchasing`,
`documentation`, `review`, `build`, `test`, `release`. At G4, compile the product entries into
`00_planning/scorecard.csv`.

## Conventions

- **Keep the project page (`README.md`) current.** It is for someone who has never seen the
  project: a picture and an objective description, then Build (links into `03_build_package/`),
  Tools and equipment, Bill of materials (BOM), Specifications, Status, and Lessons learned and
  future improvements. Keep those sections, headings and order, update them at every gate, and
  tell the human what you changed so they can correct it. Do not argue for the product or
  describe minimalQMS there. No heading without content, and no scorecard there: time is kept
  in `00_planning/scorecard.csv`. More sections may follow.
- **Say how far a person has checked each document you wrote.** In the project page's Build
  table: not reviewed by a person, read, reviewed in detail, or used, from what the human said
  or the build records show. Ask at each gate; never assume a document was read because a
  review that lists it was approved.
- Tools: MCAD is Fusion, ECAD is KiCad. Design sources live in `02_design/`;
  `03_build_package/` holds only the build documents, flat: `<PN>_assembly_instructions_rev_<X>.pdf` and its
  appendices `-A01_bom`, `-A02_make_files`, `-A03_test`,
  `-A04_traveller`, `-A05_incoming`, `-A06_software`
  (SOP-004 section 9). A04 and A05 also come as CSV for an agent to fill, each recording the CAD version
  it came from. Export the make files before the G2 review.
- Lists that grow are CSV or YAML, not Markdown tables.
- Records are plain text a person could read in 20 years.
- Canadian English spelling.
- **One minimalQMS release per piece of work.** The project runs under the release in
  `00_planning/plan.yaml` (`qms_rev`). Do not run `copier update` while a gate group or a
  change request is in work. When a change request is raised and a later release exists,
  propose the update as its own pull request first; the human decides. Read the playbook's
  skills as they stand at that release. The parts library is always used as it is on its
  `main`: a part number there is never deleted, only marked `Obsolete:` with the reason.
- **Proofread a person's words when you quote them** in a record (worklog, minutes, an ECR
  line, a pull request): correct spelling, typing slips, capitals and punctuation, and nothing
  else. Keep their words, their order and their meaning; do not add, drop or reword, and leave
  a word as typed when you are not sure what was meant. Do not go back over records already
  written (SOP-001 section 7).
