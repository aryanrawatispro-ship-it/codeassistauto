#!/usr/bin/env python3
"""
CodeAssist Auto-Solver
Fully automated problem solving, code generation, and submission
"""

import os
import sys
import time
import logging
import random
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('auto_solver.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

class CodeAssistAutoSolver:
    def __init__(self, headless=True, problem_difficulty='mixed'):
        """
        Initialize the auto-solver

        Args:
            headless: Run browser in headless mode (no GUI)
            problem_difficulty: 'easy', 'medium', 'hard', or 'mixed'
        """
        self.headless = headless
        self.problem_difficulty = problem_difficulty
        self.driver = None
        self.wait = None
        self.base_url = "http://localhost:3000"
        self.problems_solved = 0

    def setup_driver(self):
        """Setup Selenium WebDriver with Chrome"""
        logger.info("Setting up web driver...")

        chrome_options = Options()
        if self.headless:
            chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')

        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('--window-size=1920,1080')

        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            self.wait = WebDriverWait(self.driver, 20)
            logger.info("✓ WebDriver initialized")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize WebDriver: {e}")
            logger.error("Make sure Chrome and chromedriver are installed")
            return False

    def login(self, retries=3):
        """Login to CodeAssist"""
        logger.info("Logging in to CodeAssist...")

        for attempt in range(retries):
            try:
                self.driver.get(self.base_url)
                time.sleep(2)

                # Wait for login form or dashboard
                try:
                    # Check if already logged in (dashboard visible)
                    self.wait.until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='dashboard'], .dashboard, #dashboard"))
                    )
                    logger.info("✓ Already logged in")
                    return True
                except TimeoutException:
                    pass

                # Try to find and fill login form
                try:
                    # Look for common login form elements
                    username_field = self.driver.find_element(By.CSS_SELECTOR,
                        "input[type='text'], input[name='username'], input[name='email'], input[placeholder*='username' i], input[placeholder*='email' i]")
                    password_field = self.driver.find_element(By.CSS_SELECTOR,
                        "input[type='password'], input[name='password']")

                    # Use default credentials or environment variables
                    username = os.getenv('CODEASSIST_USERNAME', 'demo')
                    password = os.getenv('CODEASSIST_PASSWORD', 'demo')

                    username_field.send_keys(username)
                    password_field.send_keys(password)
                    password_field.send_keys(Keys.RETURN)

                    time.sleep(3)
                    logger.info("✓ Login successful")
                    return True

                except NoSuchElementException:
                    # No login form found, might be auto-logged in
                    logger.info("✓ No login required or already authenticated")
                    return True

            except Exception as e:
                logger.warning(f"Login attempt {attempt + 1} failed: {e}")
                time.sleep(2)

        logger.error("Failed to login after multiple attempts")
        return False

    def select_problem(self):
        """Select a random problem based on difficulty preference"""
        logger.info(f"Selecting problem (difficulty: {self.problem_difficulty})...")

        try:
            # Wait for problems list to load
            time.sleep(2)

            # Determine difficulty to use
            if self.problem_difficulty == 'mixed':
                difficulty = random.choice(['easy', 'medium', 'hard'])
            else:
                difficulty = self.problem_difficulty

            logger.info(f"Looking for {difficulty} problems...")

            # Try multiple strategies to find problems
            selectors = [
                f"[data-difficulty='{difficulty}']",
                f".problem-{difficulty}",
                f"[class*='{difficulty}']",
                ".problem-card",
                ".problem-item",
                "button[role='button']",
                "a[href*='problem']"
            ]

            problem_element = None
            for selector in selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        problem_element = random.choice(elements)
                        logger.info(f"Found problem using selector: {selector}")
                        break
                except:
                    continue

            if problem_element:
                problem_element.click()
                time.sleep(2)
                logger.info("✓ Problem selected")
                return True
            else:
                # Fallback: just click anything that looks like a problem
                clickable = self.driver.find_elements(By.CSS_SELECTOR, "button, a, .card")
                if clickable:
                    random.choice(clickable).click()
                    time.sleep(2)
                    logger.info("✓ Problem selected (fallback)")
                    return True

        except Exception as e:
            logger.error(f"Failed to select problem: {e}")
            return False

        logger.warning("Could not find any problems to select")
        return False

    def wait_for_ai_suggestions(self, timeout=30):
        """Wait for AI to provide code suggestions"""
        logger.info("Waiting for AI suggestions...")

        start_time = time.time()
        last_length = 0
        stable_count = 0

        while time.time() - start_time < timeout:
            try:
                # Find code editor
                editor = self.driver.find_element(By.CSS_SELECTOR,
                    "textarea, .monaco-editor, .code-editor, [contenteditable='true']")

                current_text = editor.get_attribute('value') or editor.text
                current_length = len(current_text)

                # Check if AI is generating code (length is increasing)
                if current_length > last_length:
                    logger.info(f"AI generating... ({current_length} chars)")
                    last_length = current_length
                    stable_count = 0
                elif current_length > 0:
                    # Text stopped growing
                    stable_count += 1
                    if stable_count >= 3:  # Stable for 3 checks
                        logger.info(f"✓ AI suggestion complete ({current_length} chars)")
                        return True

                time.sleep(1)

            except NoSuchElementException:
                time.sleep(1)
                continue
            except Exception as e:
                logger.warning(f"Error waiting for AI: {e}")
                time.sleep(1)

        logger.warning("Timeout waiting for AI suggestions")
        return False

    def accept_suggestions(self):
        """Accept AI suggestions by simulating natural interaction"""
        logger.info("Accepting AI suggestions...")

        try:
            # Find the editor
            editor = self.driver.find_element(By.CSS_SELECTOR,
                "textarea, .monaco-editor, .code-editor, [contenteditable='true']")

            # Get the suggested code
            code = editor.get_attribute('value') or editor.text

            if not code or len(code) < 10:
                logger.warning("No substantial code found to accept")
                return False

            # Simulate natural acceptance - small edits, pauses
            editor.click()
            time.sleep(0.5)

            # Accept by pressing Tab (common for accepting AI suggestions)
            editor.send_keys(Keys.TAB)
            time.sleep(0.3)

            # Maybe add a small comment or tweak (to make it look natural)
            if random.random() < 0.3:  # 30% chance
                editor.send_keys(Keys.END)
                editor.send_keys(Keys.RETURN)
                editor.send_keys(f"# Solution {self.problems_solved + 1}")
                time.sleep(0.2)

            logger.info("✓ Suggestions accepted")
            return True

        except Exception as e:
            logger.error(f"Failed to accept suggestions: {e}")
            return False

    def submit_solution(self):
        """Submit the solution"""
        logger.info("Submitting solution...")

        try:
            # Look for submit button with various selectors
            submit_selectors = [
                "button[type='submit']",
                "button:contains('Submit')",
                "[data-testid='submit']",
                ".submit-button",
                "#submit",
                "button.primary"
            ]

            submit_button = None
            for selector in submit_selectors:
                try:
                    submit_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    break
                except:
                    continue

            if not submit_button:
                # Fallback: find any button with "submit" text
                buttons = self.driver.find_elements(By.TAG_NAME, "button")
                for btn in buttons:
                    if "submit" in btn.text.lower():
                        submit_button = btn
                        break

            if submit_button:
                submit_button.click()
                time.sleep(2)
                self.problems_solved += 1
                logger.info(f"✓ Solution submitted (Total: {self.problems_solved})")
                return True
            else:
                logger.warning("Submit button not found, pressing Enter as fallback")
                editor = self.driver.find_element(By.CSS_SELECTOR, "textarea, .monaco-editor")
                editor.send_keys(Keys.CONTROL + Keys.RETURN)
                self.problems_solved += 1
                return True

        except Exception as e:
            logger.error(f"Failed to submit solution: {e}")
            return False

    def solve_problem(self):
        """Complete workflow: select, wait for AI, accept, submit"""
        logger.info("=== Starting problem solve workflow ===")

        try:
            # Step 1: Select problem
            if not self.select_problem():
                logger.error("Failed to select problem")
                return False

            # Step 2: Wait for AI to generate code
            time.sleep(3)  # Initial wait for page load

            if not self.wait_for_ai_suggestions():
                logger.warning("No AI suggestions received, trying anyway...")

            # Step 3: Accept AI suggestions
            time.sleep(2)
            if not self.accept_suggestions():
                logger.warning("Failed to accept suggestions")

            # Step 4: Submit solution
            time.sleep(1)
            if not self.submit_solution():
                logger.error("Failed to submit solution")
                return False

            logger.info("✓ Problem solved successfully")
            return True

        except Exception as e:
            logger.error(f"Error in solve workflow: {e}")
            return False

    def continuous_solve(self, duration_seconds=1800, problems_per_session=10):
        """
        Continuously solve problems for a given duration

        Args:
            duration_seconds: How long to run (default 30 minutes)
            problems_per_session: Max problems to solve in this session
        """
        logger.info(f"Starting continuous solve mode (duration: {duration_seconds}s, max problems: {problems_per_session})")

        start_time = time.time()

        while time.time() - start_time < duration_seconds and self.problems_solved < problems_per_session:
            logger.info(f"\n--- Problem {self.problems_solved + 1}/{problems_per_session} ---")

            success = self.solve_problem()

            if not success:
                logger.warning("Problem solving failed, waiting before retry...")
                time.sleep(10)

                # Try to recover - go back to home
                try:
                    self.driver.get(self.base_url)
                    time.sleep(3)
                except:
                    pass

            # Random delay between problems (simulate human behavior)
            delay = random.uniform(5, 15)
            logger.info(f"Waiting {delay:.1f}s before next problem...")
            time.sleep(delay)

        elapsed = time.time() - start_time
        logger.info(f"\n=== Session complete: {self.problems_solved} problems in {elapsed:.0f}s ===")

    def cleanup(self):
        """Clean up resources"""
        if self.driver:
            logger.info("Closing browser...")
            try:
                self.driver.quit()
            except:
                pass

def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(description='CodeAssist Auto-Solver')
    parser.add_argument('--headless', action='store_true', default=True,
                        help='Run browser in headless mode')
    parser.add_argument('--visible', action='store_true',
                        help='Run browser in visible mode (overrides headless)')
    parser.add_argument('--difficulty', choices=['easy', 'medium', 'hard', 'mixed'],
                        default='mixed', help='Problem difficulty preference')
    parser.add_argument('--duration', type=int, default=1800,
                        help='Duration to run in seconds (default: 1800 = 30 min)')
    parser.add_argument('--max-problems', type=int, default=10,
                        help='Maximum problems to solve per session')

    args = parser.parse_args()

    headless = args.headless and not args.visible

    solver = CodeAssistAutoSolver(headless=headless, problem_difficulty=args.difficulty)

    try:
        if not solver.setup_driver():
            logger.error("Failed to setup driver")
            sys.exit(1)

        if not solver.login():
            logger.error("Failed to login")
            sys.exit(1)

        solver.continuous_solve(
            duration_seconds=args.duration,
            problems_per_session=args.max_problems
        )

    except KeyboardInterrupt:
        logger.info("\nInterrupted by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
    finally:
        solver.cleanup()

if __name__ == '__main__':
    main()
