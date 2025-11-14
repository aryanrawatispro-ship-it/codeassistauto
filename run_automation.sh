#!/bin/bash
set -e

# CodeAssist Main Automation Runner
# This is the main entry point for running the automated training cycles

echo "=== CodeAssist Automation Runner ==="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

CONFIG_FILE=".env"
CODEASSIST_DIR="codeassist"

# Function to check prerequisites
check_prerequisites() {
    echo -e "${BLUE}Checking prerequisites...${NC}"

    local missing=0

    # Check if Docker is running
    if ! docker info > /dev/null 2>&1; then
        echo -e "${RED}✗ Docker is not running${NC}"
        echo "  Please start Docker Desktop (macOS) or Docker daemon (Linux)"
        missing=1
    else
        echo -e "${GREEN}✓ Docker is running${NC}"
    fi

    # Check if uv is installed
    if ! command -v uv &> /dev/null; then
        echo -e "${RED}✗ UV package manager not found${NC}"
        echo "  Run ./setup.sh to install dependencies"
        missing=1
    else
        echo -e "${GREEN}✓ UV is installed${NC}"
    fi

    # Check if Python 3.10+ is available
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
        PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d'.' -f1)
        PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d'.' -f2)

        if [ "$PYTHON_MAJOR" -ge 3 ] && [ "$PYTHON_MINOR" -ge 10 ]; then
            echo -e "${GREEN}✓ Python $PYTHON_VERSION${NC}"
        else
            echo -e "${RED}✗ Python 3.10+ required (found $PYTHON_VERSION)${NC}"
            missing=1
        fi
    else
        echo -e "${RED}✗ Python 3 not found${NC}"
        missing=1
    fi

    # Check if codeassist directory exists
    if [ ! -d "$CODEASSIST_DIR" ]; then
        echo -e "${RED}✗ CodeAssist directory not found${NC}"
        echo "  Run ./setup.sh to clone the repository"
        missing=1
    else
        echo -e "${GREEN}✓ CodeAssist directory exists${NC}"
    fi

    # Check if configuration exists
    if [ ! -f "$CONFIG_FILE" ]; then
        echo -e "${YELLOW}⚠ Configuration file not found${NC}"
        echo "  Run ./configure.sh to set up your configuration"
        missing=1
    else
        echo -e "${GREEN}✓ Configuration file exists${NC}"
    fi

    echo ""

    if [ $missing -eq 1 ]; then
        echo -e "${RED}Some prerequisites are missing. Please resolve them and try again.${NC}"
        echo ""
        echo "Quick setup:"
        echo "  1. Run: ./setup.sh         (install dependencies)"
        echo "  2. Run: ./configure.sh     (configure settings)"
        echo "  3. Run: ./run_automation.sh (start automation)"
        echo ""
        exit 1
    fi
}

# Function to display current configuration
show_config() {
    echo -e "${BLUE}Current Configuration:${NC}"

    if [ -f "$CONFIG_FILE" ]; then
        # Parse and display config
        TRAINING_INTERVAL=$(grep "TRAINING_INTERVAL=" "$CONFIG_FILE" 2>/dev/null | cut -d'=' -f2 || echo "1800")
        MAX_CYCLES=$(grep "MAX_TRAINING_CYCLES=" "$CONFIG_FILE" 2>/dev/null | cut -d'=' -f2 || echo "10")
        AUTO_UPLOAD=$(grep "AUTO_UPLOAD=" "$CONFIG_FILE" 2>/dev/null | cut -d'=' -f2 || echo "true")
        HF_TOKEN_SET="No"

        if grep -q "HUGGINGFACE_TOKEN=" "$CONFIG_FILE" 2>/dev/null; then
            HF_TOKEN=$(grep "HUGGINGFACE_TOKEN=" "$CONFIG_FILE" | cut -d'=' -f2)
            if [ -n "$HF_TOKEN" ]; then
                HF_TOKEN_SET="Yes"
            fi
        fi

        echo "  Training Interval: ${TRAINING_INTERVAL}s ($(($TRAINING_INTERVAL / 60)) minutes)"
        echo "  Max Training Cycles: $MAX_CYCLES $([ "$MAX_CYCLES" -eq 0 ] && echo "(infinite)" || echo "")"
        echo "  Auto-upload to HuggingFace: $AUTO_UPLOAD"
        echo "  HuggingFace Token Set: $HF_TOKEN_SET"
    fi

    echo ""
}

# Function to offer quick reconfiguration
offer_reconfigure() {
    read -p "Would you like to reconfigure before running? (y/N): " response
    if [[ "$response" =~ ^[Yy]$ ]]; then
        ./configure.sh
        echo ""
    fi
}

# Function to start Docker containers
start_docker_services() {
    echo -e "${BLUE}Starting Docker services...${NC}"

    cd "$CODEASSIST_DIR"

    # Check if docker-compose.yml exists
    if [ -f "docker-compose.yml" ] || [ -f "docker-compose.yaml" ]; then
        docker-compose up -d 2>/dev/null || docker compose up -d
        echo -e "${GREEN}✓ Docker services started${NC}"
    else
        echo -e "${YELLOW}No docker-compose file found, skipping...${NC}"
    fi

    cd ..
    echo ""
}

# Function to run the automation
run_automation() {
    echo -e "${GREEN}=== Starting Automation ===${NC}"
    echo ""
    echo "The automation will now:"
    echo "  1. Start CodeAssist"
    echo "  2. Run for the specified interval"
    echo "  3. Trigger training automatically"
    echo "  4. Repeat for the configured number of cycles"
    echo ""
    echo "You can stop the automation at any time with Ctrl+C"
    echo ""
    echo "Logs will be saved to: training_automation.log"
    echo ""

    read -p "Press Enter to start, or Ctrl+C to cancel..."
    echo ""

    # Load environment variables
    if [ -f "$CONFIG_FILE" ]; then
        export $(grep -v '^#' "$CONFIG_FILE" | xargs)
    fi

    # Run the Python automation script
    python3 training_automation.py
}

# Main flow
main() {
    check_prerequisites
    show_config
    offer_reconfigure
    start_docker_services
    run_automation
}

# Handle script arguments
case "${1:-}" in
    --skip-checks)
        echo "Skipping prerequisite checks..."
        run_automation
        ;;
    --help|-h)
        echo "Usage: $0 [OPTIONS]"
        echo ""
        echo "Options:"
        echo "  --skip-checks    Skip prerequisite checks"
        echo "  --help, -h       Show this help message"
        echo ""
        echo "This script automates the CodeAssist training process."
        echo "Run ./setup.sh first if you haven't already."
        ;;
    *)
        main
        ;;
esac
