"""
storage.py
----------
All file I/O and business logic for reading/writing progress data and
merging it with the static problem catalog. Keeping this separate from
app.py keeps the Flask routes thin and easy to read.
"""
import json
import os
from datetime import datetime, timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

PROBLEMS_FILE = os.path.join(DATA_DIR, "problems.json")
PROGRESS_FILE = os.path.join(DATA_DIR, "progress.json")
SOLUTIONS_FILE = os.path.join(DATA_DIR, "solutions.json")

DEFAULT_PROGRESS = {
    "status": "Not Started",
    "date_solved": None,
    "notes": "",
    "user_solution": "",
}

VALID_STATUSES = {"Not Started", "In Progress", "Solved"}


# ---------------------------------------------------------------------------
# Low-level file helpers
# ---------------------------------------------------------------------------

def _load_json(path, fallback):
    if not os.path.exists(path):
        return fallback
    with open(path, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return fallback


def _save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def load_problems():
    """Static catalog: list of problem metadata dicts."""
    return _load_json(PROBLEMS_FILE, [])


def load_progress():
    """User progress keyed by problem id (as a string)."""
    return _load_json(PROGRESS_FILE, {})


def save_progress(progress):
    _save_json(PROGRESS_FILE, progress)


def load_curated_solutions():
    """Pre-authored solutions keyed by exact problem title."""
    return _load_json(SOLUTIONS_FILE, {})


# ---------------------------------------------------------------------------
# Merging problems + progress
# ---------------------------------------------------------------------------

def get_merged_problems():
    """Return every problem merged with its progress info (or defaults)."""
    problems = load_problems()
    progress = load_progress()
    merged = []
    for p in problems:
        entry = progress.get(str(p["id"]), DEFAULT_PROGRESS)
        merged.append({**p, **{
            "status": entry.get("status", "Not Started"),
            "date_solved": entry.get("date_solved"),
            "notes": entry.get("notes", ""),
            "user_solution": entry.get("user_solution", ""),
        }})
    return merged


def get_problem_by_id(problem_id):
    for p in get_merged_problems():
        if p["id"] == problem_id:
            return p
    return None


def update_progress(problem_id, status=None, date_solved=None, notes=None, user_solution=None):
    progress = load_progress()
    key = str(problem_id)
    entry = progress.get(key, dict(DEFAULT_PROGRESS))

    if status is not None:
        if status not in VALID_STATUSES:
            raise ValueError(f"Invalid status: {status}")
        entry["status"] = status
        # Auto-stamp today's date when marking Solved, unless caller supplied one
        if status == "Solved" and not entry.get("date_solved") and date_solved is None:
            entry["date_solved"] = datetime.now().strftime("%Y-%m-%d")
        if status != "Solved":
            # Keep history but it's fine to clear the date if un-solving
            pass

    if date_solved is not None:
        entry["date_solved"] = date_solved
    if notes is not None:
        entry["notes"] = notes
    if user_solution is not None:
        entry["user_solution"] = user_solution

    progress[key] = entry
    save_progress(progress)
    return entry


# ---------------------------------------------------------------------------
# Filtering
# ---------------------------------------------------------------------------

def filter_problems(problems, search=None, category=None, difficulty=None,
                     status=None, list_tag=None):
    results = problems

    if search:
        s = search.strip().lower()
        results = [
            p for p in results
            if s in p["title"].lower() or s == str(p.get("leetcode_number") or "")
            or (p.get("leetcode_number") is not None and s in str(p["leetcode_number"]))
        ]

    if category and category.lower() != "all":
        results = [p for p in results if p["category"].lower() == category.lower()]

    if difficulty and difficulty.lower() != "all":
        results = [p for p in results if p["difficulty"].lower() == difficulty.lower()]

    if status and status.lower() != "all":
        results = [p for p in results if p["status"].lower() == status.lower()]

    if list_tag and list_tag.lower() != "all":
        results = [p for p in results if list_tag.lower() in [t.lower() for t in p["tags"]]]

    return results


# ---------------------------------------------------------------------------
# Dashboard statistics
# ---------------------------------------------------------------------------

def compute_streak(solved_dates):
    """Given a set of 'YYYY-MM-DD' date strings, compute the current daily
    streak: consecutive days ending today (or yesterday, so a day isn't
    lost just because you haven't solved anything yet *today*)."""
    if not solved_dates:
        return 0

    date_set = set(solved_dates)
    today = datetime.now().date()

    # If nothing solved today, the streak can still be "alive" through yesterday.
    cursor = today if today.strftime("%Y-%m-%d") in date_set else today - timedelta(days=1)

    streak = 0
    while cursor.strftime("%Y-%m-%d") in date_set:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def get_dashboard_stats():
    problems = get_merged_problems()
    total = len(problems)
    solved = [p for p in problems if p["status"] == "Solved"]
    in_progress = [p for p in problems if p["status"] == "In Progress"]
    solved_count = len(solved)
    remaining = total - solved_count
    completion_pct = round((solved_count / total) * 100, 1) if total else 0.0

    # Category-wise progress
    categories = {}
    for p in problems:
        cat = p["category"]
        categories.setdefault(cat, {"total": 0, "solved": 0})
        categories[cat]["total"] += 1
        if p["status"] == "Solved":
            categories[cat]["solved"] += 1
    category_progress = [
        {
            "category": cat,
            "total": v["total"],
            "solved": v["solved"],
            "pct": round((v["solved"] / v["total"]) * 100, 1) if v["total"] else 0.0,
        }
        for cat, v in sorted(categories.items())
    ]

    # Blind 75 / NeetCode 150 specific progress
    def list_progress(tag):
        subset = [p for p in problems if tag in [t.lower() for t in p["tags"]]]
        s = len([p for p in subset if p["status"] == "Solved"])
        t = len(subset)
        return {"total": t, "solved": s, "pct": round((s / t) * 100, 1) if t else 0.0}

    # Recently solved (sorted by date_solved desc)
    solved_with_dates = [p for p in solved if p.get("date_solved")]
    recently_solved = sorted(solved_with_dates, key=lambda p: p["date_solved"], reverse=True)[:10]

    solved_dates = [p["date_solved"] for p in solved_with_dates]
    streak = compute_streak(solved_dates)

    return {
        "total_problems": total,
        "solved_problems": solved_count,
        "in_progress_problems": len(in_progress),
        "remaining_problems": remaining,
        "completion_pct": completion_pct,
        "daily_streak": streak,
        "category_progress": category_progress,
        "blind75_progress": list_progress("blind75"),
        "neetcode150_progress": list_progress("neetcode150"),
        "recently_solved": [
            {"id": p["id"], "title": p["title"], "date_solved": p["date_solved"],
             "category": p["category"], "difficulty": p["difficulty"]}
            for p in recently_solved
        ],
    }
