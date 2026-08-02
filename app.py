"""
app.py
------
DSA Tracker (Blind 75 & NeetCode 150) — Flask backend.

Run with:
    pip install -r requirements.txt
    python app.py

Then open http://127.0.0.1:5000 in your browser.

No database, no authentication — all progress is stored in data/progress.json.
"""
from flask import Flask, jsonify, request, render_template

import storage

app = Flask(__name__)


# ---------------------------------------------------------------------------
# Frontend
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    return render_template("index.html")


# ---------------------------------------------------------------------------
# API: Problems
# ---------------------------------------------------------------------------

@app.route("/api/problems", methods=["GET"])
def get_problems():
    """List all problems, optionally filtered/searched via query params:
    search, category, difficulty, status, list (blind75|neetcode150|all)
    """
    problems = storage.get_merged_problems()

    filtered = storage.filter_problems(
        problems,
        search=request.args.get("search"),
        category=request.args.get("category"),
        difficulty=request.args.get("difficulty"),
        status=request.args.get("status"),
        list_tag=request.args.get("list"),
    )
    return jsonify(filtered)


@app.route("/api/problems/<int:problem_id>", methods=["GET"])
def get_problem(problem_id):
    problem = storage.get_problem_by_id(problem_id)
    if problem is None:
        return jsonify({"error": "Problem not found"}), 404
    return jsonify(problem)


@app.route("/api/problems/<int:problem_id>", methods=["PUT"])
def update_problem(problem_id):
    """Update status / date_solved / notes / user_solution for a problem."""
    problem = storage.get_problem_by_id(problem_id)
    if problem is None:
        return jsonify({"error": "Problem not found"}), 404

    body = request.get_json(silent=True) or {}
    try:
        entry = storage.update_progress(
            problem_id,
            status=body.get("status"),
            date_solved=body.get("date_solved"),
            notes=body.get("notes"),
            user_solution=body.get("user_solution"),
        )
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    updated = storage.get_problem_by_id(problem_id)
    return jsonify(updated)


@app.route("/api/problems/<int:problem_id>/solution", methods=["GET"])
def get_solution(problem_id):
    """Return the curated (pre-authored) Java solution guide for a problem,
    if one exists. Otherwise, return a helpful placeholder rather than
    embedding solutions for all 225 problems (keeps the app lightweight and
    avoids reproducing copyrighted problem statements/solutions in bulk).
    """
    problem = storage.get_problem_by_id(problem_id)
    if problem is None:
        return jsonify({"error": "Problem not found"}), 404

    curated = storage.load_curated_solutions()
    solution = curated.get(problem["title"])

    if solution:
        return jsonify({"available": True, "source": "curated", **solution})

    # No pre-authored solution — let the frontend know so it can offer the
    # "write your own solution / notes" editor instead.
    return jsonify({
        "available": False,
        "source": None,
        "message": (
            "A curated solution isn't pre-loaded for this problem yet. "
            "Use the notes/solution editor below to write and save your own "
            "approach, or look it up on LeetCode using the link above."
        ),
    })


# ---------------------------------------------------------------------------
# API: Metadata helpers (for filter dropdowns)
# ---------------------------------------------------------------------------

@app.route("/api/categories", methods=["GET"])
def get_categories():
    problems = storage.load_problems()
    categories = sorted({p["category"] for p in problems})
    return jsonify(categories)


# ---------------------------------------------------------------------------
# API: Dashboard
# ---------------------------------------------------------------------------

@app.route("/api/stats", methods=["GET"])
def get_stats():
    return jsonify(storage.get_dashboard_stats())


if __name__ == "__main__":
    app.run(debug=True, port=5000)
