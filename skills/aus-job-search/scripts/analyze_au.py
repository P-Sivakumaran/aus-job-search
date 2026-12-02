"""Australian job-ad checks: work rights, security clearance, sponsorship,
superannuation basis and the 482 visa income thresholds.

Every finding carries the sentence it came from, so the agent can quote it.
Nothing here guesses: when an ad is silent, the answer is "not_stated".
"""
from __future__ import annotations

import datetime as dt
import re
from typing import Any, Optional

from _thresholds import AU_SUPER_RATE, AU_VISA_KEYS, official_amounts_au

# Most restrictive first: the first matching level wins.
WORK_RIGHTS_LEVELS = (
    ("citizen", re.compile(
        r"\b(?:must\s+be\s+(?:an?\s+)?australian\s+citizen(?:s|ship)?"
        r"|australian\s+citizenship\s+(?:is\s+)?(?:required|essential|mandatory)"
        r"|(?:only\s+)?(?:open|available)\s+to\s+australian\s+citizens(?!\s+(?:and|or)\s+permanent)"
        r"|citizenship\s+is\s+a\s+(?:requirement|pre-?requisite))", re.I)),
    ("citizen_or_pr", re.compile(
        r"\b(?:australian\s+citizens?\s*(?:,|/|and|or)\s*(?:(?:and|or)\s+)?(?:an?\s+)?(?:australian\s+)?permanent\s+residents?"
        r"|(?:must\s+(?:be|hold)|requires?)\s+(?:an?\s+)?(?:australian\s+)?(?:citizen(?:ship)?\s+(?:or|and|/)\s+)?permanent\s+residen(?:t|cy)"
        r"|\bpr\s+(?:or\s+citizenship\s+)?(?:is\s+)?(?:required|essential))", re.I)),
    ("full_work_rights", re.compile(
        r"\b(?:(?:full|unrestricted|permanent|current|valid)\s+(?:australian\s+)?(?:working|work)\s+rights"
        r"|(?:legal\s+)?right\s+to\s+work\s+in\s+australia"
        r"|eligib(?:le|ility)\s+to\s+work\s+in\s+australia"
        r"|(?:working|work)\s+rights\s+(?:in\s+australia\s+)?(?:are\s+|is\s+)?(?:required|essential|mandatory))", re.I)),
)

CLEARANCE = re.compile(
    r"\b(?P<level>baseline|nv\s?1|nv\s?2|negative\s+vetting\s+(?:level\s+)?[12]|tspv|ts-?pa"
    r"|top\s+secret(?:[-\s]privileged\s+access)?)\b"
    r"(?:[^.\n]{0,40}\b(?:clearance|security|agsva))?"
    r"|\b(?:agsva|security)\s+clearance\b",
    re.I,
)
CLEARANCE_NAMES = {
    "baseline": "Baseline", "nv1": "NV1", "nv2": "NV2", "negativevetting1": "NV1",
    "negativevettinglevel1": "NV1", "negativevetting2": "NV2", "negativevettinglevel2": "NV2",
    "tspv": "TSPV", "tspa": "TS-PA", "topsecret": "TS-PA", "topsecretprivilegedaccess": "TS-PA",
}

NO_SPONSORSHIP = re.compile(
    r"\b(?:(?:no|not\s+offering|unable\s+to\s+(?:offer|provide)|cannot\s+(?:offer|provide)|can\s*not\s+(?:offer|provide)"
    r"|do(?:es)?\s+not\s+(?:offer|provide)|will\s+not\s+(?:offer|provide))\s+(?:visa\s+)?sponsorship"
    r"|sponsorship\s+(?:is\s+)?not\s+(?:available|offered|provided)"
    r"|(?:unable|not\s+able)\s+to\s+sponsor)", re.I)
SPONSORSHIP = re.compile(
    r"\b(?:visa\s+sponsorship\s+(?:is\s+)?(?:available|offered|provided|possible)"
    r"|(?:we\s+)?(?:can|will|are\s+able\s+to|happy\s+to)\s+sponsor"
    r"|(?:offer|provide)s?\s+(?:visa\s+)?sponsorship"
    r"|sponsorship\s+(?:is\s+)?available)", re.I)

PLUS_SUPER = re.compile(r"(?:\+|\bplus\b|\bexcl(?:\.|uding)?\b|\bexclusive\s+of\b)\s*(?:\d+(?:\.\d+)?\s*%\s*)?super(?:annuation)?\b", re.I)
INCL_SUPER = re.compile(
    r"\b(?:incl(?:\.|uding|usive\s+of)?|inc\.?|including)\s*(?:\d+(?:\.\d+)?\s*%\s*)?super(?:annuation)?\b"
    r"|\bpackage\b|\btotal\s+remuneration\b|\btrp\b", re.I)
UNCERTAIN = re.compile(r"\b(?:up\s+to|ote|on[- ]target|bonus|commission|equity|daily\s+rate|per\s+day|contract\s+rate)\b", re.I)


def _sentence(text: str, start: int, end: int, reach: int = 120) -> str:
    """The sentence around a match, cut to `reach` characters either side.
    Stripped HTML often loses its full stops, so a "sentence" can be a page."""
    left = max(text.rfind(ch, 0, start) for ch in ".!?\n•") + 1
    rights = [i for i in (text.find(ch, end) for ch in ".!?\n•") if i != -1]
    right = min(rights) + 1 if rights else len(text)
    left, right = max(left, start - reach), min(right, end + reach)
    quote = " ".join(text[left:right].split())
    return quote[:300]


# "Australian Citizen, Permanent Resident, or Temporary Resident": any visa with work rights.
ANY_WORK_RIGHTS = re.compile(
    r"\bcitizens?\s*(?:,|/|or|and)\s*(?:australian\s+)?permanent\s+residents?\s*(?:,|/)?\s*(?:or|and)?\s*"
    r"(?:australian\s+)?temporary\s+residents?", re.I)


def work_rights(text: str) -> dict[str, Any]:
    """The strictest work-rights requirement the ad states, with quotes.

    Levels, strictest first: citizen, citizen_or_pr, full_work_rights,
    valid_work_rights (temporary visas accepted), not_stated.
    """
    level = "not_stated"
    evidence: list[str] = []
    any_rights = ANY_WORK_RIGHTS.search(text)
    levels = WORK_RIGHTS_LEVELS[:1] if any_rights else WORK_RIGHTS_LEVELS
    if any_rights and not levels[0][1].search(text):
        level = "valid_work_rights"
        evidence.append(_sentence(text, *any_rights.span()))
        levels = ()
    for name, pattern in levels:
        match = pattern.search(text)
        if match:
            level = name
            evidence.append(_sentence(text, *match.span()))
            break

    clearance: Optional[str] = None
    match = CLEARANCE.search(text)
    if match:
        key = re.sub(r"[^a-z0-9]", "", (match.group("level") or "").casefold())
        clearance = CLEARANCE_NAMES.get(key, "unspecified")
        quote = _sentence(text, *match.span())
        if quote not in evidence:
            evidence.append(quote)
        # Every AGSVA clearance needs Australian citizenship, in practice.
        if level in {"not_stated", "valid_work_rights", "full_work_rights", "citizen_or_pr"}:
            level = "citizen"

    sponsorship = "not_stated"
    for value, pattern in (("not_offered", NO_SPONSORSHIP), ("offered", SPONSORSHIP)):
        match = pattern.search(text)
        if match:
            sponsorship = value
            quote = _sentence(text, *match.span())
            if quote not in evidence:
                evidence.append(quote)
            break

    return {"requirement": level, "clearance": clearance, "sponsorship": sponsorship, "evidence": evidence}


def super_basis(text: str, salary: Optional[dict[str, Any]]) -> str:
    """Whether the quoted salary includes superannuation: plus_super, includes_super or not_stated."""
    if not salary:
        return "not_stated"
    raw = salary.get("raw", "")
    at = text.find(raw) if raw else -1
    window = text[max(0, at - 80):at + len(raw) + 80] if at >= 0 else text
    if PLUS_SUPER.search(window):
        return "plus_super"
    if INCL_SUPER.search(window):
        return "includes_super"
    return "not_stated"


def visa_salary_check(
    text: str, salary: Optional[dict[str, Any]], basis: str, as_of: Optional[dt.date] = None,
) -> Optional[dict[str, Any]]:
    """Compare an AUD annual base salary with the 482 income thresholds.

    Returns None when the ad gives no clear annual AUD figure. Thresholds exclude
    super, so a package that includes super is reduced by the super rate first.
    """
    if not salary or salary.get("currency") != "AUD" or salary.get("period") != "year":
        return None
    raw = salary.get("raw", "")
    at = text.find(raw) if raw else -1
    window = text[max(0, at - 80):at + len(raw) + 80] if at >= 0 else ""
    if UNCERTAIN.search(window):
        return None
    reference = as_of or dt.date.today()
    amounts = official_amounts_au(reference)
    if not all(key in amounts for key in AU_VISA_KEYS):
        return None
    base = float(salary["annual_min"])
    if basis == "includes_super":
        base = base / (1 + AU_SUPER_RATE)
    return {
        "base_salary_min": round(base),
        "basis": basis,
        "core_skills": base >= amounts["au_csit"],
        "specialist_skills": base >= amounts["au_ssit"],
        "thresholds": {key: amounts[key] for key in AU_VISA_KEYS},
        "as_of": reference.isoformat(),
    }


def analyze_au(text: str, salary: Optional[dict[str, Any]], as_of: Optional[dt.date] = None) -> dict[str, Any]:
    basis = super_basis(text, salary)
    return {
        "work_rights": work_rights(text),
        "super_basis": basis,
        "au_visa_salary_check": visa_salary_check(text, salary, basis, as_of),
    }
