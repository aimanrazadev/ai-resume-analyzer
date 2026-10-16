"""
Deterministic application scoring utilities.

This module is responsible for:
- extracting reusable structured signals from parsed resume payloads
- computing deterministic skills, experience, projects, and education scores
- combining semantic and AI-derived signals into a final 0-100 score
- returning recruiter-friendly breakdown data for ranking transparency
"""

import json
import re
from typing import Any

from ..nlp.skills import canonical_skill as _canonical_skill
from ..nlp.skills import normalize_skill as _normalize_skill

_WORD_RE = re.compile(r"[A-Za-z0-9+#.]{2,}")
_STOP = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "that",
    "the",
    "this",
    "to",
    "with",
    "you",
    "your",
}

SCORING_WEIGHTS = {
    "skills": 0.45,
    "experience": 0.20,
    "semantic": 0.25,
    "ai": 0.10,
}

# Extract non-skill context terms for experience and project relevance.
def _context_tokens(text: str | None) -> list[str]:

    seen: set[str] = set()
    result: list[str] = []
    for match in _WORD_RE.finditer((text or "").lower()):
        token = match.group(0).strip(".")
        if not token or token in _STOP or token in seen:
            continue
        seen.add(token)
        result.append(token)
    return result

# Extract normalized skills from deterministic or AI-structured resume payloads.
def extract_resume_skills(*, structured_json: str | None, ai_structured_json: str | None = None) -> list[str]:

    raw = structured_json or ai_structured_json or ""
    if not raw:
        return []
    try:
        payload: Any = json.loads(raw)
    except Exception:
        return []
    items = ((((payload or {}).get("sections") or {}).get("skills") or {}).get("items") or [])
    if not isinstance(items, list):
        return []

    out: list[str] = []
    seen: set[str] = set()
    for it in items:
        n = _canonical_skill(str(it))
        if not n:
            continue
        candidates = [n]
        if " " in n:
            candidates.extend([p for p in n.split(" ") if p])
        for c in candidates:
            if not c or c in seen:
                continue
            seen.add(c)
            out.append(c)
    return out

# Normalize the recruiter's explicit required-skills list.
def extract_job_skill_tokens(
    *,
    job_title: str | None,
    job_description: str | None,
    required_skills: list[str] | None = None,
) -> list[str]:

    del job_title, job_description
    seen: set[str] = set()
    result: list[str] = []
    for value in required_skills or []:
        skill = _canonical_skill(str(value))
        if not skill or skill in seen:
            continue
        seen.add(skill)
        result.append(skill)
    return result[:60]

# Compute a balanced skill-overlap score between resume and job skill tokens.
def skills_overlap_score(*, resume_skills: list[str], job_skills: list[str]) -> tuple[float, list[str], list[str]]:

    rs = set(resume_skills or [])
    js = list(job_skills or [])
    if not js:
        return 0.0, [], []
    matched = [j for j in js if j in rs]
    missing = [j for j in js if j not in rs]
    score = len(matched) / max(1, len(js))
    return float(max(0.0, min(1.0, score))), matched[:12], missing[:8]

# Extract a best-effort section text blob from resume payloads.
def extract_resume_section_text(
    *,
    section_name: str,
    structured_json: str | None,
    ai_structured_json: str | None = None,
) -> str:

    raw = structured_json or ai_structured_json or ""
    if not raw:
        return ""
    try:
        payload: Any = json.loads(raw)
    except (TypeError, ValueError, json.JSONDecodeError):
        return ""

    section = (((payload or {}).get("sections") or {}).get(section_name) or {})
    txt = str(section.get("text") or "")
    items = section.get("items") or []
    if isinstance(items, list) and items:
        rendered = [str(x.get("summary") if isinstance(x, dict) else x) for x in items if x is not None]
        txt = (txt + "\n" + "\n".join(rendered)).strip()

    return txt.strip()

# Extracts the experience section used by deterministic relevance scoring.
def extract_resume_experience_text(*, structured_json: str | None, ai_structured_json: str | None = None) -> str:

    return extract_resume_section_text(
        section_name="experience",
        structured_json=structured_json,

        ai_structured_json=ai_structured_json,
    )

# Extracts the projects section used by deterministic relevance scoring.
def extract_resume_projects_text(*, structured_json: str | None, ai_structured_json: str | None = None) -> str:

    return extract_resume_section_text(
        section_name="projects",

        structured_json=structured_json,
        ai_structured_json=ai_structured_json,
    )

# Extracts the education section used by deterministic relevance scoring.
def extract_resume_education_text(*, structured_json: str | None, ai_structured_json: str | None = None) -> str:

    return extract_resume_section_text(

        section_name="education",
        structured_json=structured_json,
        ai_structured_json=ai_structured_json,
    )

# Scores how strongly resume experience overlaps with job context tokens.
def experience_relevance_score(*, job_tokens: list[str], experience_text: str) -> float:

    et = (experience_text or "").lower().strip()
    if not et or not job_tokens:
        return 0.0

    exp_tokens: set[str] = set()
    for m in _WORD_RE.finditer(et):
        w = m.group(0).strip(".")
        if not w or w in _STOP:
            continue
        exp_tokens.add(w)
        if len(exp_tokens) >= 800:
            break

    if not exp_tokens:
        return 0.0

    overlap = sum(1 for t in job_tokens if t in exp_tokens)
    overlap_ratio = overlap / max(1, len(job_tokens))
    length_factor = min(1.0, max(0.0, len(et) / 900.0))
    score = 0.7 * overlap_ratio + 0.3 * length_factor
    return float(max(0.0, min(1.0, score)))

# Scores how strongly resume projects overlap with job context tokens.
def projects_relevance_score(*, job_tokens: list[str], projects_text: str) -> float:

    pt = (projects_text or "").lower().strip()
    if not pt or not job_tokens:
        return 0.0

    project_tokens: set[str] = set()
    for m in _WORD_RE.finditer(pt):
        w = m.group(0).strip(".")
        if not w or w in _STOP:
            continue
        project_tokens.add(w)
        if len(project_tokens) >= 700:
            break

    if not project_tokens:
        return 0.0

    overlap = sum(1 for t in job_tokens if t in project_tokens)
    overlap_ratio = overlap / max(1, len(job_tokens))
    length_factor = min(1.0, max(0.0, len(pt) / 700.0))
    score = 0.75 * overlap_ratio + 0.25 * length_factor
    return float(max(0.0, min(1.0, score)))

# Scores how strongly education evidence relates to the target role.
def education_relevance_score(*, job_title: str | None, job_description: str | None, education_text: str) -> float:

    txt = (education_text or "").lower().strip()
    if not txt:
        return 0.0

    degree_hits = 0
    for kw in ("b.tech", "btech", "b.e", "be ", "bachelor", "m.tech", "mtech", "master", "computer science", "engineering"):
        if kw in txt:
            degree_hits += 1

    cert_hits = 0
    for kw in ("certification", "certified", "course", "bootcamp", "specialization"):
        if kw in txt:
            cert_hits += 1

    job_text = f"{job_title or ''} {job_description or ''}".lower()

    stem_overlap = 0
    for stem in ("backend", "api", "cloud", "data", "python", "java", "javascript", "sql", "devops"):
        if stem in txt and stem in job_text:
            stem_overlap += 1

    score = 0.35 * min(1.0, degree_hits / 3.0) + 0.15 * min(1.0, cert_hits / 2.0) + 0.50 * min(1.0, stem_overlap / 4.0)
    return float(max(0.0, min(1.0, score)))

# Combines skills, experience, semantic, and AI signals into one final score.
def compute_final_score(
    *,
    semantic_score: float,
    skills_score: float,
    experience_score: float,
    ai_evaluation_score: float,
) -> int:

    semantic_score = max(0.0, min(1.0, float(semantic_score or 0.0)))
    skills_score = max(0.0, min(1.0, float(skills_score or 0.0)))
    experience_score = max(0.0, min(1.0, float(experience_score or 0.0)))
    ai_evaluation_score = max(0.0, min(1.0, float(ai_evaluation_score or 0.0)))

    val = 100.0 * (
        SCORING_WEIGHTS["skills"] * skills_score
        + SCORING_WEIGHTS["experience"] * experience_score
        + SCORING_WEIGHTS["semantic"] * semantic_score
        + SCORING_WEIGHTS["ai"] * ai_evaluation_score
    )
    out = int(round(val))
    return max(0, min(100, out))

# Scores an application and returns the transparent component breakdown.
def score_application(
    *,
    job_title: str | None,
    job_description: str | None,
    job_required_skills: list[str] | None,
    resume_structured_json: str | None,
    resume_ai_structured_json: str | None,
    semantic_score: float,
    ai_relevance_pct: int | None = None,
    ai_recommendation: str | None = None,
) -> tuple[float, int, dict[str, Any]]:

    resume_skills = extract_resume_skills(
        structured_json=resume_structured_json,
        ai_structured_json=resume_ai_structured_json,
    )
    job_skills = extract_job_skill_tokens(
        job_title=job_title,
        job_description=job_description,
        required_skills=job_required_skills,
    )
    skills_score, matched, missing = skills_overlap_score(resume_skills=resume_skills, job_skills=job_skills)

    exp_text = extract_resume_experience_text(
        structured_json=resume_structured_json,
        ai_structured_json=resume_ai_structured_json,
    )
    context_tokens = [
        token
        for token in _context_tokens(f"{job_title or ''} {job_description or ''}")
        if token not in _STOP
    ][:80]
    raw_experience_relevance = experience_relevance_score(job_tokens=context_tokens, experience_text=exp_text)

    projects_text = extract_resume_projects_text(
        structured_json=resume_structured_json,
        ai_structured_json=resume_ai_structured_json,
    )
    projects_score = projects_relevance_score(job_tokens=context_tokens, projects_text=projects_text)

    edu_text = extract_resume_education_text(
        structured_json=resume_structured_json,
        ai_structured_json=resume_ai_structured_json,
    )
    education_score = education_relevance_score(
        job_title=job_title,
        job_description=job_description,
        education_text=edu_text,
    )

    combined = f"{exp_text}\n{projects_text}".lower()
    internship_hits = len(re.findall(r"\b(intern|internship)\b", combined))
    professional_hits = len(re.findall(r"\b(full[- ]?time|employee|engineer|developer|consultant|freelance|contract)\b", exp_text.lower()))
    relevant_projects = len([line for line in projects_text.splitlines() if line.strip() and any(t in line.lower() for t in context_tokens[:30])])
    if professional_hits >= 2 or internship_hits >= 2 or re.search(r"\b[1-9]\+?\s+years?\b", exp_text.lower()):
        experience_pct = 100
    elif internship_hits >= 1 or professional_hits >= 1:
        experience_pct = 80
    elif relevant_projects >= 2 or projects_score >= 0.60:
        experience_pct = 60
    elif relevant_projects == 1 or projects_score >= 0.35:
        experience_pct = 40
    elif projects_text.strip():
        experience_pct = 20
    else:
        experience_pct = 0
    if raw_experience_relevance >= 0.70:
        experience_pct = max(experience_pct, 80)
    experience_score = experience_pct / 100.0

    recommendation_map = {
        "strong fit": 100,
        "good fit": 80,
        "average fit": 60,
        "review manually": 40,
        "weak fit": 20,
    }
    recommendation_key = str(ai_recommendation or "").strip().lower()
    if recommendation_key not in recommendation_map:
        recommendation_key = "review manually"
    ai_score = recommendation_map.get(recommendation_key)
    ai_evaluation_score = float(ai_score / 100.0) if isinstance(ai_score, int) else 0.0

    final_score = compute_final_score(
        semantic_score=semantic_score,
        skills_score=skills_score,
        experience_score=experience_score,
        ai_evaluation_score=ai_evaluation_score,
    )

    notes: list[str] = []
    evidence: list[str] = []
    if not resume_structured_json and not resume_ai_structured_json:
        notes.append("No structured resume data available; deterministic scoring may be limited.")
    if not job_skills:
        notes.append("No recruiter-required skills were available for skill-overlap scoring.")
    if str(ai_recommendation or "").strip().lower() not in recommendation_map:
        notes.append("No recognized AI recommendation was available; AI evaluation score used Review Manually fallback.")
    if matched:
        evidence.append("Matched skills: " + ", ".join(matched[:6]))
    if projects_text.strip():
        evidence.append("Projects section contributed to deterministic scoring.")
    if exp_text.strip():
        evidence.append("Experience section contributed to deterministic scoring.")
    if edu_text.strip():
        evidence.append("Education section contributed to deterministic scoring.")

    component_scores = {
        "semantic_score": round(float(semantic_score) * 100.0, 2),
        "skills_score": round(float(skills_score) * 100.0, 2),
        "experience_score": float(experience_pct),
        "ai_score": float(ai_score or 0),
    }
    weighted_contributions = {
        "semantic": round(SCORING_WEIGHTS["semantic"] * component_scores["semantic_score"], 2),
        "skills": round(SCORING_WEIGHTS["skills"] * component_scores["skills_score"], 2),
        "experience": round(SCORING_WEIGHTS["experience"] * component_scores["experience_score"], 2),
        "ai": round(SCORING_WEIGHTS["ai"] * component_scores["ai_score"], 2),
    }

    breakdown: dict[str, Any] = {
        "weights": SCORING_WEIGHTS,
        "semantic_score": component_scores["semantic_score"],
        "skills_score": component_scores["skills_score"],
        "experience_score": component_scores["experience_score"],
        "ai_score": component_scores["ai_score"],
        "ai_recommendation": recommendation_key.title(),
        "matched_skills": matched,
        "missing_skills": missing,
        "projects_present": bool(projects_text.strip()),
        "experience_present": bool(exp_text.strip()),
        "education_present": bool(edu_text.strip()),
        "weighted_contributions": weighted_contributions,
        "evidence": evidence,
        "notes": notes,
    }
    return round(float(skills_score) * 100.0, 2), int(final_score), breakdown
