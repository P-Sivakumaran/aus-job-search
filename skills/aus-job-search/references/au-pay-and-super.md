# Pay and super in Australia

## Superannuation

Employers pay the **superannuation guarantee** into the employee's super fund on top of, or as part
of, the stated pay. The rate is **12% of ordinary-time earnings from 1 July 2025** (ATO). Check the
ATO "super guarantee percentage" page if the year has moved on.

How an ad states pay changes what the number means. `analyze_jd.py` sets `super_basis`:

| `super_basis` | The ad says | Base salary |
|---|---|---|
| `plus_super` | "$120,000 + super", "base + super" | $120,000 |
| `includes_super` | "$134,400 package", "including super", "TRP", "total remuneration" | about package ÷ 1.12: $120,000 |
| `not_stated` | A bare figure | Ask, or say which you assumed |

Compare like with like. When the user's floor is "$130k", ask whether they mean base or package.
Visa thresholds use base (see `references/au-work-rights-and-visas.md`).

## Contractors and casuals

- **Day rates** ("$900/day") are usually contract roles. As a rough annual comparison, multiply by
  about 220 working days, and say it's rough: there's no paid leave, and contractors on an ABN pay
  their own super and tax.
- **Contracting through an agency (PAYG)**: the agency pays super and withholds tax; ask whether
  the rate is "plus super" or "inclusive".
- **Casual** roles add a casual loading (usually 25% under awards) instead of paid leave.
- Many jobs are covered by a **modern award** that sets minimum pay. Point the user to the Fair
  Work Ombudsman's Pay Calculator; don't quote award rates from memory.

## Net pay

Point to the ATO's simple tax calculator for take-home pay; it covers the Medicare levy and the
current tax brackets. HECS-HELP repayments come on top for users with student debt. Don't compute
tax yourself unless the user asks for a rough estimate, and if they do, label it an estimate with
the tax year.

## Benchmarks

Use several, and say where each figure came from:

- the salary ranges in the user's own shortlist (Ashby roles often carry real bands);
- SEEK's salary insights for the role and city;
- recruiter salary guides (Hays, Robert Walters, Michael Page), published yearly;
- for government roles, the classification's pay range in the agency's enterprise agreement.

Sydney and Melbourne usually pay more than other capitals for the same tech role; Perth pays more
in mining and resources.

## Negotiating

- Ask the range early: "What's the budgeted range for this role, and is that base or package?"
- Anchor on base plus super, not package, so that super doesn't count twice.
- Other levers: sign-on bonus, equity (startups), extra leave, remote days, a title, a training
  budget, a salary review after 6 months.
- For sponsored roles, the offer must meet the visa threshold and the market rate; a lower offer
  may stop the nomination, which is useful to know when negotiating.
- The decision is the user's. Draft the email or call notes; they send it.
