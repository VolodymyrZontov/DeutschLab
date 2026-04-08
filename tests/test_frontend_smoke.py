"""Browser-level smoke test for the main frontend flow."""

import subprocess
import time
import unittest
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
BACKEND_URL = "http://127.0.0.1:8000"
FRONTEND_URL = "http://127.0.0.1:5173"


def wait_http_ready(url: str, timeout_sec: float = 15.0) -> None:
    deadline = time.time() + timeout_sec
    last_error = None
    while time.time() < deadline:
        try:
            with urlopen(url, timeout=1.5) as response:
                if 200 <= response.status < 500:
                    return
        except (OSError, URLError) as exc:
            last_error = exc
        time.sleep(0.2)
    raise RuntimeError(f"URL not ready: {url}. Last error: {last_error}")


class FrontendSmokeTests(unittest.TestCase):
    def _start_servers(self):
        backend_process = subprocess.Popen(
            ["python3", "-m", "app.backend.main"],
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        frontend_process = subprocess.Popen(
            ["python3", "-m", "http.server", "5173", "--directory", "app/frontend"],
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        return backend_process, frontend_process

    def test_main_flow_block_to_completion(self) -> None:
        backend_process, frontend_process = self._start_servers()

        try:
            wait_http_ready(f"{BACKEND_URL}/api/trainers")
            wait_http_ready(FRONTEND_URL)

            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(headless=True)
                page = browser.new_page()
                page.goto(FRONTEND_URL, wait_until="networkidle")

                # App shell and trainer tab are visible.
                self.assertTrue(page.locator("#trainer-tabs .tab-btn").first.is_visible())

                # Launch a one-question block for deterministic completion check.
                page.fill("#block-size", "1")
                page.click("#launch-button")
                page.wait_for_selector("#session-panel:not([hidden])")
                page.wait_for_selector("#question-card:not([hidden])")

                # Cannot proceed without checking: click Check with no selections.
                page.click("#question-action-button")
                self.assertIn("Select preposition before checking", page.locator("#question-error").inner_text())
                self.assertEqual(page.locator("#question-action-button").inner_text().strip(), "Check")

                # Disable case check globally and verify case section is hidden.
                page.uncheck("#case-check-toggle")
                self.assertTrue(page.locator("#case-section").is_hidden())
                # Switching launch mode to Drill must not alter active Random session behavior.
                page.check("input[name='mode'][value='drill']")
                self.assertTrue(page.locator("#case-section").is_hidden())

                # Pick one preposition option and check without case.
                page.locator("#preposition-options .option-btn").first.click()
                page.click("#question-action-button")
                page.wait_for_function(
                    "document.querySelector('#question-action-button').innerText.trim() === 'Next'"
                )

                # Toggling case-check after successful check must not reopen question.
                page.check("#case-check-toggle")
                self.assertEqual(page.locator("#question-action-button").inner_text().strip(), "Next")
                page.uncheck("#case-check-toggle")
                self.assertEqual(page.locator("#question-action-button").inner_text().strip(), "Next")

                # Verify refined highlight rules:
                # - always green correct option
                # - red only for wrong selected option
                correct_count = page.locator("#preposition-options .result-correct").count()
                wrong_count = page.locator("#preposition-options .result-wrong").count()
                self.assertGreaterEqual(correct_count, 1)
                self.assertIn(wrong_count, [0, 1])
                self.assertIn("Correct:", page.locator("#feedback-correct-phrase").inner_text())
                self.assertNotEqual(page.locator("#feedback-example-de").inner_text().strip(), "")
                self.assertNotEqual(page.locator("#feedback-example-ru").inner_text().strip(), "")

                # Next on the last question -> completion without auto-restart.
                page.click("#question-action-button")
                page.wait_for_selector("#session-complete:not([hidden])")
                self.assertTrue(page.locator("#session-complete").is_visible())
                self.assertTrue(page.locator("#question-card").is_hidden())

                browser.close()
        finally:
            backend_process.terminate()
            frontend_process.terminate()
            backend_process.wait(timeout=5)
            frontend_process.wait(timeout=5)

    def test_drill_mode_flow_restarts_block_and_locks_controls(self) -> None:
        backend_process, frontend_process = self._start_servers()

        try:
            wait_http_ready(f"{BACKEND_URL}/api/trainers")
            wait_http_ready(FRONTEND_URL)

            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(headless=True)
                page = browser.new_page()
                page.goto(FRONTEND_URL, wait_until="networkidle")

                page.check("input[name='mode'][value='drill']")
                self.assertTrue(page.locator("#problem-mode").is_disabled())
                self.assertTrue(page.locator("#block-size").is_disabled())
                self.assertTrue(page.locator("#case-check-toggle").is_disabled())
                self.assertTrue(page.locator("#case-check-toggle").is_checked())

                page.click("#launch-button")
                page.wait_for_selector("#question-card:not([hidden])")

                for _ in range(5):
                    page.locator("#preposition-options .option-btn").first.click()
                    page.locator("#case-options .option-btn").first.click()
                    page.click("#question-action-button")
                    page.wait_for_function(
                        "document.querySelector('#question-action-button').innerText.trim() === 'Next'"
                    )
                    page.click("#question-action-button")

                page.wait_for_function(
                    "document.querySelector('#question-action-button').innerText.trim() === 'Check'"
                )
                status_text = page.locator("#drill-status").inner_text().strip()
                self.assertIn(status_text, ["Repeat current drill block.", "Moved to next drill block."])
                self.assertTrue(page.locator("#session-complete").is_hidden())
                self.assertTrue(page.locator("#question-card").is_visible())

                browser.close()
        finally:
            backend_process.terminate()
            frontend_process.terminate()
            backend_process.wait(timeout=5)
            frontend_process.wait(timeout=5)


if __name__ == "__main__":
    unittest.main()
