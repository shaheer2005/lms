End-to-end tests (Playwright)

Recommended setup:

1. pip install playwright pytest-playwright
2. playwright install
3. Add Playwright tests under `tests_e2e/` and run `pytest -q`.

Example test skeleton is `tests_e2e/test_student_flow.py` (login + walk through enrollment). Adjust selectors to match templates.
