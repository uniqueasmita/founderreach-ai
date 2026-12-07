
import re

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.database import get_db
from app.models import UserProfile, Founder, Startup, Match

router = APIRouter(prefix="/api/matches", tags=["AI Matching"])


# Matching weights
WEIGHTS = {
    "Technical Skills": 0.35,
    "Industry and Interests": 0.25,
    "Experience and Projects": 0.20,
    "Education": 0.10,
    "Career Goals": 0.10
}


# Domain-aware terminology normalization
ALIASES = {
    "artificial intelligence": "artificial_intelligence",
    "machine learning": "machine_learning",
    "deep learning": "deep_learning",
    "computer vision": "computer_vision",
    "natural language processing": "nlp",
    "generative ai": "generative_ai",
    "large language model": "llm",
    "large language models": "llm",
    "javascript": "javascript",
    "reactjs": "react",
    "fast api": "fastapi",
    "scikit learn": "scikit_learn",
    "postgres": "postgresql",
    "ml": "machine_learning",
    "ai": "artificial_intelligence",
    "nlp": "nlp",
    "js": "javascript"
}

STOP_WORDS = {
    "the", "and", "for", "with", "from", "that", "this",
    "are", "was", "were", "has", "have", "had", "our",
    "their", "your", "you", "they", "them", "its",
    "into", "using", "based", "about", "work", "working",
    "platform", "company", "startup", "team", "help",
    "build", "building", "provide", "provides", "which"
}


def make_text(*values):
    parts = []

    for value in values:
        if isinstance(value, list):
            parts.extend(str(v) for v in value if v)
        elif value:
            parts.append(str(value))

    return " ".join(parts).strip()


def normalize_terms(text):
    text = (text or "").lower()

    # Replace known technical aliases with common terms
    for alias, canonical in sorted(
        ALIASES.items(),
        key=lambda item: len(item[0]),
        reverse=True
    ):
        pattern = r"(?<!\w)" + re.escape(alias) + r"(?!\w)"
        text = re.sub(pattern, canonical, text)

    tokens = re.findall(r"[a-z0-9_+#.]+", text)

    return {
        token for token in tokens
        if len(token) > 1 and token not in STOP_WORDS
    }


def calculate_similarity(user_text, target_text):

    if not user_text:
        return None

    if not target_text:
        return 0.0

    try:
        # Keyword similarity using TF-IDF
        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2)
        )

        matrix = vectorizer.fit_transform([
            user_text,
            target_text
        ])

        tfidf_score = float(
            cosine_similarity(
                matrix[0:1],
                matrix[1:]
            )[0][0]
        )

    except ValueError:
        tfidf_score = 0.0

    # Domain-aware keyword coverage
    user_terms = normalize_terms(user_text)
    target_terms = normalize_terms(target_text)

    if user_terms:
        keyword_score = (
            len(user_terms.intersection(target_terms))
            / len(user_terms)
        )
    else:
        keyword_score = 0.0

    # Hybrid score
    final_similarity = (
        0.65 * tfidf_score +
        0.35 * keyword_score
    )

    return min(max(final_similarity, 0.0), 1.0)


def has_education_requirement(text):
    patterns = [
        r"\bdegree\b",
        r"\bbachelor\b",
        r"\bgraduate\b",
        r"\bpostgraduate\b",
        r"\bdiploma\b",
        r"\bcomputer science\b",
        r"\bcomputer engineering\b",
        r"\bengineering degree\b",
        r"\bqualification\b"
    ]

    return any(
        re.search(pattern, text or "", re.IGNORECASE)
        for pattern in patterns
    )


def calculate_match(profile, founder, startup):

    startup_description = startup.description or ""

    categories = {
        "Technical Skills": (
            make_text(profile.skills),
            make_text(
                founder.designation,
                founder.bio,
                startup.industry,
                startup.description
            )
        ),

        "Industry and Interests": (
            make_text(profile.interests),
            make_text(
                startup.industry,
                startup.description,
                startup.name
            )
        ),

        "Experience and Projects": (
            make_text(
                profile.experience,
                profile.projects
            ),
            make_text(
                founder.bio,
                founder.designation,
                startup.description
            )
        ),

        "Education": (
            make_text(profile.education),
            startup_description
        ),

        "Career Goals": (
            make_text(profile.career_goals),
            make_text(
                startup.industry,
                startup.description,
                startup.stage,
                startup.location
            )
        )
    }

    total_score = 0.0
    active_weight = 0.0
    category_scores = {}

    for category, (user_text, target_text) in categories.items():

        if not user_text:
            category_scores[category] = None
            continue

        # Do not compare education with an unrelated founder bio.
        # Only score it when the startup explicitly mentions
        # educational qualifications or requirements.
        if category == "Education":
            if not has_education_requirement(target_text):
                category_scores[category] = None
                continue

        score = calculate_similarity(
            user_text,
            target_text
        )

        if score is None:
            category_scores[category] = None
            continue

        weight = WEIGHTS[category]

        total_score += score * weight
        active_weight += weight

        category_scores[category] = round(
            score * 100, 2
        )

    if active_weight == 0:
        return 0.0, [], category_scores

    # Normalize weights when a category is unavailable
    final_score = (
        total_score / active_weight
    ) * 100

    strongest_categories = sorted(
        [
            (category, score)
            for category, score in category_scores.items()
            if score is not None
        ],
        key=lambda item: item[1],
        reverse=True
    )

    reasons = [
        f"{category}: {score}% relevance"
        for category, score in strongest_categories
        if score > 0
    ][:3]

    if not reasons:
        reasons = [
            "Limited keyword and skill overlap found"
        ]

    return round(final_score, 2), reasons, category_scores


@router.post("/{user_id}")
def generate_matches(
    user_id: str,
    db: Session = Depends(get_db)
):

    profile = db.query(UserProfile).filter(
        UserProfile.id == user_id
    ).first()

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Profile not found"
        )

    if not make_text(
        profile.skills,
        profile.interests,
        profile.experience,
        profile.projects,
        profile.education,
        profile.career_goals
    ):
        raise HTTPException(
            status_code=400,
            detail="Complete your profile first"
        )

    founders = db.query(Founder).all()

    if not founders:
        return {
            "matches": [],
            "total_matches": 0,
            "message": "No founders available"
        }

    # Fetch startups together to avoid repeated database queries
    startups = {
        startup.id: startup
        for startup in db.query(Startup).all()
    }

    records = []

    for founder in founders:

        startup = startups.get(founder.startup_id)

        if not startup:
            continue

        score, reasons, category_scores = calculate_match(
            profile,
            founder,
            startup
        )

        records.append({
            "founder": founder,
            "startup": startup,
            "score": score,
            "reasons": reasons,
            "category_scores": category_scores
        })

    if not records:
        return {
            "matches": [],
            "total_matches": 0,
            "message": "No matching records"
        }

    # Rank the best 20 founders
    ranked = sorted(
        records,
        key=lambda item: item["score"],
        reverse=True
    )[:20]

    results = []

    for item in ranked:

        founder = item["founder"]
        startup = item["startup"]
        percentage = item["score"]

        match = db.query(Match).filter_by(
            user_id=user_id,
            founder_id=founder.id
        ).first()

        if match:
            match.score = percentage
            match.match_reasons = item["reasons"]

        else:
            match = Match(
                user_id=user_id,
                founder_id=founder.id,
                score=percentage,
                match_reasons=item["reasons"]
            )

            db.add(match)

        results.append({
            "founder_id": founder.id,
            "founder_name": founder.full_name,
            "designation": founder.designation,
            "startup_id": startup.id,
            "startup_name": startup.name,
            "industry": startup.industry,
            "description": startup.description,
            "match_score": percentage,
            "match_reasons": item["reasons"],
            "category_scores": item["category_scores"],
            "match_method": (
                "Hybrid Weighted TF-IDF + "
                "Domain-Aware Keyword Matching"
            )
        })

    db.commit()

    return {
        "user_id": user_id,
        "total_matches": len(results),
        "algorithm": (
            "Hybrid Weighted TF-IDF + "
            "Domain-Aware Keyword Matching"
        ),
        "matches": results
    }


@router.get("/{user_id}")
def get_matches(
    user_id: str,
    db: Session = Depends(get_db)
):

    matches = db.query(
        Match, Founder, Startup
    ).join(
        Founder,
        Match.founder_id == Founder.id
    ).join(
        Startup,
        Founder.startup_id == Startup.id
    ).filter(
        Match.user_id == user_id
    ).order_by(
        Match.score.desc()
    ).all()

    return [
        {
            "founder_id": founder.id,
            "founder_name": founder.full_name,
            "startup_name": startup.name,
            "industry": startup.industry,
            "score": match.score,
            "reasons": match.match_reasons
        }
        for match, founder, startup in matches
    ]
