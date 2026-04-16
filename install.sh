#!/bin/bash

# Laravel Backpack MCP Server - Quick Install Script
# This script automates the installation and setup process

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Functions
print_header() {
    echo -e "${BLUE}================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}================================${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}➜ $1${NC}"
}

# Main installation
main() {
    print_header "Laravel Backpack MCP Server - Installation"

    # Check Python version
    print_info "Checking Python version..."
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is not installed!"
        exit 1
    fi

    PYTHON_VERSION=$(python3 --version | awk '{print $2}')
    print_success "Python $PYTHON_VERSION found"

    # Create virtual environment
    print_info "Creating virtual environment..."
    if [ ! -d "venv" ]; then
        python3 -m venv venv
        print_success "Virtual environment created"
    else
        print_success "Virtual environment already exists"
    fi

    # Activate virtual environment
    print_info "Activating virtual environment..."
    source venv/bin/activate

    # Upgrade pip
    print_info "Upgrading pip..."
    pip install --upgrade pip > /dev/null 2>&1
    print_success "pip upgraded"

    # Install dependencies
    print_info "Installing Python dependencies..."
    pip install -r requirements.txt
    print_success "Dependencies installed"

    # Create .env file
    print_info "Setting up environment configuration..."
    if [ ! -f ".env" ]; then
        cp .env.example .env
        print_success ".env file created"
    else
        print_success ".env file already exists"
    fi

    # Run tests
    print_info "Running tests to verify installation..."
    if venv/bin/python -m pytest tests/ -v > /dev/null 2>&1; then
        print_success "All tests passed!"
    else
        print_error "Some tests failed. Please check the installation."
        exit 1
    fi

    # Display success message
    echo ""
    print_header "Installation Complete!"
    echo ""
    echo -e "${GREEN}The MCP server has been successfully installed!${NC}"
    echo ""
    echo "To add this server to Claude Code, run:"
    echo ""
    echo -e "${YELLOW}claude mcp add --transport stdio --scope user laravel-backpack -- \\${NC}"
    echo -e "${YELLOW}  $(pwd)/venv/bin/python \\${NC}"
    echo -e "${YELLOW}  $(pwd)/mcp_server.py${NC}"
    echo ""
    echo "For more information, see README.md"
    echo ""
}

# Run main function
main
