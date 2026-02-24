# Verifying Student Flows ✅

This document explains how to quickly verify common student-facing features locally.

Quick script (already included):

- `scripts/check_student_flow.py` — creates a teacher + student, sample course/subject, attendance, exam, marks, and a quiz; then logs in the test student and fetches:
  - `/dashboard/student/` — student dashboard
  - `/quizzes/student/` and `/quizzes/<id>/` — quizzes list and detail
  - `/attendance/student/` — attendance summary
  - `/enrollment/` and `/enrollment/enroll/<id>/` — course list and enroll flow
  - `/marks/student/` — student marks
  - `/quizzes/student/results/` — quiz results

How to run:

1. From the repository root run:

   ```bash
   python scripts/check_student_flow.py
   ```

2. The script prints status codes and small HTML snippets to confirm each page is reachable.

If you prefer manual checks, run the dev server and visit the URLs above in a browser after creating a user with `role='STUDENT'`.

If anything returns a 500 error, check the template rendering (common cause: invalid template expressions).