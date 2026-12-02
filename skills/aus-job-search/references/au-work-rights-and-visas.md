# Work rights and visas in Australia

Orientation, not migration advice. The Department of Home Affairs decides; registered migration
agents (check the OMARA register) give advice. Give figures with their date and source.

## What the user can already do

Ask once and record it in `profile.yml` as `au_work_rights`:

| User holds | Can work | Notes |
|---|---|---|
| Australian citizen | Any job, including clearance roles | |
| Permanent resident (e.g. 186, 189, 190) | Almost any job; not most clearance roles | |
| NZ citizen (subclass 444 on arrival) | Any employer, no sponsorship needed | Some government and clearance roles still need citizenship |
| Temporary Graduate (485), Working Holiday (417/462), partner bridging visas | Full or broad work rights for the visa's term | Working Holiday has per-employer time limits; check the visa's conditions |
| Student visa | Limited hours during study periods | The fortnightly cap has changed several times; check Home Affairs before quoting it |
| Needs sponsorship | Only employers willing to sponsor (482 or 186) | Most of this file |

The user can check their own conditions in VEVO (Visa Entitlement Verification Online). Never ask
for their passport or visa grant number.

## Reading a job ad

`analyze_jd.py` and `search.py` return `work_rights.requirement`. What each value means for the user:

| Value | The ad says | Who can apply |
|---|---|---|
| `citizen` | Australian citizens only, or a security clearance is needed | Citizens. A clearance (Baseline, NV1, NV2, PV) needs citizenship in almost all cases. |
| `citizen_or_pr` | Citizens or permanent residents | Not temporary visa holders |
| `full_work_rights` | "Full working rights" or "right to work in Australia" | Anyone whose visa allows full-time work for this employer; usually not people needing sponsorship |
| `valid_work_rights` | Any valid visa, incl. temporary residents | Most visa holders with work rights |
| `not_stated` | Silent | Unknown: don't treat as "sponsorship available" |

`work_rights.sponsorship` is `offered`, `not_offered` or `not_stated`. Quote `evidence` when you
report a requirement, so the user sees the ad's own words.

Report the mismatch plainly: a `citizen_or_pr` role is not open to a 485 holder, however good the
fit. Don't drop it silently from a shortlist; mark it and say why.

**For a user who holds no Australian visa yet** (applying from overseas, needs sponsorship), both
`full_work_rights` and `valid_work_rights` are closed: each asks for a visa the user would already
have to hold. Treat them like `citizen_or_pr`, not like "open". The roles worth keeping are those
that offer sponsorship, then the silent ones (`not_stated`), which the user should ask about before
applying. This applies only to users without a visa: for anyone already in Australia on a visa
with work rights, `valid_work_rights` is the most open requirement there is.

## Employer sponsorship: subclass 482 (Skills in Demand)

The 482 has streams set by salary and occupation:

- **Core Skills**: the occupation is on the Core Skills Occupation List and pay is at least the
  **Core Skills Income Threshold (CSIT)**.
- **Specialist Skills**: pay is at least the **Specialist Skills Income Threshold (SSIT)**, with
  some occupation groups (e.g. trades, machinery operators, labourers) excluded.
- **Labour Agreement**: employer-specific agreements.

The thresholds change each financial year on 1 July. Current values live in
`assets/thresholds-au.json` (source: Home Affairs, "Salary requirements"). At the time of writing:

| From | CSIT | SSIT |
|---|---:|---:|
| 2025-07-01 | $76,515 | $141,210 |
| 2026-07-01 | $79,423 | $146,576 |

Thresholds are **base salary excluding super** and non-monetary benefits. The employer must also
pay at least the market salary for the role. If the date is past 1 July and the file has no row
for the new financial year, say the figure may be stale and check the Home Affairs page.

### `au_visa_salary_check`

`analyze_jd.py` compares a stated annual base salary with these thresholds and returns
`core_skills` and `specialist_skills` (true/false), the `base_salary_min` it compared, and the
thresholds used. It is a salary comparison only, never a visa decision:

- It is `null` when pay is uncertain: OTE, commission, day rates or no salary. Ask the user for the
  actual base before saying anything about eligibility.
- A "package including super" figure is reduced by the super rate before comparing.
- Meeting the CSIT does not make the occupation eligible; check the occupation list too.

## Signals that an employer sponsors

Positive: the ad says sponsorship is available; the company is in the user's searches with
sponsored hires on LinkedIn; large tech, consulting, health and university employers. Negative:
`citizen`, `citizen_or_pr`, a clearance, or "no sponsorship". Most ads say nothing, so for a user
who needs sponsorship, suggest asking the recruiter early, using the script in
`references/au-applications.md`.

## Permanent pathways, briefly

186 (Employer Nomination) after time on a 482 with the same employer; 189/190/491 points-tested
visas through SkillSelect, which aren't tied to a job offer. For anything beyond pointing at these,
send the user to Home Affairs or a registered migration agent.
