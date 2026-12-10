# Build more units

For the agent, when someone asks to build more units of this product (`AGENTS.md`, "How to work
with the human"). This file comes from the minimalQMS product template and is replaced by
`copier update`; do not edit it here.

A repeat build of a released revision: build `B002`, `B003`, ... (SOP-006 section 5).
Nothing in the design changes, so there is no gate and no change request. The person asking may
never have seen the project. Lead them: ask one thing at a time in plain language, do the
record keeping yourself, and never make them read a procedure.

This guide sets the order of the work. The detail of each step is in the playbook skill it names
(`../minimal-qms-playbook/skills/<name>/SKILL.md`, including its "Using this with minimalQMS"
section).

## Before starting

1. **Check the setup, and say what is missing before anything else.**
   - Cloned side by side in one folder: this product repo, `minimal-qms-playbook` and
     `minimal-qms-parts-library`. Without the parts library nothing can be ordered.
   - Python 3 with `pyyaml`, and Git LFS (`git lfs pull` in the product repo): the make files
     and print plates are LFS files, and without it they are small text pointers.
   - Members of the organization also clone the private playbook, the private parts library and
     the lab repository (organization add-on). Without them: no prices that are not public, no
     approved-supplier list, no printer list. Say which of these applies and carry on.
2. **Say what will be built.** From the product's `README.md` and `03_build_package/`: the
   assembly, its released revision, a picture, the tools and equipment needed, the cost per
   unit. The product must be released (`build.yaml` of the last build, the tag `<PN>-rev<X>`);
   if it is only approved for build, say so (SOP-006 section 5 allows it).
3. **Say what earlier builds left that matters to a repeat.** Read each `builds/B00n/build.yaml`,
   `deviations/`, `nonconformance/`, `02_design/build_document/redlines.csv` and
   `02_design/future_improvements.csv`. Tell the person, in a few lines, anything that changes
   what they buy or do: a part that was substituted, a step that was done differently, a known
   weakness. A nonconformance marked to be closed "at the next build" is closed in this one: do
   what it says. Do not fix the design on the way: if the person wants it changed first, that is
   a change request (SOP-004 section 7), then the build.
4. **Ask how many units,** and who is building. A builder who is not in `roles.yaml` is added
   to it, in the same pull request.

## The build, in order

1. **Open the build.** The next number, `builds/B00n/`, with `build.yaml` from
   `qms/forms/SOP-006-A01-build.yaml`: assembly PN and revision, state, the git commit, the CAD
   version from the A02 README, the minimalQMS release in `plan.yaml`. Work on a branch.
2. **Parts** (playbook skill `purchasing`).
   - Read out the parts needed for that many units as a short list (part, quantity) and ask
     what is already on hand. Record the count in `builds/B00n/stock.csv`. There may be a shared
     inventory (organization add-on); otherwise the count is the person's.
   - Run the ordering tool on the BOM source, `02_design/build_document/bom.csv`. The issued A01
     in `03_build_package/` is the same BOM written for a person; the tool does not read it.
   - Before the order sheet, raise what the person should decide: a part an earlier build
     replaced (which one to buy this time; a part that differs from its BOM line is a deviation
     they approve); the lines where the BOM allows any matching part, with the listed part's
     price, so they can buy a cheaper equivalent; and spares for small hardware (screws,
     inserts), which the tool orders with none.
   - Show the order sheet: what is ordered from whom, what comes from stock, the total. Nothing
     is ordered before the person agrees to it, and the agent never places an order.
   - Record the order and, later, the receipt. Where the build document lists incoming checks
     for critical parts (SOP-006 section 3), do them on receipt and fill the record (A05).
3. **Printed and other made parts** (playbook skill `3d-printing`). Use the released
   plates in A02 as they are when the printer model matches: plates to print = units needed
   divided by units per plate, rounded up. For another printer model or a different count,
   slice again from the released STLs with the settings the A02 README gives. Record every
   plate in the print log.
4. **Software,** where the product has it: the released version (appendix A06, or the
   repository and version the build document names). Where no software is released with the
   product, say so plainly before the build starts: what a finished unit will do, what it will
   not, and what the tests need installed. For a Raspberry Pi, prepare the card and the network
   with the playbook skill `raspberry-pi`.
5. **Assemble,** one traveller per unit: copy the A04 CSV to `builds/B00n/traveller_<unit>.csv`
   and give each unit its serial number: `<PN>-YYMMDD<letter>`, the date being the day of the
   unit's first traveller step, the letter A, B, C ... for units started that day (SOP-002
   section 7). A traveller row marked for the first unit only is done on the first unit of this
   build and marked `na` on the others. Go through the assembly
   instructions with the person step by step; fill the traveller from their answers and their
   photos. A check that fails stops that unit: record what was seen and raise a nonconformance
   (SOP-008).
6. **Test** every unit to appendix A03 and record the results in `builds/B00n/test_results.csv`
   (SOP-007).
7. **Release** each unit that passed: `builds/B00n/release.yaml`, approved by the person with
   the release role, in their own words (SOP-007 section 6). At the agent-driven level one
   worklog line that the units work in their intended use is enough, with `release.yaml` only
   for a unit that goes to someone else.
8. **Close the session:** the worklog entry, the tracker (`python tools/lifecycle.py`), a pull
   request. Hand over the operating and service guide with each unit.

## What a repeat build does not do

- It does not change a part, a document or the revision. A step in the instructions that is
  wrong or unclear is logged as a redline (`redlines.csv`) and the build goes on; folding it
  into the documents is a change request afterwards.
- It does not use a part that does not match its BOM line. Stock or a substitute that differs
  is a deviation the person approves, or a change request.
- It does not skip the tests because the last build passed.

## The organization's own steps

Where the organization keeps stock, which printers may be used and who releases units are in the
private add-ons of the playbook skills named above and in the lab repository, for those who have
them. Without them, ask the person.
