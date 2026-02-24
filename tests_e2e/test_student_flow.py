# Requires playwright: pip install playwright pytest-playwright
# and `playwright install` to install browser binaries.

def test_demo_student_enrollment(page):
    # Example Playwright test for demo student... adjust selectors to match UI
    page.goto("http://localhost:8000/login/")
    page.fill('input[name="username"]', 'demo_student')
    page.fill('input[name="password"]', 'pass123')
    page.click('button[type="submit"]')
    # Navigate to courses and enroll into first course
    page.goto("http://localhost:8000/courses/")
    # This is a placeholder; selectors need to be adapted to your templates
    assert page.title()
