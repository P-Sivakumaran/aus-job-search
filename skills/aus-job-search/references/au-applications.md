# Applying in Australia

Use with `references/application-review.md` (writer and reviewer passes, ATS check, rendering).
These are the Australian conventions that change the draft.

## Résumé (CV)

- **Leave out** photo, date of birth, age, marital status, religion and full street address.
  Suburb and state are enough ("Parramatta, NSW").
- **Length**: 2–3 pages for experienced people; 1–2 for graduates.
- **Order**: summary (3–4 lines) → skills → experience, newest first → education → certifications.
- **Experience bullets**: achievements with numbers, in Australian spelling (organise,
  optimise, programme for events, program for software).
- **Work rights line** near the top for anyone who isn't a citizen: "Full working rights:
  Australian permanent resident" or "Temporary Graduate visa (485), full work rights until
  2028-03". Visa holders who leave it out are often screened out for it.
- **Referees**: "Available on request" is normal. Australian employers do call referees,
  usually two recent managers, near the offer stage. Ask the user who they'd nominate, and never
  invent one.
- Render with `scripts/render_doc.py --style modern`.

## Cover letter

One page: why this company, two or three matched requirements with evidence from `cv.md`, work
rights if relevant, availability. Use the English template in `assets/cover-letter-template-en.md`.
Many private-sector ads say a cover letter is optional; write one if the user has a real reason
to pick this employer.

## Government jobs: selection criteria

Commonwealth (APS) and state jobs score applicants against the ad's **selection criteria** or
**capabilities**. Read the format the ad asks for. It is usually one of:

- a **one- or two-page pitch** (common in the APS now), answering how the user's experience fits the
  role description; or
- **a response to each criterion**, often 250–400 words each.

Use **STAR** (Situation, Task, Action, Result) and one real example per criterion, taken from
`cv.md` or the user's words. Name the APS level or state grade and read the work-rights line: most
APS roles need citizenship, and many need a security clearance.

## Asking about sponsorship

For users who need sponsorship, ask before writing a long application:

> Hi <name>, I'm interested in the <role> role. I'm currently on a <visa> visa and would need
> employer sponsorship (subclass 482). Is <company> able to sponsor for this position?

The user sends it. Log the answer in the tracker notes.

## Application questions

Draft answers for the usual form fields:

- **Right to work**: exact status; no rounding up ("PR" when it's a bridging visa will surface at
  the check).
- **Notice period**: four weeks is common; check the user's contract.
- **Expected salary**: a range, base plus super, or "base $X–Y plus super" (see
  `references/au-pay-and-super.md`).
- **Police check or Working With Children Check**: common in health, education and government;
  the user applies in their state.
