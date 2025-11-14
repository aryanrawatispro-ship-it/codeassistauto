# CodeAssist Automation

Automated training pipeline for [Gensyn CodeAssist](https://github.com/gensyn-ai/codeassist) - an AI coding assistant that learns from your interactions.

## 🚀 NEW: Full Automation Mode

Now includes **complete hands-free operation** - automatically solves coding problems and trains the model without any manual intervention! See [FULL_AUTOMATION.md](FULL_AUTOMATION.md) for details.

## What This Automates

CodeAssist normally requires manual intervention to trigger training cycles (pressing Ctrl+C). This automation suite handles:

- ✅ **Dependency Installation** - Automatic setup of Docker, Python, UV, and CodeAssist
- ✅ **Environment Configuration** - Easy setup of HuggingFace tokens and training parameters
- ✅ **Automated Training Cycles** - Runs CodeAssist for specified intervals and triggers training automatically
- ✅ **Continuous Learning** - Multiple training cycles without manual intervention
- ✅ **🆕 Full Automation Mode** - Auto-solve problems with AI (no manual coding needed)
- ✅ **Logging & Monitoring** - Complete logs of all training sessions

## Quick Start

### 1. Setup Dependencies

```bash
chmod +x setup.sh
./setup.sh

# Install Python dependencies (required for full automation)
pip3 install -r requirements.txt
```

This will install:
- Docker (if not already installed)
- Python 3.10+ (validates version)
- UV package manager
- CodeAssist repository
- Python packages (selenium, etc.)

### 2. Configure Settings

```bash
chmod +x configure.sh
./configure.sh
```

This will prompt you for:
- **HuggingFace Token** - Get yours at https://huggingface.co/settings/tokens (requires Write access)
- **Training Interval** - How long to run before each training cycle (default: 30 minutes)
- **Max Training Cycles** - Number of cycles to run (0 = infinite, default: 10)
- **Auto-upload** - Whether to upload trained models to HuggingFace (default: true)
- **🆕 Full Automation** - Enable auto-solving of problems (default: false)
- **Problem Difficulty** - easy/medium/hard/mixed (if full automation enabled)
- **Max Problems/Cycle** - How many problems to solve per cycle

### 3. Run Automation

```bash
chmod +x run_automation.sh
./run_automation.sh
```

The automation will:
1. Check all prerequisites
2. Display current configuration
3. Start Docker services
4. Begin automated training cycles

## Configuration

All settings are stored in `.env` file:

```bash
HUGGINGFACE_TOKEN=your_token_here
TRAINING_INTERVAL=1800        # 30 minutes in seconds
MAX_TRAINING_CYCLES=10         # Number of cycles (0 = infinite)
AUTO_UPLOAD=true              # Upload to HuggingFace after training

# Full automation mode (optional)
FULL_AUTOMATION=true          # Enable auto-solving
PROBLEM_DIFFICULTY=mixed      # easy, medium, hard, or mixed
MAX_PROBLEMS_PER_CYCLE=10     # Max problems per cycle
```

You can edit this file directly or run `./configure.sh` again to update settings.

### Two Modes of Operation

#### Manual Mode (Default)
- **You code** while CodeAssist runs
- Training triggers automatically after interval
- Model learns from **your edits** and coding style

#### Full Automation Mode (New!)
- **AI codes automatically** via browser automation
- Selects problems, accepts AI suggestions, submits
- Training triggers automatically after interval
- Model learns from **AI-generated data**
- **Zero manual intervention required**

👉 See [FULL_AUTOMATION.md](FULL_AUTOMATION.md) for complete guide

## How It Works

### Training Cycle Flow

```
┌─────────────────────────────────────────────┐
│  1. Start CodeAssist (uv run run.py)       │
│     - Web interface: localhost:3000         │
│     - Begin coding/problem solving          │
└─────────────┬───────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────┐
│  2. Run for Training Interval               │
│     - Default: 30 minutes                   │
│     - Collect keystroke/edit data           │
└─────────────┬───────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────┐
│  3. Trigger Training (automated Ctrl+C)     │
│     - Stop recording                        │
│     - Compare user edits vs suggestions     │
│     - Calculate metrics                     │
│     - Update model weights                  │
│     - Upload to HuggingFace (if enabled)    │
└─────────────┬───────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────┐
│  4. Repeat Cycle                            │
│     - Continue until max cycles reached     │
│     - Or run infinitely (if cycles = 0)     │
└─────────────────────────────────────────────┘
```

### Core Components

#### `setup.sh`
- Detects OS (Linux/macOS)
- Installs Docker, Python, UV package manager
- Clones CodeAssist repository
- Validates all prerequisites

#### `configure.sh`
- Interactive configuration wizard
- HuggingFace token management
- Training parameters setup
- Displays current settings

#### `training_automation.py`
- Core automation logic (Python)
- Process management
- Automated SIGINT (Ctrl+C) triggering
- Output monitoring and logging
- Cycle management

#### `run_automation.sh`
- Main entry point
- Prerequisite validation
- Docker service management
- Launches automation with configuration

## Usage Examples

### Run 5 Training Cycles of 15 Minutes Each

```bash
# Edit .env file
echo "TRAINING_INTERVAL=900" >> .env      # 15 minutes
echo "MAX_TRAINING_CYCLES=5" >> .env
echo "AUTO_UPLOAD=true" >> .env

# Run automation
./run_automation.sh
```

### Continuous Training (Infinite Cycles)

```bash
# Edit .env file
echo "TRAINING_INTERVAL=1800" >> .env     # 30 minutes
echo "MAX_TRAINING_CYCLES=0" >> .env      # Infinite
echo "AUTO_UPLOAD=true" >> .env

# Run automation
./run_automation.sh
```

### Quick Test (Short Interval, Few Cycles)

```bash
# Edit .env file
echo "TRAINING_INTERVAL=300" >> .env      # 5 minutes
echo "MAX_TRAINING_CYCLES=2" >> .env
echo "AUTO_UPLOAD=false" >> .env

# Run automation
./run_automation.sh
```

## Monitoring

### View Logs

All training activity is logged to `training_automation.log`:

```bash
# Follow logs in real-time
tail -f training_automation.log

# Search for specific events
grep "Training cycle" training_automation.log
grep "ERROR" training_automation.log
```

### Check CodeAssist Web Interface

During automation, CodeAssist's web interface is still accessible:
- Open browser to: http://localhost:3000
- Login and select problems
- Your coding activity contributes to training data

## Troubleshooting

### Docker Not Running

```bash
# macOS
# Start Docker Desktop application

# Linux
sudo systemctl start docker
sudo systemctl enable docker
```

### HuggingFace Token Issues

```bash
# Verify token is set
grep HUGGINGFACE_TOKEN .env

# Test token manually
export HUGGINGFACE_TOKEN='your_token_here'
```

### CodeAssist Process Issues

```bash
# Check if process is running
ps aux | grep "uv run"

# View detailed logs
tail -n 100 training_automation.log

# Kill stuck processes
pkill -f "uv run run.py"
```

### Training Timeout

If training takes longer than 10 minutes, the automation will timeout. To fix:

1. Edit `training_automation.py`
2. Find line: `return_code = self.process.wait(timeout=600)`
3. Increase timeout value (e.g., `timeout=1200` for 20 minutes)

## Advanced Usage

### Custom Training Intervals Based on Time of Day

Create a wrapper script:

```bash
#!/bin/bash
# train_schedule.sh

HOUR=$(date +%H)

if [ $HOUR -ge 9 ] && [ $HOUR -le 17 ]; then
    # Work hours: shorter intervals
    export TRAINING_INTERVAL=900    # 15 minutes
else
    # Off hours: longer intervals
    export TRAINING_INTERVAL=3600   # 1 hour
fi

./run_automation.sh
```

### Integration with CI/CD

```yaml
# .github/workflows/train.yml
name: Automated Training

on:
  schedule:
    - cron: '0 */6 * * *'  # Every 6 hours

jobs:
  train:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Setup
        run: ./setup.sh
      - name: Configure
        env:
          HUGGINGFACE_TOKEN: ${{ secrets.HUGGINGFACE_TOKEN }}
        run: |
          echo "HUGGINGFACE_TOKEN=$HUGGINGFACE_TOKEN" > .env
          echo "TRAINING_INTERVAL=600" >> .env
          echo "MAX_TRAINING_CYCLES=3" >> .env
      - name: Run Training
        run: ./run_automation.sh --skip-checks
```

### Running in Background

```bash
# Start automation in background
nohup ./run_automation.sh > automation.out 2>&1 &

# Check status
tail -f automation.out
tail -f training_automation.log

# Stop automation
pkill -f training_automation.py
```

## Architecture

```
codeassistauto/
├── setup.sh                 # Dependency installation
├── configure.sh             # Configuration wizard
├── run_automation.sh        # Main entry point
├── training_automation.py   # Core automation logic
├── .env                     # Configuration file (created)
├── training_automation.log  # Logs (created)
└── codeassist/             # CodeAssist repository (cloned)
    ├── run.py              # CodeAssist main script
    └── ...
```

## Requirements

- **OS**: Linux or macOS
- **Docker**: Latest version
- **Python**: 3.10 or higher
- **Disk Space**: ~5GB (for Docker images and models)
- **Memory**: 8GB+ recommended
- **Network**: Required for HuggingFace uploads

## Tips for Best Results

1. **Longer Training Intervals**: Allow more data collection (30-60 minutes recommended)
2. **Consistent Coding**: Work on actual problems during training intervals
3. **Patient Interaction**: Let the assistant contribute naturally before editing
4. **Regular Training**: More frequent cycles = better model adaptation
5. **Monitor Metrics**: Check logs for acceptance rates and improvements

## Security Notes

- `.env` file contains your HuggingFace token - **keep it private**
- Add `.env` to `.gitignore` to prevent token leaks
- Use token with minimum required permissions (Write access for uploads)
- Regularly rotate your HuggingFace tokens

## Contributing

This is an automation wrapper for Gensyn CodeAssist. For issues with:
- **Automation scripts**: Open issue in this repository
- **CodeAssist itself**: Visit https://github.com/gensyn-ai/codeassist

## License

This automation suite is provided as-is for use with Gensyn CodeAssist.

## Resources

- [CodeAssist Documentation](https://docs.gensyn.ai/testnet/codeassist/getting-started)
- [CodeAssist GitHub](https://github.com/gensyn-ai/codeassist)
- [HuggingFace Tokens](https://huggingface.co/settings/tokens)
- [Docker Installation](https://docs.docker.com/get-docker/)

## Support

For questions or issues with the automation:
1. Check the logs: `training_automation.log`
2. Review this README
3. Open an issue with log excerpts

---

**Happy Automated Training! 🚀**
