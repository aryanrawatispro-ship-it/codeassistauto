#!/bin/bash
set -e

# CodeAssist Setup Automation Script
# This script automates the installation of all required dependencies

echo "=== CodeAssist Setup Automation ==="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Detect OS
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="linux"
elif [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macos"
else
    echo -e "${RED}Unsupported OS: $OSTYPE${NC}"
    exit 1
fi

echo "Detected OS: $OS"
echo ""

# Check if running as root (for Linux package installation)
check_sudo() {
    if [ "$OS" = "linux" ] && [ "$EUID" -ne 0 ]; then
        echo -e "${YELLOW}Some operations may require sudo privileges${NC}"
    fi
}

# Install Docker
install_docker() {
    echo -e "${GREEN}[1/4] Checking Docker installation...${NC}"
    if command -v docker &> /dev/null; then
        echo "✓ Docker is already installed ($(docker --version))"
    else
        echo "Installing Docker..."
        if [ "$OS" = "macos" ]; then
            echo -e "${YELLOW}Please install Docker Desktop for Mac from: https://www.docker.com/products/docker-desktop${NC}"
            echo "Press Enter after installation is complete..."
            read
        else
            # Install Docker on Linux
            curl -fsSL https://get.docker.com -o get-docker.sh
            sudo sh get-docker.sh
            sudo usermod -aG docker $USER
            rm get-docker.sh
            echo -e "${GREEN}✓ Docker installed${NC}"
            echo -e "${YELLOW}Note: You may need to log out and back in for docker group changes to take effect${NC}"
        fi
    fi
    echo ""
}

# Check Python version
install_python() {
    echo -e "${GREEN}[2/4] Checking Python installation...${NC}"
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
        PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d'.' -f1)
        PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d'.' -f2)

        if [ "$PYTHON_MAJOR" -ge 3 ] && [ "$PYTHON_MINOR" -ge 10 ]; then
            echo "✓ Python $PYTHON_VERSION is installed (requires 3.10+)"
        else
            echo -e "${RED}Python 3.10+ required, found $PYTHON_VERSION${NC}"
            if [ "$OS" = "macos" ]; then
                echo "Installing Python 3.10+ via Homebrew..."
                brew install python@3.10
            else
                echo -e "${YELLOW}Please install Python 3.10+ manually:${NC}"
                echo "  Ubuntu/Debian: sudo apt install python3.10"
                echo "  Fedora: sudo dnf install python3.10"
                exit 1
            fi
        fi
    else
        echo -e "${RED}Python 3 not found${NC}"
        exit 1
    fi
    echo ""
}

# Install UV package manager
install_uv() {
    echo -e "${GREEN}[3/4] Checking UV package manager...${NC}"
    if command -v uv &> /dev/null; then
        echo "✓ UV is already installed ($(uv --version))"
    else
        echo "Installing UV package manager..."
        if [ "$OS" = "macos" ]; then
            if command -v brew &> /dev/null; then
                brew install uv
            else
                echo -e "${YELLOW}Homebrew not found. Installing via curl...${NC}"
                curl -LsSf https://astral.sh/uv/install.sh | sh
            fi
        else
            curl -LsSf https://astral.sh/uv/install.sh | sh
        fi

        # Add UV to PATH if needed
        if [[ ":$PATH:" != *":$HOME/.cargo/bin:"* ]]; then
            echo 'export PATH="$HOME/.cargo/bin:$PATH"' >> ~/.bashrc
            export PATH="$HOME/.cargo/bin:$PATH"
        fi

        echo -e "${GREEN}✓ UV installed${NC}"
    fi
    echo ""
}

# Clone CodeAssist repository
clone_repo() {
    echo -e "${GREEN}[4/4] Checking CodeAssist repository...${NC}"
    if [ -d "codeassist" ]; then
        echo "✓ CodeAssist repository already exists"
        cd codeassist
        git pull origin main || echo -e "${YELLOW}Could not pull latest changes${NC}"
        cd ..
    else
        echo "Cloning CodeAssist repository..."
        git clone https://github.com/gensyn-ai/codeassist.git
        echo -e "${GREEN}✓ Repository cloned${NC}"
    fi
    echo ""
}

# Main installation flow
main() {
    check_sudo
    install_docker
    install_python
    install_uv
    clone_repo

    echo ""
    echo -e "${GREEN}=== Setup Complete ===${NC}"
    echo ""
    echo "Next steps:"
    echo "1. Install Python dependencies: pip3 install -r requirements.txt"
    echo "2. Install Chrome/Chromium (for full automation): "
    echo "   - Ubuntu/Debian: sudo apt install chromium-browser chromium-chromedriver"
    echo "   - macOS: brew install --cask google-chrome && brew install chromedriver"
    echo "3. Run configuration: ./configure.sh"
    echo "4. Run the automation: ./run_automation.sh"
    echo ""
    echo -e "${YELLOW}Note: If you installed Docker for the first time, you may need to:"
    echo "  - Log out and back in (Linux)"
    echo "  - Start Docker Desktop (macOS)"
    echo -e "${NC}"
}

main
