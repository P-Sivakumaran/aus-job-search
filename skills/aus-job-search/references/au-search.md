# Searching in Australia

How `scripts/search.py` covers Australia, what it misses, and how to hand a shortlist to japplicator.

## What the script searches

An Australian `--where` switches the defaults: sources `ats,linkedin,adzuna` and the employer
catalog `assets/companies-au.json`. An explicit `--sources` or `--companies` always wins.

| Source | What it is | Notes |
|---|---|---|
| `adzuna` | Adzuna AU job API, an aggregator of many boards | Needs a free key (below). Searches titles only (`title_only`), so use the words a title would contain. Most AU volume comes from here. |
| `ats` | Employer boards (Greenhouse, Lever, Ashby, SmartRecruiters, Workable) for the companies in `companies-au.json` | Few jobs but direct links and often real salary bands (Ashby). Tech-heavy catalog. |
<!-- linkedin-guest:start id=au-search-linkedin -->| `linkedin` | Logged-out guest search, low volume | Same User Agreement caveat as in the skill's ground rules. |<!-- linkedin-guest:end id=au-search-linkedin -->

The German sources (`ba`, `arbeitnow`, `dailyberlinjobs`, `freehire`) have no Australian jobs; don't
add them to an Australian search.

### Places

`--where` accepts Sydney, Melbourne, Brisbane, Perth, Adelaide, Canberra, Gold Coast, Hobart,
Darwin and `Australia` (whole country: no location filter). Matching understands ATS strings such
as `AU - NSW - Sydney` and state abbreviations. For a city not on the list, search `Australia` and
filter the `location` column yourself; say that you did.

`--radius` (km) applies to Adzuna. 25 km from the CBD covers most of Sydney or Melbourne; use
40–50 for the outer suburbs or Western Sydney.

### Adzuna key

If the run reports `skipped: no Adzuna key`, Adzuna was not searched. Tell the user, and give them
this to run themselves (keys are never pasted into the chat):

```bash
# App ID and key from https://developer.adzuna.com/ (free tier)
security add-generic-password -a "$USER" -s adzuna-app-id  -U -w
security add-generic-password -a "$USER" -s adzuna-app-key -U -w
```

`-w` last makes macOS prompt for the value without echoing it. Elsewhere, set `ADZUNA_APP_ID` and
`ADZUNA_APP_KEY` in the environment.

### Reading Adzuna salaries

The script keeps only stated, annual-looking salaries. Adzuna's predicted salaries are dropped, and
stated values under 10,000 are dropped because they are usually "k" values or day rates. A job with
`salary: null` may still state pay in its description: run `job_detail.py` before calling it
"not stated".

## Query words

Use Australian titles and add the common variants as separate runs:

| Field | Also search |
|---|---|
| Software engineer | Software developer, Full stack developer |
| Data engineer | Data platform engineer, Analytics engineer |
| Nurse | Registered nurse, RN, Clinical nurse |
| Accountant | Management accountant, Financial accountant (CA/CPA in the ad) |
| Project manager | Project officer (government), Delivery lead |
| Labourer / trades | The trade name plus "apprentice" or "4th year apprentice" |

Government titles use bands, not seniority words: APS 4–6, EL 1–2 (Commonwealth), Grade/Clerk
levels in the states. Search the role words, then read the band in the ad.

## Boards the script does not reach

Most Australian jobs are on SEEK, which has no public API. Hand the user prepared links for these and
read pasted ads with `analyze_jd.py -`. Read-only: never log in on the user's behalf.

| Board | Link pattern | Good for |
|---|---|---|
| SEEK | `https://www.seek.com.au/<role-words-with-dashes>-jobs/in-All-<City>-<STATE>` | Everything; the largest AU board |
| Indeed AU | `https://au.indeed.com/jobs?q=<role>&l=<City>+<STATE>` | Everything, incl. casual and trades |
| LinkedIn (logged in, by the user) | `https://www.linkedin.com/jobs/search/?keywords=<role>&location=<City>` | Tech, corporate |
| APSJobs | `https://www.apsjobs.gov.au/` | Commonwealth public service (most need citizenship) |
| State government | NSW `iworkfor.nsw.gov.au`, VIC `careers.vic.gov.au`, QLD `smartjobs.qld.gov.au`, WA `search.jobs.wa.gov.au`, SA `iworkfor.sa.gov.au`, ACT `jobs.act.gov.au`, TAS `jobs.tas.gov.au`, NT `jobs.nt.gov.au` | State roles, health, education |
| Workforce Australia | `https://www.workforceaustralia.gov.au/` | Entry-level, regional, jobseeker-program roles |

Check each link opens before giving it; board URL formats change.

## Shortlist for japplicator

japplicator (the user's local job tracker) imports the JSON that `search.py` writes. To hand
over a shortlist:

```bash
python3 "$SKILL_DIR/scripts/search.py" --what "data engineer" --where Melbourne --days 14 \
  --format json --out job-search/searches/$(date +%F)-data-engineer-melbourne.json
```

Then tell the user: in japplicator, open **Pipeline → Import**, choose that file, check the preview,
and press **Add N to Wishlist**. The import:

- adds jobs as **Wishlist** items with company, role, link, location, salary and job type;
- writes the source, posting date, work-rights requirement and clearance into the notes;
- skips jobs already in the pipeline and repeats within the file, and says how many;
- reads the file locally; nothing is uploaded.

Prefer importing the filtered shortlist, not a raw 300-job dump: after the relevance filter
(SKILL.md, Search step 5), write the kept jobs to a new file with the same shape
(`{"meta": ..., "jobs": [...]}`, jobs copied unchanged) and hand over that file. If the user
wants the raw file, tell them how many jobs it will add. The import takes at most 500 jobs per
file.
