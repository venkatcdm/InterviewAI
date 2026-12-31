"""End-to-end smoke test: python samples/qa_flow.py [url]  (app must be running)."""
import re
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8501/"
HERE = Path(__file__).parent
ANSWER = ("First, I used a structured schema in PostgreSQL because consistency matters. Then I added Redis "
          "caching and horizontal scaling with Docker. For example, in my food delivery project the result "
          "was faster responses.")


def shot(page, name):
    """Streamlit scrolls inside its own container, so grow the viewport to fit the content first."""
    height = page.evaluate("Math.max(...[...document.querySelectorAll('[data-testid=stMain], section.main, "
                           "[data-testid=stAppViewContainer]')].map(e => e.scrollHeight), 900)")
    page.set_viewport_size({"width": 1300, "height": min(height + 40, 4000)})
    page.wait_for_timeout(1200)
    page.screenshot(path=str(HERE / name), full_page=True)
    page.set_viewport_size({"width": 1300, "height": 900})


def main():
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch()
        except Exception:
            browser = p.chromium.launch(channel="msedge")
        page = browser.new_page(viewport={"width": 1300, "height": 900})
        page.set_default_timeout(60000)
        page.goto(URL)

        page.get_by_role("tab", name="Create account").wait_for()
        page.wait_for_timeout(1000)
        shot(page, "shot_login.png")
        page.get_by_role("tab", name="Create account").click()
        page.get_by_label("Full name").fill("QA Tester")
        page.get_by_label("Email", exact=False).nth(1).fill(f"qa{int(time.time())}@test.com")
        page.get_by_label("Password (min 6 characters)").fill("secret123")
        page.get_by_role("button", name="Create free account").click()
        page.get_by_text("Ready when you are").wait_for()
        page.wait_for_timeout(800)
        shot(page, "shot_setup.png")
        print("signed up")

        page.locator("input[type=file]").set_input_files(str(HERE / "sample_resume.pdf"))
        page.wait_for_timeout(1500)
        page.get_by_role("button", name=re.compile("Generate my interview")).click()
        page.locator(".qcard").wait_for()
        print("first question:", page.locator(".qcard").inner_text())
        shot(page, "shot_question.png")

        n = page.locator(".stepper .seg").count()
        for i in range(n):
            page.get_by_label(re.compile("Your answer")).fill(ANSWER)
            page.get_by_role("button", name=re.compile("Submit answer")).click()
            page.get_by_text("Ideal answer").first.wait_for()
            if i == 0:
                shot(page, "shot_feedback.png")
            page.get_by_role("button", name=re.compile("Next question|Finish")).click()
            page.wait_for_timeout(1200)
        page.get_by_text("Interview complete").wait_for()
        shot(page, "shot_report.png")
        print("report shown")

        page.get_by_role("button", name=re.compile("View dashboard")).click()
        page.get_by_text("Your progress").wait_for()
        page.wait_for_timeout(3000)
        shot(page, "shot_dashboard.png")
        print("dashboard shown")
        errors = page.locator("[data-testid='stException']").count()
        print("streamlit exceptions:", errors)
        browser.close()
        sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
