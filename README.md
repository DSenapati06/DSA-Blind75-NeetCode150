# DSA Tracker — Blind 75 & NeetCode 150

A lightweight, local-first web app for tracking your progress through the
**Blind 75** and **NeetCode 150** problem lists. No database, no login —
just Flask, a JSON file, and vanilla JS.

## Features

- **149 curated problems** (Blind 75 + NeetCode 150) with exact LeetCode
  titles, problem numbers, official URLs, category, and difficulty.
- **Progress tracking**: mark each problem Not Started / In Progress / Solved,
  log the date solved, and write personal notes — all saved to `data/progress.json`.
- **Search & filter**: by title, LeetCode number, category, difficulty,
  status, and list (Blind 75 / NeetCode 150).
- **Dashboard**: total/solved/remaining counts, completion %, progress bars,
  daily solving streak, recently solved list, category-wise breakdown.
- **Solution tab**: in-depth, hand-written Java solutions (explanation, dry
  run, time/space complexity, alternatives, key concepts, common mistakes)
  for a curated set of classic problems — plus a built-in editor so you can
  write and save your own solution/notes for any problem.
- **Dark/light mode**, responsive sidebar layout, mobile-friendly.

## Why not all 225 solutions?

LeetCode problem statements are copyrighted, and embedding fully-written
solutions for every single problem would make this project huge and hard to
maintain. Instead:

- Every problem stores its **exact title and official LeetCode URL** —
  click through any time to read the problem statement or reference solution.
- A representative set of ~17 problems across every major pattern (arrays,
  two pointers, sliding window, stacks, binary search, linked lists, trees,
  graphs, DP, backtracking) ship with full, in-depth Java solution guides
  as a template for what "good notes" look like.
- For every other problem, the app gives you a **notes/solution editor**
  right in the UI to write your own approach — this is also just better for
  actually learning the material.

You can extend `data/solutions.json` at any time to add more curated
solutions using the same structure (see below).

## Tech Stack

- **Backend**: Python 3 + Flask (REST API)
- **Frontend**: HTML5, CSS3, vanilla JavaScript (Fetch API) — no frameworks
- **Storage**: a single `data/progress.json` file — no SQL, no server database

## Project Structure

```
dsa-tracker/
├── app.py                  # Flask app & REST routes
├── storage.py               # File I/O + business logic (filtering, stats, streak)
├── requirements.txt
├── README.md
├── data/
│   ├── problems.json        # Static catalog: titles, numbers, urls, category, difficulty, tags
│   ├── progress.json        # Your progress — created/updated automatically
│   ├── solutions.json       # Curated Java solution guides (title -> solution)
│   └── seed_problems.py     # Script that generated problems.json (safe to re-run)
├── templates/
│   └── index.html           # Single-page app shell
└── static/
    ├── css/style.css
    └── js/app.js
```

## Setup & Run

Requirements: Python 3.8+

```bash
cd dsa-tracker
pip install -r requirements.txt
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

That's it — no build step, no database setup, no environment variables.

## How progress is stored

`data/progress.json` is a plain JSON object keyed by problem id:

```json
{
  "1": {
    "status": "Solved",
    "date_solved": "2026-08-01",
    "notes": "Classic hashmap complement trick.",
    "user_solution": "class Solution { ... }"
  }
}
```

Marking a problem "Solved" automatically stamps today's date if you don't
provide one. Delete `data/progress.json` (or reset its contents to `{}`) at
any time to start fresh — the app will recreate it as needed.

## REST API Reference

| Method | Endpoint                          | Description                                      |
|--------|------------------------------------|---------------------------------------------------|
| GET    | `/api/problems`                    | List problems. Query params: `search`, `category`, `difficulty`, `status`, `list` |
| GET    | `/api/problems/<id>`               | Get a single problem merged with its progress     |
| PUT    | `/api/problems/<id>`               | Update `status`, `date_solved`, `notes`, `user_solution` |
| GET    | `/api/problems/<id>/solution`      | Get the curated solution guide (if available)     |
| GET    | `/api/categories`                  | List of distinct problem categories               |
| GET    | `/api/stats`                       | Dashboard statistics (streak, completion, etc.)   |

## Adding your own curated solutions

Add an entry to `data/solutions.json` keyed by the **exact problem title**
(matching `data/problems.json`):

```json
"Merge Two Sorted Lists": {
  "code": "class Solution { ... }",
  "explanation": ["Step 1...", "Step 2..."],
  "dry_run": "list1=[1,2,4], list2=[1,3,4] -> ...",
  "time_complexity": "O(n + m)",
  "space_complexity": "O(1)",
  "alternatives": ["Recursive approach..."],
  "key_concepts": ["Linked lists", "Dummy node technique"],
  "common_mistakes": ["Forgetting to advance both pointers..."]
}
```

No restart needed for data changes — problems and solutions are read fresh
on every API call, so progress.json edits and problems.json/solutions.json
edits both take effect immediately (just refresh the page).

## Notes on the problem list

The 149-problem catalog was compiled by hand to match the well-known public
Blind 75 and NeetCode 150 roadmaps as closely as possible, tagged so each
problem can belong to either or both lists. A handful of NeetCode problems
originate on LintCode rather than LeetCode (e.g. *Meeting Rooms*, *Alien
Dictionary*) — these are marked with their LintCode link instead since they
have no official LeetCode number. If you spot a discrepancy versus the
current official lists, feel free to edit `data/problems.json` (or
`data/seed_problems.py` and re-run it) directly.


## 🚀 How to Run

1. Clone the repository:
   ```bash
   git clone <repository-url>
   ```

2. Navigate to the project directory:
   ```bash
   cd neetcode-blind75-tracker
   ```

3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Start the Flask application:
   ```bash
   python app.py
   ```

5. Open your browser and visit:
   ```
   http://127.0.0.1:5000
   ```

