#!/bin/bash
set -e

# CodeAssist Environment Configuration Script
# Handles environment setup and HuggingFace token configuration

echo "=== CodeAssist Environment Configuration ==="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

CONFIG_FILE=".env"
CODEASSIST_DIR="codeassist"

# Check if codeassist directory exists
if [ ! -d "$CODEASSIST_DIR" ]; then
    echo -e "${RED}Error: codeassist directory not found${NC}"
    echo "Please run ./setup.sh first"
    exit 1
fi

# Function to prompt for HuggingFace token
setup_huggingface_token() {
    echo -e "${BLUE}HuggingFace Token Setup${NC}"
    echo ""

    # Check if token is already set in environment
    if [ -n "$HUGGINGFACE_TOKEN" ]; then
        echo -e "${GREEN}✓ HuggingFace token found in environment${NC}"
        TOKEN=$HUGGINGFACE_TOKEN
    # Check if token exists in config file
    elif [ -f "$CONFIG_FILE" ] && grep -q "HUGGINGFACE_TOKEN=" "$CONFIG_FILE"; then
        TOKEN=$(grep "HUGGINGFACE_TOKEN=" "$CONFIG_FILE" | cut -d'=' -f2)
        echo -e "${GREEN}✓ HuggingFace token found in $CONFIG_FILE${NC}"
    else
        echo "HuggingFace token not found."
        echo ""
        echo "To get your token:"
        echo "1. Go to https://huggingface.co/settings/tokens"
        echo "2. Create a new token with 'Write' access"
        echo "3. Copy the token"
        echo ""
        read -p "Enter your HuggingFace token (or press Enter to skip): " TOKEN

        if [ -z "$TOKEN" ]; then
            echo -e "${YELLOW}Warning: No token provided. Model uploading will not work.${NC}"
            return
        fi
    fi

    # Save token to config file
    if [ -n "$TOKEN" ]; then
        echo "HUGGINGFACE_TOKEN=$TOKEN" > "$CONFIG_FILE"
        export HUGGINGFACE_TOKEN=$TOKEN
        echo -e "${GREEN}✓ Token saved to $CONFIG_FILE${NC}"
    fi
    echo ""
}

# Function to configure automation settings
setup_automation_config() {
    echo -e "${BLUE}Automation Configuration${NC}"
    echo ""

    # Training interval (how long to run before training)
    if grep -q "TRAINING_INTERVAL=" "$CONFIG_FILE" 2>/dev/null; then
        TRAINING_INTERVAL=$(grep "TRAINING_INTERVAL=" "$CONFIG_FILE" | cut -d'=' -f2)
        echo "Current training interval: ${TRAINING_INTERVAL} seconds"
    else
        TRAINING_INTERVAL=1800  # Default: 30 minutes
        echo "Setting default training interval: ${TRAINING_INTERVAL} seconds (30 minutes)"
    fi

    read -p "Training interval in seconds (press Enter to keep current): " NEW_INTERVAL
    if [ -n "$NEW_INTERVAL" ]; then
        TRAINING_INTERVAL=$NEW_INTERVAL
    fi

    # Number of training cycles
    if grep -q "MAX_TRAINING_CYCLES=" "$CONFIG_FILE" 2>/dev/null; then
        MAX_CYCLES=$(grep "MAX_TRAINING_CYCLES=" "$CONFIG_FILE" | cut -d'=' -f2)
        echo "Current max training cycles: $MAX_CYCLES"
    else
        MAX_CYCLES=10  # Default: 10 cycles
        echo "Setting default max training cycles: $MAX_CYCLES"
    fi

    read -p "Maximum training cycles (0 for infinite, press Enter to keep current): " NEW_CYCLES
    if [ -n "$NEW_CYCLES" ]; then
        MAX_CYCLES=$NEW_CYCLES
    fi

    # Auto-upload to HuggingFace
    if grep -q "AUTO_UPLOAD=" "$CONFIG_FILE" 2>/dev/null; then
        AUTO_UPLOAD=$(grep "AUTO_UPLOAD=" "$CONFIG_FILE" | cut -d'=' -f2)
        echo "Current auto-upload setting: $AUTO_UPLOAD"
    else
        AUTO_UPLOAD="true"
        echo "Setting default auto-upload: $AUTO_UPLOAD"
    fi

    read -p "Auto-upload to HuggingFace? (true/false, press Enter to keep current): " NEW_UPLOAD
    if [ -n "$NEW_UPLOAD" ]; then
        AUTO_UPLOAD=$NEW_UPLOAD
    fi

    echo ""
    echo -e "${YELLOW}=== Full Automation Mode ===${NC}"
    echo "Enable this to automatically solve problems without manual intervention."
    echo ""

    # Full automation mode
    if grep -q "FULL_AUTOMATION=" "$CONFIG_FILE" 2>/dev/null; then
        FULL_AUTO=$(grep "FULL_AUTOMATION=" "$CONFIG_FILE" | cut -d'=' -f2)
        echo "Current full automation setting: $FULL_AUTO"
    else
        FULL_AUTO="false"
        echo "Setting default full automation: $FULL_AUTO"
    fi

    read -p "Enable full automation (auto-solve problems)? (true/false, press Enter to keep current): " NEW_FULL_AUTO
    if [ -n "$NEW_FULL_AUTO" ]; then
        FULL_AUTO=$NEW_FULL_AUTO
    fi

    # If full automation is enabled, configure problem settings
    if [ "$FULL_AUTO" = "true" ]; then
        echo ""
        echo "Full automation enabled - configuring problem settings..."

        # Problem difficulty
        if grep -q "PROBLEM_DIFFICULTY=" "$CONFIG_FILE" 2>/dev/null; then
            DIFFICULTY=$(grep "PROBLEM_DIFFICULTY=" "$CONFIG_FILE" | cut -d'=' -f2)
            echo "Current difficulty: $DIFFICULTY"
        else
            DIFFICULTY="mixed"
            echo "Setting default difficulty: $DIFFICULTY"
        fi

        read -p "Problem difficulty (easy/medium/hard/mixed, press Enter to keep current): " NEW_DIFFICULTY
        if [ -n "$NEW_DIFFICULTY" ]; then
            DIFFICULTY=$NEW_DIFFICULTY
        fi

        # Max problems per cycle
        if grep -q "MAX_PROBLEMS_PER_CYCLE=" "$CONFIG_FILE" 2>/dev/null; then
            MAX_PROBLEMS=$(grep "MAX_PROBLEMS_PER_CYCLE=" "$CONFIG_FILE" | cut -d'=' -f2)
            echo "Current max problems per cycle: $MAX_PROBLEMS"
        else
            MAX_PROBLEMS=10
            echo "Setting default max problems per cycle: $MAX_PROBLEMS"
        fi

        read -p "Max problems per cycle (press Enter to keep current): " NEW_MAX_PROBLEMS
        if [ -n "$NEW_MAX_PROBLEMS" ]; then
            MAX_PROBLEMS=$NEW_MAX_PROBLEMS
        fi
    else
        DIFFICULTY="mixed"
        MAX_PROBLEMS=10
    fi

    # Save configuration
    {
        grep -v "TRAINING_INTERVAL=" "$CONFIG_FILE" 2>/dev/null || true
        grep -v "MAX_TRAINING_CYCLES=" "$CONFIG_FILE" 2>/dev/null || true
        grep -v "AUTO_UPLOAD=" "$CONFIG_FILE" 2>/dev/null || true
        grep -v "FULL_AUTOMATION=" "$CONFIG_FILE" 2>/dev/null || true
        grep -v "PROBLEM_DIFFICULTY=" "$CONFIG_FILE" 2>/dev/null || true
        grep -v "MAX_PROBLEMS_PER_CYCLE=" "$CONFIG_FILE" 2>/dev/null || true
    } > "${CONFIG_FILE}.tmp" 2>/dev/null || true

    {
        cat "${CONFIG_FILE}.tmp" 2>/dev/null || true
        echo "TRAINING_INTERVAL=$TRAINING_INTERVAL"
        echo "MAX_TRAINING_CYCLES=$MAX_CYCLES"
        echo "AUTO_UPLOAD=$AUTO_UPLOAD"
        echo "FULL_AUTOMATION=$FULL_AUTO"
        echo "PROBLEM_DIFFICULTY=$DIFFICULTY"
        echo "MAX_PROBLEMS_PER_CYCLE=$MAX_PROBLEMS"
    } > "$CONFIG_FILE"

    rm -f "${CONFIG_FILE}.tmp"

    echo ""
    echo -e "${GREEN}✓ Configuration saved to $CONFIG_FILE${NC}"
    echo ""
}

# Display current configuration
display_config() {
    echo -e "${BLUE}Current Configuration:${NC}"
    echo ""

    if [ -f "$CONFIG_FILE" ]; then
        cat "$CONFIG_FILE" | while IFS= read -r line; do
            if [[ $line == HUGGINGFACE_TOKEN=* ]]; then
                echo "  HUGGINGFACE_TOKEN=********"
            else
                echo "  $line"
            fi
        done
    else
        echo "  No configuration file found"
    fi

    echo ""
}

# Main configuration flow
main() {
    setup_huggingface_token
    setup_automation_config
    display_config

    echo -e "${GREEN}=== Configuration Complete ===${NC}"
    echo ""
    echo "You can now run: ./run_automation.sh"
    echo ""
}

main
