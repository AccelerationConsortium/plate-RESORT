<!-- SOP-004-A06 Gate checklists (appendix to SOP-004; revised with it) -->

# Gate checklists

Each gate has two lists. **Records** must exist before the gate review; the agent checks them
against `gates.yaml`. **Questions** are answered in the review; the agent uses them to
prepare the review package (SOP-003) and asks them during the stage, so that they are
answered as the work happens rather than at the gate.

After the first release, work is raised as a change request, which is the same cycle again
for what it changes (SOP-004 section 7). A human-driven change answers each question below
for what it changes; an agent-driven one needs only the ECR line and its one approval.

Before any gate: every line of the findings list (`02_design/reviews/findings.csv`, SOP-003
section 6a) raised so far is decided or deferred.

## G0 Scope approved

**Records:** `plan.yaml` (goal, scope in and out, make/buy, roles, target dates), `roles.yaml`.

**Questions**
- [ ] What problem does the product solve, and for whom?
- [ ] Is G0 kept to needs? A part, platform or solution the person names at G0 is noted as a
      preference for the design stage, not decided here; design detail waits for G1 and G2.
- [ ] What is in scope, and what is explicitly out?
- [ ] What is made in-house, and what is bought?
- [ ] Who approves, and who builds?
- [ ] For a human-driven change to a released product: which release does it build on, and
      which ECR is it?
- [ ] For an existing design being adopted (SOP-004 section 7a): what exists and where (CAD,
      built units, documents), what is missing, and is the design as found kept unedited?
      Is the as-found inventory started?

## G1 Requirements reviewed

**Records:** `requirements.yaml`, `risks.csv`.

**Questions**
- [ ] Is each requirement measurable, with a number or a clear pass or fail?
- [ ] Where does each number come from: the person, a standard or datasheet, a measurement, or
      the agent's proposal? Has the person looked at every agent-proposed limit and said it is
      not stricter than the use needs?
- [ ] Does each requirement name its item (hardware, software), and does the plan say which
      items this project releases?
- [ ] Does each requirement have a verification method (test, inspection, analysis or review)?
- [ ] Are the operating environment, power, safety and applicable standards covered?
- [ ] What could go wrong in use, in the build or with a supplier? Does each serious risk
      have a planned control?
- [ ] Is any requirement unnecessary, and could it be removed?
- [ ] For an adopted design: is each requirement taken from what the existing unit does,
      and is any the unit is not known to meet marked?

## G2 Design freeze

**Records:** design review minutes and the build document with its appendices
(A01 BOM, A02 make files including PCB files, A03 inspection and test, A04 traveller), all
exported before the review; the operating and service guide in outline. Software that only runs on the finished unit is not frozen at G2.

**Questions**
- [ ] Does every requirement have a design output that meets it, and a test or check that
      will show it?
- [ ] Is the control for every risk in the design?
- [ ] Does every part have a supplier, is it in stock, and can the chosen assembler build
      with it?
- [ ] Is anything new or unproven, and has it been prototyped or analyzed?
- [ ] Could the product be bought, built and tested from the build package alone?
- [ ] Does the operating and service guide say what the product is for and not for, and carry
      every warning a risk control relies on? Can each part expected to need service be reached?
- [ ] Has every independent review finding been accepted, or rejected with a reason?
- [ ] For an adopted design: does every inventory line end as a BOM line, a make file or
      "not needed"? Is any part needed for the rebuild still not identified or no longer
      available? Are differences between the unit and the CAD decided?
- [ ] For a human-driven change to a released product: is everything it affects on the ECR's list,
      and is each change a new revision or a new part (SOP-002)?

## G3 Verified

**Records:** `build.yaml`, the travellers and `test_results.csv` for each build (`trace.csv`
and the incoming inspection records only where kept, SOP-006); the build document set to Released in the release pull request (its tag follows the approval); the completed operating and service guide.

**Questions**
- [ ] Has every requirement verified by test been tested on every unit, or on the agreed
      sample?
- [ ] Was every failure traced to the design or to the unit, and resolved (SOP-004
      section 6, SOP-008)?
- [ ] Was the test equipment fit for use, with calibration in date?
- [ ] Where a unit is traced, does its trace record resolve to inspected parts?
- [ ] Did anything pass but behave unexpectedly, and is it recorded?
- [ ] Risks: does every risk have an end status with its date and evidence: closed, accepted
      (by whom) or transferred to an item that is not released? A risk still open is a decision
      for this review; the product is not released with an open risk.
- [ ] Scope: are the requirements, risks and findings of an item that is not released shown
      apart, as out of scope, and not counted?
- [ ] Is every condition of use found while building and testing in the operating and service
      guide, with a label on the unit where one is needed? Were the service steps tried on a unit?
- [ ] For an adopted design: was the unit rebuilt from the package alone, and is everything
      that had to be asked or taken from the original recorded as a finding?
- [ ] Is every fix found while building in the build document, re-exported, and do the units
      to be released match it (or are the differences recorded)?
- [ ] Are the sliced plates the verified units were printed from in A02, named in its README with
      the printer model, material and profile, so that more units can be printed the same way?
- [ ] Release conditions: does `python tools/lifecycle.py --release-check` report that nothing
      blocks the release (SOP-007 section 6)? Has the person seen the result?
- [ ] Release: is the build document set to Released in the pull request this review approves? The
      tag `<PN>-rev<X>` follows the approval and the merge, on the person's word (SOP-002 section 5).
- [ ] Cost: were prices refreshed, and is the BOM cost per unit stated in the README with
      its date and any parts on request (SOP-005 section 6)? The cost is with every part
      bought new; say so if a build took parts from stock.
- [ ] Project page (README): would someone who has never seen the project know what it is
      and what its results are good for, what it looks like (a picture of the released
      design), how to build it (a link to each file of the build package), which tools and
      equipment they need, and what it costs (short BOM with a total)? Are the
      specifications, the status table and the lessons learned current? Is there no heading
      without content?
- [ ] Verification: does every requirement carry its result (pass, fail, not verified), a
      note and its evidence in `requirements.yaml`, and do the project page and the tracker
      show that table, including every requirement that was not verified?
- [ ] Redlines: is there a marked-up PDF of each document the build corrected (the version
      the build started from, corrections in red), beside the released version?
- [ ] Human review: for each document a person is meant to follow (assembly instructions,
      test procedure, operating and service guide), has the person said how far they checked
      it (not reviewed, read, reviewed in detail, used), and does the project page say so in
      their words? A document nobody has read is released marked "Not reviewed by a person".

## G4 Released

**Records:** `release.yaml` for every unit (at agent-driven: the worklog line, and `release.yaml`
only for a unit that goes to someone else), NC records closed or dispositioned, the operating
and service guide issued, `future_improvements.csv`, `scorecard.csv`.

**Questions**
- [ ] Is every unit released or dispositioned, and labelled?
- [ ] Are open NCs and review actions closed or carried forward? Does each carried item say
      `later:` and what closes it, so it does not read as an open problem?
- [ ] Does `plan.yaml` say what comes next (`next`), and does the project page state
      "Released: <PN> revision <X>, <date>", what the release covers and what is next?
- [ ] Would the approver, reading only the project page and the tracker, see that the product
      is released, with nothing open that looks like a blocker?
- [ ] What went well, what went wrong, and where was the AI wrong?
- [ ] What should change next? Is each in the future improvements list, or
      raised as an ECR?
- [ ] Does each released unit go out with the operating and service guide?
- [ ] Where did the human time go, according to the scorecard?
