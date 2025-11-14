# Quick Start Guide

Get CodeAssist automation running in 3 simple steps:

## Prerequisites

- Linux or macOS
- Internet connection

## Step 1: Setup (One-time)

```bash
./setup.sh
```

This installs Docker, Python, UV package manager, and clones CodeAssist.

**Expected time**: 5-10 minutes

## Step 2: Configure

```bash
./configure.sh
```

You'll need:
- **HuggingFace Token**: Get it from https://huggingface.co/settings/tokens
  - Click "Create new token"
  - Give it Write access
  - Copy the token

Configuration options:
- **Training Interval**: How long to run before training (default: 30 minutes)
- **Max Cycles**: How many training cycles (default: 10, use 0 for infinite)
- **Auto-upload**: Upload to HuggingFace after training (default: yes)

**Expected time**: 2-3 minutes

## Step 3: Run

```bash
./run_automation.sh
```

The automation will:
1. ✅ Check that everything is ready
2. ✅ Show your configuration
3. ✅ Start CodeAssist
4. ✅ Run automated training cycles

**Web Interface**: Open http://localhost:3000 to use CodeAssist

## Example: First Run

```bash
# 1. Setup
./setup.sh
# ... wait for installation ...

# 2. Configure
./configure.sh
# Enter your HuggingFace token when prompted
# Press Enter to accept defaults for other settings

# 3. Run
./run_automation.sh
# Press Enter when ready
# Open browser to localhost:3000
# Start coding!
```

## What Happens During Automation

1. **CodeAssist starts** → Web interface opens at localhost:3000
2. **You code** → Work on programming problems for 30 minutes (or your configured interval)
3. **Training triggers automatically** → Model learns from your edits
4. **Process repeats** → Continues for configured number of cycles

## Monitoring

```bash
# Watch logs in real-time
tail -f training_automation.log

# Check configuration
cat .env
```

## Stopping

Press `Ctrl+C` in the terminal running the automation.

## Common Issues

### "Docker is not running"
```bash
# macOS: Start Docker Desktop app
# Linux: sudo systemctl start docker
```

### "CodeAssist directory not found"
```bash
# Run setup again
./setup.sh
```

### "Configuration file not found"
```bash
# Run configure
./configure.sh
```

## Next Steps

After successful first run:
- Read [README.md](README.md) for advanced usage
- Customize training intervals in `.env`
- Set up continuous training with `MAX_TRAINING_CYCLES=0`

## Need Help?

1. Check logs: `cat training_automation.log`
2. Read full docs: [README.md](README.md)
3. Visit: https://docs.gensyn.ai/testnet/codeassist/getting-started

---

**That's it! You're ready to automate CodeAssist training! 🎉**
