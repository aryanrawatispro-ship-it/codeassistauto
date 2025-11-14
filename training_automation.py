#!/usr/bin/env python3
"""
CodeAssist Training Automation
Automates the training cycle by managing the run.py process and triggering training at intervals
"""

import os
import sys
import time
import signal
import subprocess
import logging
from pathlib import Path
from datetime import datetime

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('training_automation.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

class CodeAssistAutomation:
    def __init__(self, config_file='.env'):
        self.config = self.load_config(config_file)
        self.process = None
        self.cycle_count = 0
        self.codeassist_dir = Path('codeassist')

        if not self.codeassist_dir.exists():
            logger.error("CodeAssist directory not found. Please run setup.sh first.")
            sys.exit(1)

    def load_config(self, config_file):
        """Load configuration from .env file"""
        config = {
            'training_interval': 1800,  # 30 minutes default
            'max_cycles': 10,
            'auto_upload': True,
            'huggingface_token': os.getenv('HUGGINGFACE_TOKEN', ''),
            'full_automation': False,  # Auto-solve problems
            'problem_difficulty': 'mixed',  # easy, medium, hard, or mixed
            'max_problems_per_cycle': 10  # Max problems to solve per cycle
        }

        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if '=' in line and not line.startswith('#'):
                        key, value = line.split('=', 1)
                        key = key.strip().lower()
                        value = value.strip()

                        if key == 'training_interval':
                            config['training_interval'] = int(value)
                        elif key == 'max_training_cycles':
                            config['max_cycles'] = int(value)
                        elif key == 'auto_upload':
                            config['auto_upload'] = value.lower() == 'true'
                        elif key == 'huggingface_token':
                            config['huggingface_token'] = value
                        elif key == 'full_automation':
                            config['full_automation'] = value.lower() == 'true'
                        elif key == 'problem_difficulty':
                            config['problem_difficulty'] = value
                        elif key == 'max_problems_per_cycle':
                            config['max_problems_per_cycle'] = int(value)

        # Set environment variable for subprocess
        if config['huggingface_token']:
            os.environ['HUGGINGFACE_TOKEN'] = config['huggingface_token']

        return config

    def start_codeassist(self):
        """Start the CodeAssist process"""
        logger.info("Starting CodeAssist...")

        try:
            # Change to codeassist directory
            os.chdir(self.codeassist_dir)

            # Start the process
            self.process = subprocess.Popen(
                ['uv', 'run', 'run.py'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
                universal_newlines=True
            )

            logger.info(f"CodeAssist started (PID: {self.process.pid})")

            # Start output monitoring in background
            import threading
            threading.Thread(target=self.monitor_output, daemon=True).start()

            return True

        except Exception as e:
            logger.error(f"Failed to start CodeAssist: {e}")
            return False

    def monitor_output(self):
        """Monitor process output and log it"""
        if not self.process:
            return

        try:
            for line in self.process.stdout:
                if line.strip():
                    logger.info(f"[CodeAssist] {line.strip()}")

            for line in self.process.stderr:
                if line.strip():
                    logger.warning(f"[CodeAssist Error] {line.strip()}")
        except Exception as e:
            logger.error(f"Error monitoring output: {e}")

    def trigger_training(self):
        """Trigger training by sending SIGINT (Ctrl+C) to the process"""
        if not self.process or self.process.poll() is not None:
            logger.warning("Process is not running, cannot trigger training")
            return False

        logger.info("Triggering training cycle...")
        self.cycle_count += 1

        try:
            # Send SIGINT (Ctrl+C) to the process
            self.process.send_signal(signal.SIGINT)

            # Wait for process to finish training
            logger.info("Waiting for training to complete...")
            return_code = self.process.wait(timeout=600)  # 10 minute timeout

            logger.info(f"Training cycle {self.cycle_count} completed (exit code: {return_code})")

            # Go back to parent directory
            os.chdir('..')

            return True

        except subprocess.TimeoutExpired:
            logger.error("Training timeout - process may be stuck")
            self.process.kill()
            return False
        except Exception as e:
            logger.error(f"Error triggering training: {e}")
            return False

    def run_auto_solver(self):
        """Run the auto-solver to solve problems automatically"""
        logger.info("Starting auto-solver...")

        try:
            # Import and run auto_solver
            import auto_solver

            solver = auto_solver.CodeAssistAutoSolver(
                headless=True,
                problem_difficulty=self.config.get('problem_difficulty', 'mixed')
            )

            # Setup driver
            if not solver.setup_driver():
                logger.error("Failed to setup auto-solver driver")
                return False

            # Login
            time.sleep(5)  # Wait for CodeAssist to be fully ready
            if not solver.login():
                logger.warning("Auto-solver login failed, continuing anyway...")

            # Run continuous solving
            solver.continuous_solve(
                duration_seconds=self.config['training_interval'],
                problems_per_session=self.config.get('max_problems_per_cycle', 10)
            )

            # Cleanup
            solver.cleanup()

            return True

        except Exception as e:
            logger.error(f"Auto-solver error: {e}")
            return False

    def run_cycle(self):
        """Run a single training cycle"""
        logger.info(f"=== Starting Training Cycle {self.cycle_count + 1} ===")

        # Start CodeAssist
        if not self.start_codeassist():
            return False

        # Wait for CodeAssist to be ready
        logger.info("Waiting for CodeAssist to initialize...")
        time.sleep(10)

        # Run auto-solver if full automation is enabled
        if self.config.get('full_automation', False):
            logger.info(f"Full automation enabled - auto-solving problems for {self.config['training_interval']} seconds...")

            # Run auto-solver in parallel with CodeAssist
            import threading
            solver_thread = threading.Thread(target=self.run_auto_solver, daemon=False)
            solver_thread.start()

            # Wait for auto-solver to complete or timeout
            solver_thread.join(timeout=self.config['training_interval'] + 60)

        else:
            # Manual mode - just wait
            logger.info(f"Manual mode - waiting {self.config['training_interval']} seconds...")
            logger.info("You can now use CodeAssist at http://localhost:3000")
            time.sleep(self.config['training_interval'])

        # Trigger training
        success = self.trigger_training()

        return success

    def run(self):
        """Main automation loop"""
        logger.info("=== CodeAssist Training Automation Started ===")
        logger.info(f"Configuration:")
        logger.info(f"  Training Interval: {self.config['training_interval']} seconds")
        logger.info(f"  Max Cycles: {self.config['max_cycles']} (0 = infinite)")
        logger.info(f"  Auto Upload: {self.config['auto_upload']}")
        logger.info(f"  Full Automation: {self.config.get('full_automation', False)}")
        if self.config.get('full_automation'):
            logger.info(f"  Problem Difficulty: {self.config.get('problem_difficulty', 'mixed')}")
            logger.info(f"  Max Problems/Cycle: {self.config.get('max_problems_per_cycle', 10)}")
        logger.info("")

        try:
            while True:
                # Check if we've reached max cycles
                if self.config['max_cycles'] > 0 and self.cycle_count >= self.config['max_cycles']:
                    logger.info(f"Reached maximum training cycles ({self.config['max_cycles']})")
                    break

                # Run a training cycle
                success = self.run_cycle()

                if not success:
                    logger.warning("Training cycle failed, waiting before retry...")
                    time.sleep(60)  # Wait 1 minute before retry

                # Small pause between cycles
                if self.config['max_cycles'] == 0 or self.cycle_count < self.config['max_cycles']:
                    logger.info("Waiting 30 seconds before next cycle...")
                    time.sleep(30)

        except KeyboardInterrupt:
            logger.info("\nAutomation interrupted by user")
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
        finally:
            self.cleanup()

        logger.info(f"=== Automation Complete - {self.cycle_count} cycles completed ===")

    def cleanup(self):
        """Clean up resources"""
        if self.process and self.process.poll() is None:
            logger.info("Stopping CodeAssist process...")
            try:
                self.process.terminate()
                self.process.wait(timeout=10)
            except:
                self.process.kill()

        # Return to original directory
        try:
            os.chdir('..')
        except:
            pass

def main():
    automation = CodeAssistAutomation()
    automation.run()

if __name__ == '__main__':
    main()
