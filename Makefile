.PHONY: help install setup test clean lint format

# Default target
help:
	@echo "Laravel Backpack MCP Server - Makefile commands"
	@echo ""
	@echo "Available targets:"
	@echo "  make install     - Install dependencies in virtual environment"
	@echo "  make setup       - Set up the project (install + configure)"
	@echo "  make test        - Run tests"
	@echo "  make clean       - Clean generated files and caches"
	@echo "  make lint        - Run linting checks"
	@echo "  make format      - Format code with black"
	@echo "  make dev         - Start development server"
	@echo "  make build       - Build for production"
	@echo "  make uninstall   - Remove MCP server from Claude Code"
	@echo ""

# Installation
install:
	@echo "Creating virtual environment..."
	@python3 -m venv venv
	@echo "Activating virtual environment..."
	@. venv/bin/activate && \
	pip install --upgrade pip && \
	pip install -r requirements.txt
	@echo "Installation complete!"

# Setup
setup: install
	@echo "Setting up Laravel Backpack MCP Server..."
	@if [ ! -f .env ]; then \
		cp .env.example .env; \
		echo "Created .env file from .env.example"; \
		echo "Please edit .env to configure your settings"; \
	else \
		echo ".env file already exists"; \
	fi
	@echo "Setup complete!"
	@echo ""
	@echo "To add this MCP server to Claude Code, run:"
	@echo "claude mcp add --transport stdio --scope user laravel-backpack -- \\"
	@echo "  $$(pwd)/venv/bin/python \\"
	@echo "  $$(pwd)/mcp_server.py"

# Development
dev:
	@echo "Starting development server..."
	@. venv/bin/activate && python mcp_server.py

# Testing
test:
	@echo "Running tests..."
	@. venv/bin/activate && python -m pytest tests/ -v

# Linting
lint:
	@echo "Running linting checks..."
	@. venv/bin/activate && \
	pylint mcp_server.py laravel_client.py php_parser.py code_generator.py utils/*.py

# Formatting
format:
	@echo "Formatting code..."
	@. venv/bin/activate && black mcp_server.py laravel_client.py php_parser.py code_generator.py utils/*.py

# Clean
clean:
	@echo "Cleaning generated files..."
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@find . -type f -name "*.pyo" -delete 2>/dev/null || true
	@rm -rf .pytest_cache 2>/dev/null || true
	@rm -rf .mypy_cache 2>/dev/null || true
	@echo "Clean complete!"

# Build
build:
	@echo "Building for production..."
	@echo "Build complete!"

# Uninstall from Claude Code
uninstall:
	@echo "Removing MCP server from Claude Code..."
	@claude mcp remove laravel-backpack || echo "MCP server not found in Claude configuration"
	@echo "Uninstall complete!"
	@echo "To completely remove this project, delete the project directory"

# Dependencies check
check-deps:
	@echo "Checking dependencies..."
	@. venv/bin/activate && pip list | grep -E "mcp|jinja2|python-dotenv"
