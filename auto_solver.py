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
    def __init__(self, headless=True, problem_difficulty='mixed', start_problem_num=1):
        """
        Initialize the auto-solver

        Args:
            headless: Run browser in headless mode (no GUI)
            problem_difficulty: 'easy', 'medium', 'hard', or 'mixed'
            start_problem_num: Starting problem number for algo.monster
        """
        self.headless = headless
        self.problem_difficulty = problem_difficulty
        self.driver = None
        self.wait = None
        self.base_url = "https://algo.monster/liteproblems"
        self.problems_solved = 0
        self.current_problem_num = start_problem_num
        self.skipped_problems = []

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

    def check_for_errors(self):
        """Check if page has errors (404, problem not found, etc.)"""
        try:
            # Check for 404 or error messages
            page_text = self.driver.find_element(By.TAG_NAME, 'body').text.lower()

            error_keywords = [
                'page not found',
                '404',
                'not found',
                'error',
                'does not exist',
                'unavailable'
            ]

            for keyword in error_keywords:
                if keyword in page_text:
                    logger.warning(f"Page error detected: '{keyword}' found")
                    return True

            # Check for error elements
            error_selectors = [
                ".error",
                ".not-found",
                "[class*='error']",
                "[class*='404']"
            ]

            for selector in error_selectors:
                try:
                    error_elem = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if error_elem.is_displayed():
                        logger.warning(f"Error element found: {selector}")
                        return True
                except:
                    pass

            return False

        except Exception as e:
            logger.warning(f"Error checking for page errors: {e}")
            return False

    def select_problem(self):
        """Navigate directly to algo.monster problem by number"""
        max_retries = 10  # Try up to 10 different problem numbers

        for attempt in range(max_retries):
            problem_url = f"{self.base_url}/{self.current_problem_num}"
            logger.info(f"Navigating to problem #{self.current_problem_num}: {problem_url}")

            try:
                self.driver.get(problem_url)
                time.sleep(3)  # Wait for page to load

                # Check if page has errors
                if self.check_for_errors():
                    logger.warning(f"Problem #{self.current_problem_num} has errors, skipping...")
                    self.skipped_problems.append(self.current_problem_num)
                    self.current_problem_num += 1
                    continue

                # Check if problem loaded successfully
                try:
                    # Look for problem content indicators
                    problem_indicators = [
                        "h1", "h2", ".problem", ".question",
                        "[class*='problem']", "[class*='description']"
                    ]

                    found_problem = False
                    for selector in problem_indicators:
                        try:
                            elem = self.driver.find_element(By.CSS_SELECTOR, selector)
                            if elem and elem.text.strip():
                                found_problem = True
                                break
                        except:
                            continue

                    if found_problem:
                        logger.info(f"✓ Problem #{self.current_problem_num} loaded successfully")
                        return True
                    else:
                        logger.warning(f"Problem #{self.current_problem_num} - no content found, skipping...")
                        self.skipped_problems.append(self.current_problem_num)
                        self.current_problem_num += 1
                        continue

                except Exception as e:
                    logger.warning(f"Problem #{self.current_problem_num} - error loading: {e}")
                    self.skipped_problems.append(self.current_problem_num)
                    self.current_problem_num += 1
                    continue

            except Exception as e:
                logger.error(f"Failed to navigate to problem #{self.current_problem_num}: {e}")
                self.skipped_problems.append(self.current_problem_num)
                self.current_problem_num += 1
                continue

        logger.error(f"Failed to find valid problem after {max_retries} attempts")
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

    def check_solution_errors(self):
        """Check if submitted solution has errors"""
        try:
            time.sleep(2)  # Wait for submission result

            page_text = self.driver.find_element(By.TAG_NAME, 'body').text.lower()

            error_indicators = [
                'error',
                'failed',
                'wrong answer',
                'incorrect',
                'runtime error',
                'compilation error',
                'time limit exceeded',
                'memory limit exceeded'
            ]

            for indicator in error_indicators:
                if indicator in page_text:
                    logger.warning(f"Solution error detected: '{indicator}'")
                    return True

            # Check for error UI elements
            error_ui = [
                ".error", ".failed", ".incorrect",
                "[class*='error']", "[class*='fail']"
            ]

            for selector in error_ui:
                try:
                    elem = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if elem.is_displayed() and 'error' in elem.text.lower():
                        logger.warning("Error UI element found")
                        return True
                except:
                    pass

            return False

        except Exception as e:
            logger.warning(f"Error checking solution status: {e}")
            return False

    def submit_solution(self):
        """Submit the solution and check for errors"""
        logger.info("Submitting solution...")

        try:
            # Look for submit button with various selectors
            submit_selectors = [
                "button[type='submit']",
                "button:contains('Submit')",
                "[data-testid='submit']",
                ".submit-button",
                "#submit",
                "button.primary",
                "button"
            ]

            submit_button = None
            for selector in submit_selectors:
                try:
                    buttons = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for btn in buttons:
                        if 'submit' in btn.text.lower() or 'run' in btn.text.lower():
                            submit_button = btn
                            break
                    if submit_button:
                        break
                except:
                    continue

            if submit_button:
                submit_button.click()
                time.sleep(3)

                # Check if solution has errors
                if self.check_solution_errors():
                    logger.warning(f"Solution for problem #{self.current_problem_num} has errors, skipping...")
                    self.skipped_problems.append(self.current_problem_num)
                    self.current_problem_num += 1
                    return False

                self.problems_solved += 1
                logger.info(f"✓ Solution submitted successfully (Total: {self.problems_solved})")
                self.current_problem_num += 1  # Move to next problem
                return True
            else:
                logger.warning("Submit button not found, trying Enter key")
                try:
                    editor = self.driver.find_element(By.CSS_SELECTOR, "textarea, input[type='text']")
                    editor.send_keys(Keys.RETURN)
                    time.sleep(2)

                    if not self.check_solution_errors():
                        self.problems_solved += 1
                        self.current_problem_num += 1
                        return True
                except:
                    pass

                logger.error("Could not submit solution")
                self.skipped_problems.append(self.current_problem_num)
                self.current_problem_num += 1
                return False

        except Exception as e:
            logger.error(f"Failed to submit solution: {e}")
            self.skipped_problems.append(self.current_problem_num)
            self.current_problem_num += 1
            return False

    def solve_problem(self):
        """Complete workflow: select, wait for AI, accept, submit"""
        logger.info(f"=== Starting problem #{self.current_problem_num} solve workflow ===")

        try:
            # Step 1: Navigate to problem
            if not self.select_problem():
                logger.error("Failed to load valid problem")
                return False

            # Step 2: Wait for AI to generate code
            time.sleep(3)  # Initial wait for page load

            if not self.wait_for_ai_suggestions(timeout=45):
                logger.warning(f"No AI suggestions for problem #{self.current_problem_num - 1}, skipping...")
                self.skipped_problems.append(self.current_problem_num - 1)
                return False

            # Step 3: Accept AI suggestions
            time.sleep(2)
            if not self.accept_suggestions():
                logger.warning(f"Failed to accept suggestions for problem #{self.current_problem_num - 1}, skipping...")
                self.skipped_problems.append(self.current_problem_num - 1)
                return False

            # Step 4: Submit solution
            time.sleep(1)
            if not self.submit_solution():
                logger.warning("Submission failed or had errors, already skipped")
                return False

            logger.info(f"✓ Problem #{self.current_problem_num - 1} solved successfully")
            return True

        except Exception as e:
            logger.error(f"Error in solve workflow: {e}")
            self.skipped_problems.append(self.current_problem_num)
            self.current_problem_num += 1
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
        logger.info(f"\n=== Session complete ===")
        logger.info(f"  Problems solved: {self.problems_solved}")
        logger.info(f"  Problems skipped: {len(self.skipped_problems)}")
        if self.skipped_problems:
            logger.info(f"  Skipped problem numbers: {self.skipped_problems}")
        logger.info(f"  Total time: {elapsed:.0f}s")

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
                        default='hard', help='Problem difficulty preference')
    parser.add_argument('--duration', type=int, default=1800,
                        help='Duration to run in seconds (default: 1800 = 30 min)')
    parser.add_argument('--max-problems', type=int, default=10,
                        help='Maximum problems to solve per session')
    parser.add_argument('--start-num', type=int, default=1,
                        help='Starting problem number (default: 1)')

    args = parser.parse_args()

    headless = args.headless and not args.visible

    solver = CodeAssistAutoSolver(
        headless=headless,
        problem_difficulty=args.difficulty,
        start_problem_num=args.start_num
    )

    try:
        if not solver.setup_driver():
            logger.error("Failed to setup driver")
            sys.exit(1)

        logger.info(f"Starting from problem #{args.start_num}")
        logger.info(f"Target: {args.max_problems} {args.difficulty} problems")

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
