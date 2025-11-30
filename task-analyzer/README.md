# Smart Task Analyzer

This is a minimal implementation of the Smart Task Analyzer assignment. It includes a small Django backend that evaluates and scores tasks, and a tiny frontend to paste tasks and request analysis.

Overview

- Backend: Django app `tasks` with a scoring algorithm in `tasks/scoring.py`.
- API endpoints: `POST /api/tasks/analyze/` and `GET /api/tasks/suggest/`.
- Frontend: static HTML/CSS/JS in `frontend/` for quick local testing.

Quick setup

1. Create and activate a venv, install dependencies:

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

2. Run migrations and start server:

```powershell
python manage.py migrate
python manage.py runserver
```

3. Open `frontend/index.html` in your browser (or use the server and configure static files).

API

- POST `/api/tasks/analyze/`

  - Body: JSON list of tasks or `{ "tasks": [...] }`.
  - Optional `strategy` query parameter or field (values: `smart_balance`, `fastest_wins`, `high_impact`, `deadline_driven`).
  - Returns sorted tasks with `score` and `explanation` and a `circular_dependencies` flag.

- GET `/api/tasks/suggest/?tasks=<json-array>`
  - Returns top 3 suggestions and brief explanations.

Algorithm (summary)

The scoring algorithm balances four factors: urgency, importance, effort, and dependencies.

- Urgency: computed from `due_date`. Overdue tasks receive a large boost to force immediate attention. Near-term due dates get progressively lower boosts.
- Importance: user-provided integer (1-10). It's multiplied by a factor to make importance a core signal.
- Effort: small tasks receive a "quick win" bonus; very large tasks receive a slight penalty. The `fastest_wins` strategy magnifies the small-task boost.
- Dependencies: tasks that block other tasks (i.e., other tasks list them in their `dependencies`) receive a boost proportional to how many tasks they unblock.

The implementation is intentionally simple and conservative: it uses fixed weights chosen to surface overdue and important tasks first while letting short tasks surface as quick wins.

Design decisions & trade-offs

- Simplicity: fixed weights are easy to reason about in an interview-style assignment. In production you'd expose weights as configurable settings or add a small UI for user preferences.
- Dependencies: we perform a basic count of how many times a task is referenced. This assumes tasks include stable `id` or unique `title` values.
- Circular dependencies: the system detects cycles and reports `circular_dependencies` in the analyze response, but continues to score tasks. A full UX would visualize cycles.

Tests

Run unit tests for the scoring algorithm:

```powershell
python -m unittest tasks.tests
```

Next steps / improvements

- Add serializers and use Django REST Framework for richer validation.
- Persist tasks to the database and add CRUD views.
- Improve frontend with nicer styling and form-based task creation.
- Add more unit tests and edge-case handling (invalid date formats, localization, timezones).
