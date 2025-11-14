# Full Automation Mode Guide

This guide explains how to use the **full automation mode** which automatically solves coding problems without any manual intervention.

## ⚠️ Important Disclaimer

**Full automation mode will:**
- Automatically select and solve coding problems
- Submit solutions without human review
- Generate training data from AI-to-AI interactions (not human edits)

**Considerations:**
- The model learns from AI suggestions, not your personal coding style
- May violate terms of service of some coding challenge platforms
- Best used for rapid data generation, not personalized learning
- Results may be less representative of real human coding patterns

## How It Works

```
┌──────────────────────────────────────┐
│  CodeAssist Starts                   │
│  (localhost:3000 available)          │
└────────────┬─────────────────────────┘
             │
             ▼
┌──────────────────────────────────────┐
│  Auto-Solver Launches (Selenium)     │
│  - Opens browser (headless)          │
│  - Logs into CodeAssist              │
└────────────┬─────────────────────────┘
             │
             ▼
┌──────────────────────────────────────┐
│  Continuous Problem Solving Loop:    │
│  1. Select random problem            │
│  2. Wait for AI code suggestions     │
│  3. Accept suggestions (Tab key)     │
│  4. Submit solution                  │
│  5. Repeat until time limit          │
└────────────┬─────────────────────────┘
             │
             ▼
┌──────────────────────────────────────┐
│  Training Triggers Automatically     │
│  - Model learns from interactions    │
│  - Uploads to HuggingFace            │
└──────────────────────────────────────┘
```

## Setup

### 1. Install Additional Dependencies

#### Install Python packages:
```bash
pip3 install -r requirements.txt
```

This installs:
- `selenium` - Web browser automation
- `webdriver-manager` - Automatic driver management

#### Install Chrome/Chromium:

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install chromium-browser chromium-chromedriver
```

**macOS:**
```bash
brew install --cask google-chrome
brew install chromedriver
```

**Fedora:**
```bash
sudo dnf install chromium chromedriver
```

### 2. Configure Full Automation

Run the configuration wizard:
```bash
./configure.sh
```

When prompted:
```
Enable full automation (auto-solve problems)? true
Problem difficulty (easy/medium/hard/mixed): mixed
Max problems per cycle: 10
```

Or manually edit `.env`:
```bash
FULL_AUTOMATION=true
PROBLEM_DIFFICULTY=mixed    # or easy, medium, hard
MAX_PROBLEMS_PER_CYCLE=10
```

### 3. Run Full Automation

```bash
./run_automation.sh
```

## Configuration Options

### `FULL_AUTOMATION`
- **Values:** `true` / `false`
- **Default:** `false`
- **Description:** Enable/disable auto-solving

### `PROBLEM_DIFFICULTY`
- **Values:** `easy`, `medium`, `hard`, `mixed`
- **Default:** `mixed`
- **Description:** Which difficulty problems to attempt
  - `easy` - Only easy problems
  - `medium` - Only medium problems
  - `hard` - Only hard problems
  - `mixed` - Random selection from all difficulties

### `MAX_PROBLEMS_PER_CYCLE`
- **Type:** Integer
- **Default:** `10`
- **Description:** Maximum problems to solve per training cycle
- **Note:** May solve fewer if training interval is reached first

## Usage Examples

### Example 1: Rapid Easy Problems

Best for quick training iterations:

```bash
# .env configuration
FULL_AUTOMATION=true
PROBLEM_DIFFICULTY=easy
MAX_PROBLEMS_PER_CYCLE=20
TRAINING_INTERVAL=600  # 10 minutes
MAX_TRAINING_CYCLES=5
```

**Result:** Solves ~20 easy problems in 10 minutes, trains, repeats 5 times

### Example 2: Mixed Difficulty Marathon

For comprehensive training data:

```bash
# .env configuration
FULL_AUTOMATION=true
PROBLEM_DIFFICULTY=mixed
MAX_PROBLEMS_PER_CYCLE=15
TRAINING_INTERVAL=1800  # 30 minutes
MAX_TRAINING_CYCLES=0   # Infinite
```

**Result:** Continuous problem solving with mixed difficulties

### Example 3: Hard Problems Only

Focus on complex code generation:

```bash
# .env configuration
FULL_AUTOMATION=true
PROBLEM_DIFFICULTY=hard
MAX_PROBLEMS_PER_CYCLE=5
TRAINING_INTERVAL=1200  # 20 minutes
MAX_TRAINING_CYCLES=3
```

**Result:** 5 hard problems per cycle, 3 cycles total

## Monitoring

### Real-time Logs

```bash
# Main automation log
tail -f training_automation.log

# Auto-solver specific log
tail -f auto_solver.log

# Both logs simultaneously
tail -f training_automation.log auto_solver.log
```

### What to Look For

```
# Successful problem solving
✓ Problem selected
✓ AI suggestion complete (1247 chars)
✓ Suggestions accepted
✓ Solution submitted (Total: 5)

# Issues
✗ Docker is not running
Failed to select problem
Timeout waiting for AI suggestions
```

## Visible vs Headless Mode

By default, the browser runs in **headless mode** (no GUI). To watch it work:

Edit `training_automation.py` line 167:
```python
solver = auto_solver.CodeAssistAutoSolver(
    headless=False,  # Change to False to see browser
    problem_difficulty=self.config.get('problem_difficulty', 'mixed')
)
```

Or run standalone:
```bash
python3 auto_solver.py --visible --difficulty easy --duration 300
```

## Troubleshooting

### "ChromeDriver not found"

```bash
# Ubuntu/Debian
sudo apt install chromium-chromedriver

# macOS
brew install chromedriver

# Or install webdriver-manager
pip3 install webdriver-manager
```

### "Failed to select problem"

The auto-solver uses multiple CSS selector strategies. If it fails:

1. Check CodeAssist is running: `curl http://localhost:3000`
2. View the page in visible mode to see what's happening
3. Check `auto_solver.log` for details

### "Login failed"

Set credentials in environment:
```bash
export CODEASSIST_USERNAME="your_username"
export CODEASSIST_PASSWORD="your_password"
```

Or edit `auto_solver.py` line 96-97 to set defaults.

### Browser Crashes

Increase wait times in `auto_solver.py`:
- Line 206: `time.sleep(10)` → `time.sleep(20)`
- Line 179: `time.sleep(5)` → `time.sleep(10)`

## Performance Tuning

### Solve More Problems

```bash
# Increase max problems and duration
TRAINING_INTERVAL=3600        # 1 hour
MAX_PROBLEMS_PER_CYCLE=30     # 30 problems
```

### Faster Cycles

```bash
# Shorter intervals, fewer problems
TRAINING_INTERVAL=300         # 5 minutes
MAX_PROBLEMS_PER_CYCLE=3      # 3 problems
```

### Resource Usage

Full automation uses:
- **CPU:** Moderate (Chrome + Python)
- **Memory:** ~500MB-1GB (Chrome + CodeAssist)
- **Network:** Minimal (local only, except HuggingFace uploads)

Run in background:
```bash
nohup ./run_automation.sh > automation.out 2>&1 &
```

## Standalone Auto-Solver

Run the solver independently (without training automation):

```bash
# Basic usage
python3 auto_solver.py

# Custom options
python3 auto_solver.py \
  --visible \
  --difficulty hard \
  --duration 600 \
  --max-problems 5

# Help
python3 auto_solver.py --help
```

**Options:**
- `--visible` - Show browser window
- `--headless` - Hide browser (default)
- `--difficulty` - Problem difficulty (easy/medium/hard/mixed)
- `--duration` - Run time in seconds
- `--max-problems` - Maximum problems to solve

## Best Practices

### For Rapid Data Generation
- Use `PROBLEM_DIFFICULTY=easy`
- Set `MAX_PROBLEMS_PER_CYCLE=20+`
- Shorter `TRAINING_INTERVAL` (10-15 minutes)

### For Diverse Training
- Use `PROBLEM_DIFFICULTY=mixed`
- Moderate `MAX_PROBLEMS_PER_CYCLE` (10-15)
- Standard `TRAINING_INTERVAL` (30 minutes)

### For Quality Over Quantity
- Use `PROBLEM_DIFFICULTY=hard`
- Lower `MAX_PROBLEMS_PER_CYCLE` (5-8)
- Longer `TRAINING_INTERVAL` (45-60 minutes)

## Ethical Considerations

**Use responsibly:**
- ✅ Personal learning and experimentation
- ✅ Research and model development
- ✅ Internal testing environments
- ⚠️ Check terms of service for any platforms used
- ❌ Don't use to game leaderboards or competitions
- ❌ Don't bypass rate limits or abuse services

## Comparison: Manual vs Full Automation

| Feature | Manual Mode | Full Automation |
|---------|-------------|-----------------|
| **Setup** | Simpler | Requires Chrome + Selenium |
| **Supervision** | Required | None needed |
| **Learning** | Your coding style | AI-generated patterns |
| **Speed** | Slower (human pace) | Faster (automated) |
| **Data Quality** | High (real edits) | Lower (synthetic) |
| **Use Case** | Personalized learning | Rapid data generation |

## Advanced: Customizing Auto-Solver

The `auto_solver.py` script is fully customizable. Key methods:

```python
# In auto_solver.py

# Modify problem selection logic (line 139)
def select_problem(self):
    # Your custom selection logic

# Customize AI wait behavior (line 197)
def wait_for_ai_suggestions(self, timeout=30):
    # Your custom wait logic

# Change acceptance strategy (line 228)
def accept_suggestions(self):
    # Your custom acceptance logic
```

## FAQ

**Q: Will this work with any CodeAssist setup?**
A: It's designed for the standard localhost:3000 setup. Custom deployments may need selector adjustments.

**Q: Can I run multiple instances?**
A: Yes, but each needs a separate port and configuration. Use Docker port mapping.

**Q: How accurate is the auto-solver?**
A: It accepts whatever AI suggestions are provided. Success rate depends on AI model quality.

**Q: Does this use my HuggingFace quota?**
A: Only for model uploads after training. Problem solving is local.

**Q: Can I pause and resume?**
A: Not directly. Stop with Ctrl+C and restart. Progress isn't saved between runs.

## Getting Help

1. Check logs: `training_automation.log` and `auto_solver.log`
2. Run in visible mode to see what's happening
3. Review error messages carefully
4. Ensure all dependencies are installed

---

**Happy Automated Training! 🤖🚀**
