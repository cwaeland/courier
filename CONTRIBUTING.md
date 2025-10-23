# Contributing to Courier

Thank you for your interest in contributing to Courier! This document provides guidelines and instructions for contributing.

## Code of Conduct

Be respectful and inclusive. We welcome contributions from everyone regardless of experience level.

## Getting Started

### 1. Fork and Clone

```bash
# Fork the repository on GitHub, then:
git clone https://github.com/YOUR_USERNAME/courier.git
cd courier
```

### 2. Set Up Development Environment

```bash
# Create a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Install in editable mode
pip install -e .
```

### 3. Create a Branch

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-bug-fix
```

## Development Workflow

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=courier --cov-report=html

# Run specific test file
pytest tests/test_api_method.py

# Run specific test
pytest tests/test_api_method.py::TestAPIMethod::test_to_camel_case
```

### Code Quality

Before submitting a PR, ensure your code passes all quality checks:

```bash
# Format code with black
black courier/ tests/

# Check formatting
black --check courier/ tests/

# Lint with ruff
ruff check courier/ tests/

# Type checking (optional but recommended)
mypy courier/
```

### Writing Tests

- Add tests for all new features
- Maintain or improve code coverage
- Follow existing test patterns
- Use descriptive test names

Example test:
```python
def test_my_new_feature(self):
    """Test that my new feature works correctly"""
    # Arrange
    input_data = {"key": "value"}

    # Act
    result = my_function(input_data)

    # Assert
    assert result == expected_output
```

## Contribution Guidelines

### Code Style

- Follow PEP 8 style guidelines
- Use Black for code formatting (line length: 88)
- Use meaningful variable and function names
- Add docstrings to public methods and classes
- Keep functions focused and small

### Commit Messages

Write clear, descriptive commit messages:

```
Add feature to handle X

- Implement Y functionality
- Add tests for Z
- Update documentation

Fixes #123
```

Good commit messages:
- ✅ `Add parameter validation for user endpoints`
- ✅ `Fix routing issue with nested resources`
- ✅ `Update README with authentication examples`

Poor commit messages:
- ❌ `fix bug`
- ❌ `update`
- ❌ `WIP`

### Pull Request Process

1. **Update Tests**: Add/update tests for your changes
2. **Update Documentation**: Update README.md if adding features
3. **Run Quality Checks**: Ensure all tests and linters pass
4. **Update CHANGES.md**: Add entry under "Unreleased" section
5. **Create Pull Request**: Use the PR template

#### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Changes Made
- Change 1
- Change 2

## Testing
- [ ] All tests pass
- [ ] Added new tests
- [ ] Manual testing completed

## Checklist
- [ ] Code follows project style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] No new warnings
```

## What to Contribute

### Ideas for Contributions

**Bug Fixes**
- Fix reported issues
- Improve error messages
- Handle edge cases

**Features**
- Async/await support
- OpenAPI/Swagger generation
- Additional authentication methods
- Request/response middleware
- Rate limiting
- Caching support

**Documentation**
- Improve examples
- Add tutorials
- Fix typos
- Add docstrings

**Tests**
- Increase coverage
- Add integration tests
- Add performance benchmarks

**Code Quality**
- Add type hints
- Refactor complex code
- Improve performance

### Areas Needing Help

Check the [Issues](https://github.com/cwaeland/courier/issues) page for:
- Issues labeled `good first issue`
- Issues labeled `help wanted`
- Open feature requests

## Development Tips

### Project Structure

```
courier/
├── courier/
│   ├── __init__.py           # Main Courier class
│   ├── courier_base.py       # Base class
│   ├── validation.py         # Validation utilities
│   └── routing/
│       ├── api_method.py     # APIMethod base class
│       ├── authenticator.py  # Authentication
│       ├── response_generator.py
│       └── exc/
│           └── __init__.py   # Exceptions
├── tests/                    # Test suite
├── setup.py                  # Package configuration
└── requirements.txt          # Dependencies
```

### Key Components

- **Courier**: Main WSGI application, handles routing setup
- **APIMethod**: Base class for all API endpoints
- **Authenticator**: Token-based authentication
- **ResponseGenerator**: Standardizes response format

### Testing Locally

Test your changes with a real WSGI server:

```python
# test_app.py
from courier import Courier
import os

app = Courier(
    web_root_path=os.path.join(os.path.dirname(__file__), "test_api"),
    web_root_name="test_api"
)

if __name__ == "__main__":
    from werkzeug.serving import run_simple
    run_simple('localhost', 5000, app, use_debugger=True, use_reloader=True)
```

## Debugging

### Enable Debug Logging

```python
import logging
from courier.courier_base import CourierBase

# Enable debug logging
CourierBase.set_level(logging.DEBUG)
```

### Common Issues

**Import Errors**: Ensure you're in the virtual environment and have run `pip install -e .`

**Tests Failing**: Make sure you have the latest dependencies: `pip install -r requirements-dev.txt`

**Routing Not Working**: Check that your API classes inherit from `APIMethod` and use the `@public()` decorator

## Getting Help

- Open an [Issue](https://github.com/cwaeland/courier/issues) for bugs
- Start a [Discussion](https://github.com/cwaeland/courier/discussions) for questions
- Check existing issues and PRs first

## Recognition

Contributors will be recognized in:
- README.md credits section
- CHANGES.md for their contributions
- GitHub contributors page

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

**Thank you for contributing to Courier!** 🎉
