# Contributing to Laravel Backpack MCP Server

Thank you for your interest in contributing to the Laravel Backpack MCP Server! This document provides guidelines and instructions for contributing.

## 🤝 How to Contribute

### Reporting Bugs

Before creating bug reports, please check existing issues to avoid duplicates. When creating a bug report, include:

- **Clear title**: Descriptive summary of the issue
- **Environment**: Python version, Laravel version, Backpack version
- **Steps to reproduce**: Minimal reproduction steps
- **Expected behavior**: What you expected to happen
- **Actual behavior**: What actually happened
- **Logs**: Relevant error messages or logs
- **Screenshots**: If applicable

### Suggesting Enhancements

Enhancement suggestions are welcome! Please provide:

- **Use case**: Describe the use case in detail
- **Proposed solution**: How you envision it working
- **Alternatives**: Any alternative solutions considered
- **Impact**: How this would benefit users

## 🛠️ Development Setup

### Fork and Clone

```bash
# Fork the repository on GitHub
# Clone your fork
git clone https://github.com/YOUR_USERNAME/laravel-backpack-mcp.git
cd laravel-backpack-mcp

# Add upstream remote
git remote add upstream https://github.com/ORIGINAL_OWNER/laravel-backpack-mcp.git
```

### Set Up Development Environment

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install pytest pytest-cov pylint black

# Copy environment file
cp .env.example .env

# Run tests
make test
```

## 📝 Code Style

### Python Code Style

We follow PEP 8 with some modifications:

- Use **4 spaces** for indentation (no tabs)
- Maximum line length: **100 characters**
- Use **f-strings** for string formatting
- Use **type hints** for function arguments and return values
- Add **docstrings** to all classes, functions, and methods

### Example

```python
from typing import List, Dict, Any, Optional

class CodeGenerator:
    """Generate Laravel Backpack CRUD code from templates."""

    def generate_model(
        self,
        model_name: str,
        fields: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        """
        Generate a Laravel model.

        Args:
            model_name: Name of the model class
            fields: List of field definitions

        Returns:
            Dictionary containing generated code and metadata
        """
        # Implementation
        pass
```

### Formatting Code

```bash
# Format code with black
make format

# Check code style
make lint
```

## 🧪 Testing

### Write Tests

We use pytest for testing. Write tests for all new functionality:

```python
# tests/test_new_feature.py
import unittest
from php_parser import PHPParser

class TestNewFeature(unittest.TestCase):
    """Test new feature."""

    def test_basic_functionality(self):
        """Test basic functionality works."""
        # Arrange
        parser = PHPParser('test.php')

        # Act
        result = parser.some_method()

        # Assert
        self.assertIsNotNone(result)
```

### Run Tests

```bash
# Run all tests
make test

# Run specific test file
pytest tests/test_php_parser.py -v

# Run with coverage
pytest --cov=. tests/

# Run specific test
pytest tests/test_php_parser.py::TestPHPParser::test_extract_class_name -v
```

### Test Coverage

We aim for >80% code coverage. Check coverage with:

```bash
pytest --cov=. --cov-report=html tests/
open htmlcov/index.html
```

## 📢 Pull Request Process

### Before Submitting

1. **Update documentation**: Update README.md if adding new features
2. **Add tests**: Ensure all new code has tests
3. **Run tests**: Verify all tests pass: `make test`
4. **Format code**: Run `make format`
5. **Check style**: Run `make lint`

### Submitting Pull Requests

1. **Create feature branch**: `git checkout -b feature/amazing-feature`
2. **Commit changes**: Use clear commit messages
   ```
   feat: Add support for Backpack v7
   fix: Correct PHP array parsing for nested arrays
   docs: Update README with installation instructions
   ```
3. **Push to fork**: `git push origin feature/amazing-feature`
4. **Create PR**: Use pull request template

### Pull Request Checklist

- [ ] Tests pass locally
- [ ] Code follows style guidelines
- [ ] Documentation updated
- [ ] Commit messages are clear
- [ ] PR description explains changes
- [ ] No merge conflicts

## 🏗️ Project Structure

```
laravel-backpack-mcp/
├── mcp_server.py          # Main MCP server
├── laravel_client.py      # Laravel project detection
├── php_parser.py          # PHP file parsing
├── code_generator.py      # Code generation
├── utils/
│   ├── artisan.py         # Artisan command runner
│   └── __init__.py
├── templates/             # Jinja2 templates
│   ├── controller.tpl.php
│   ├── model.tpl.php
│   ├── request.tpl.php
│   └── migration.tpl.php
├── tests/                 # Test files
├── requirements.txt       # Python dependencies
├── Makefile              # Convenience commands
└── README.md             # Project documentation
```

## 🎯 Feature Priorities

Current priorities for contributions:

1. **High Priority**
   - Bug fixes
   - Performance improvements
   - Security enhancements

2. **Medium Priority**
   - Support for new Backpack field types
   - Enhanced error messages
   - Additional test coverage

3. **Low Priority**
   - Nice-to-have features
   - Documentation improvements
   - Code refactoring

## 💬 Getting Help

- **Discussions**: Use GitHub Discussions for questions
- **Issues**: Use GitHub Issues for bugs and feature requests
- **Discord**: Join our community (if available)

## 📜 License

By contributing, you agree that your contributions will be licensed under the MIT License.

## 🙏 Code of Conduct

### Our Pledge

We are committed to providing a welcoming and inclusive environment for all contributors.

### Our Standards

- Use welcoming and inclusive language
- Be respectful of differing viewpoints and experiences
- Gracefully accept constructive criticism
- Focus on what is best for the community
- Show empathy towards other community members

### Unacceptable Behavior

- Harassment, trolling, or derogatory comments
- Personal or political attacks
- Public or private harassment
- Publishing private information
- Any other conduct which could reasonably be considered inappropriate

### Enforcement

Project maintainers have the right and responsibility to remove, edit, or reject comments, commits, code, wiki edits, issues, and other contributions that are not aligned with this Code of Conduct.

## 🌟 Recognition

Contributors will be recognized in:
- CONTRIBUTORS.md file
- Release notes
- Project documentation

Thank you for contributing! 🎉
