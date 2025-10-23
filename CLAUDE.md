# Courier Project Context

> **For AI Assistants & Future Reference**
> This document provides context on the Courier project history, architecture, and decision-making.

---

## Project Overview

**Courier** is a lightweight, package-based routing framework for building RESTful APIs in Python.

- **Created:** 2014-2015 by Cameron Waeland
- **Dormant Period:** 2015-2025 (10 years)
- **Resurrected:** October 2025
- **Current Version:** 0.3.1
- **Status:** Fully modernized, tested, documented, ready for public release

### Core Concept

Courier automatically maps Python package structures to URL routes. Developers organize API classes into packages, and Courier discovers and registers routes automatically without manual configuration.

**Example:**
```
api/users.py → /users/
api/posts.py → /posts/
api/admin/settings.py → /admin/settings/
```

---

## Modernization Journey (October 2025)

### The Problem

After 10 years of dormancy, Courier had:
- ❌ Python 2.x codebase (unsupported since 2020)
- ❌ Outdated dependencies (7-10 years old)
- ❌ Unmaintained Selector library (abandoned ~2010)
- ❌ No tests
- ❌ No documentation
- ❌ No CI/CD

### The Solution: 6-PR Modernization

#### **PR #1: Python 3.8+ Migration** ✅ Merged
**Branch:** `claude/repo-description-011CULUPC3o8TsdhCyUGUtoe`
**Commit:** `fa42681`

**Changes:**
- Migrated from Python 2.x to Python 3.8+
- Fixed all Python 2 syntax:
  - `basestring` → `str`
  - `unicode()` → `str()`
  - `.iteritems()` → `.items()`
  - `urllib.unquote` → `urllib.parse.unquote`
  - `im_class` → `__self__.__class__`
- Fixed relative imports
- Added Python 3.8-3.12 classifiers
- Bumped version to 0.2.0

**Decision:** Dropped Python 2 support entirely (breaking change but necessary)

---

#### **PR #2: Dependency Updates** ✅ Merged (with PR #1)
**Changes:**
- Updated **Voluptuous**: 0.8.5 → ≥0.14.2 (7 years of improvements)
- Updated **itsdangerous**: 0.24 → ≥2.2.0 (major version jump)
- Added `requirements.txt` and `requirements-dev.txt`
- Removed deprecated `setup_requires` and `tests_require`

**Note:** Initially targeting 0.15.2 for Voluptuous, but that version doesn't exist. Corrected to 0.14.2.

---

#### **PR #3: Replace Selector with Werkzeug** ✅ Merged
**Branch:** `claude/werkzeug-migration-011CULUPC3o8TsdhCyUGUtoe`
**Commit:** `1773884`

**The Problem:**
- Selector library was unmaintained for ~10 years
- No Python 3 updates
- Security and compatibility risks

**The Solution:**
Replaced Selector with **Werkzeug ≥3.0.0** (from Pallets, makers of Flask)

**Why Werkzeug:**
1. ✅ Actively maintained by Pallets organization
2. ✅ Battle-tested (powers Flask)
3. ✅ Modern Python 3 support
4. ✅ Regular security updates
5. ✅ Comprehensive routing capabilities
6. ✅ Better HTTP exception handling

**Changes:**
- Complete rewrite of `courier/__init__.py` (~240 lines)
- Used `werkzeug.routing.Map` and `werkzeug.routing.Rule`
- Proper HTTP exception handling (404, 405)
- Maintained backward compatibility with public API
- Bumped version to 0.3.0 (major change)

**Alternatives Considered:**
- **FastAPI/Starlette:** Too big a change (WSGI → ASGI)
- **Keep Selector:** Security risk, unmaintained
- **Werkzeug:** ✅ Best balance of stability and minimal changes

---

#### **PR #4: Test Suite & CI/CD** ✅ Merged
**Branch:** `claude/add-tests-011CULUPC3o8TsdhCyUGUtoe`
**Commit:** `9f0241d`, `a69ca3d` (voluptuous fix)

**Added:**
- **19+ comprehensive tests** across 3 test modules:
  - `test_api_method.py` - Utility functions, transformations, serialization
  - `test_validation.py` - Validation functions
  - `test_courier.py` - Routing, CORS, error handling
- **GitHub Actions CI/CD**:
  - Tests across Python 3.8, 3.9, 3.10, 3.11, 3.12
  - Code coverage with Codecov integration
- **pytest** configuration
- Updated `.gitignore`
- Bumped version to 0.3.1

**Issue Fixed:** Corrected voluptuous version requirement from 0.15.2 (doesn't exist) to 0.14.2

---

#### **PR #5: Fix README Binary Encoding** ✅ Merged
**Branch:** `claude/fix-readme-binary-011CULUPC3o8TsdhCyUGUtoe`
**Commit:** `2c578d1`

**Problem:** README.md contained null bytes, making Git treat it as binary

**Solution:** Removed all null bytes (286 bytes of binary data)

---

#### **PR #6: Fix README Formatting** ✅ Merged
**Branch:** `claude/fix-readme-formatting-011CULUPC3o8TsdhCyUGUtoe`
**Commit:** `2a488dc`

**Problem:** Previous fix removed line breaks, making README unreadable

**Solution:** Restored proper markdown formatting with correct line breaks, spacing, and structure

---

#### **PR #7: Documentation** ✅ Merged
**Branch:** `claude/add-documentation-011CULUPC3o8TsdhCyUGUtoe`
**Commit:** `8a5f6e3`

**Added:**
- **README.md** (443 lines)
  - Complete usage guide
  - Installation instructions
  - Quick start with full example
  - Validation, authentication, error handling
  - Advanced patterns
  - Deployment guides
- **LICENSE.md** - MIT License with proper copyright (2015-2025)
- **CONTRIBUTING.md** - Contribution guidelines, dev setup, PR process
- **CHANGES.md** - Complete changelog following Keep a Changelog format
- **Example Blog API** (`examples/blog_api/`)
  - User management (CRUD)
  - Blog post management (CRUD)
  - Nested resources (user's posts)
  - Full working example with README

---

## Technical Architecture

### Core Components

**1. Courier (`courier/__init__.py`)**
- Main WSGI application
- Route discovery and registration
- Uses Werkzeug's `Map` and `Rule` for routing
- Handles CORS, OPTIONS, 404, 405 responses

**2. APIMethod (`courier/routing/api_method.py`)**
- Base class for all API endpoints
- `@public()` decorator to expose methods
- Parameter transformation (camelCase ↔ snake_case)
- Schema validation (Voluptuous)
- JSON serialization (datetime, Decimal, custom types)
- Request/response pipeline

**3. Authenticator (`courier/routing/authenticator.py`)**
- Token-based authentication using itsdangerous
- Signature validation with expiration

**4. ResponseGenerator (`courier/routing/response_generator.py`)**
- Standardized JSON response format

**5. Validation (`courier/validation.py`)**
- Custom Voluptuous validators (Email, not_match)

### Request Flow

1. **Route Discovery** (initialization)
   - Scan package structure
   - Find classes inheriting from `APIMethod`
   - Register routes with Werkzeug

2. **Request Handling**
   - Werkzeug matches route and method
   - Extract parameters from URL and body
   - Transform camelCase → snake_case
   - Validate against schema (Voluptuous)
   - Authenticate if required (itsdangerous)
   - Execute endpoint method
   - Transform response snake_case → camelCase
   - Return standardized JSON

3. **Response Format**
   ```json
   {
     "status": "success",
     "code": null,
     "message": null,
     "signature": null,
     "return_value": { ... }
   }
   ```

---

## Current State (v0.3.1)

### What's Complete ✅
- Python 3.8-3.12 support
- Modern dependencies (Werkzeug, Voluptuous, itsdangerous)
- No unmaintained dependencies
- 19+ tests with CI/CD across 5 Python versions
- Comprehensive documentation
- Example application
- Ready for public release

### What's Ready to Do Next

#### Immediate (Before Going Public)
1. **Repository About Section**
   - Add short description: "A lightweight Python framework that automatically maps package structures to RESTful API routes"
   - Add topics: `python`, `rest-api`, `framework`, `wsgi`, `routing`, `werkzeug`

2. **Make Repository Public**
   - Currently private
   - All documentation ready

3. **Publish to PyPI**
   - Package is ready
   - Need PyPI account setup
   - Use `python -m build` and `twine upload`

#### Future Enhancements (Optional)
1. **Type Hints** - Add throughout codebase
2. **Modern Packaging** - Migrate setup.py → pyproject.toml
3. **Async Support** - Add async/await support
4. **OpenAPI/Swagger** - Auto-generate API documentation
5. **More Examples** - Authentication, complex routing, etc.

---

## Known Issues / Incomplete Work

### Private Sample Repositories

**cwaeland/overnight** and **cwaeland/courier-sample**
- Status: Private, incomplete
- Purpose: Unknown (dormant for 10 years)
- Action Needed: Analyze to determine if features need to be built into Courier
- Access Issue: Cannot clone via local proxy (not authorized)

**To Analyze Later:**
1. Clone locally and copy into courier repo for analysis, OR
2. Make temporarily public, OR
3. Describe what they were meant to demonstrate

---

## Dependencies

### Production (`requirements.txt`)
```
werkzeug>=3.0.0
voluptuous>=0.14.2
itsdangerous>=2.2.0
```

### Development (`requirements-dev.txt`)
```
pytest>=8.0.0
pytest-cov>=4.1.0
ruff>=0.1.0
black>=24.0.0
mypy>=1.8.0
```

---

## Git Workflow Notes

### Branch Naming Convention
All modernization branches: `claude/<description>-011CULUPC3o8TsdhCyUGUtoe`

### Remote Configuration
Uses local proxy: `http://local_proxy@127.0.0.1:<port>/git/cwaeland/courier`

### PR Strategy
- Small, focused PRs
- Each PR builds on previous
- Clear commit messages with "Generated with Claude Code" footer
- Rebase onto master after each merge

---

## Key Design Decisions

### Why Drop Python 2?
- Python 2 EOL since January 2020
- Modern libraries require Python 3
- No security updates for Python 2
- Necessary for modernization

### Why Werkzeug over Alternatives?
- **Not FastAPI**: Too big a shift (WSGI → ASGI), would break compatibility
- **Not Keep Selector**: Unmaintained, security risk
- **Werkzeug**: Perfect balance - modern, maintained, WSGI-compatible

### Why Not Async?
- WSGI compatibility maintained
- Most use cases don't need async
- Can add async support later without breaking changes

### Why Voluptuous over Pydantic?
- Already using Voluptuous
- Pydantic requires significant refactoring
- Voluptuous still maintained and works well
- Can migrate to Pydantic later if needed

---

## Testing Strategy

### Test Coverage
- **APIMethod utilities** - Parameter transformation, serialization
- **Validation** - Email, custom validators
- **Routing** - Initialization, endpoints, CORS, errors

### CI/CD
- **Multi-version testing** - Python 3.8-3.12
- **Code coverage** - Tracked via Codecov
- **Automated** - Runs on every push and PR

---

## Documentation Philosophy

### README.md
- **Beginner-friendly** - Clear explanations, copy-paste examples
- **Comprehensive** - Installation, quick start, advanced usage
- **Professional** - Badges, proper formatting, sections

### CONTRIBUTING.md
- **Welcoming** - Encourages contributions from all skill levels
- **Practical** - Dev setup, testing, code quality
- **Clear** - PR process, what to contribute

### CHANGES.md
- **Standard format** - Keep a Changelog
- **Semantic versioning** - Links to releases
- **Complete history** - All versions documented

---

## Lessons Learned

1. **Null Bytes in Files**: The README binary issue was caused by null bytes embedded in the file. Always verify file encoding.

2. **Version Verification**: Always verify package versions exist on PyPI before specifying them (voluptuous 0.15.2 doesn't exist).

3. **Test Before Refactoring**: Should have written tests first, but better late than never.

4. **Documentation Matters**: Empty README makes the project look abandoned, even if code is solid.

5. **Small PRs Work**: Breaking modernization into 6 PRs made review and merging manageable.

---

## Future Maintainers: Quick Start

### To Continue Development
```bash
git clone <repo-url>
cd courier
pip install -r requirements.txt
pip install -r requirements-dev.txt
pip install -e .
```

### To Run Tests
```bash
pytest
pytest --cov=courier --cov-report=html
```

### To Make Changes
1. Create branch: `git checkout -b feature/your-feature`
2. Make changes
3. Run tests: `pytest`
4. Format code: `black courier/ tests/`
5. Lint: `ruff check courier/ tests/`
6. Commit with clear message
7. Push and create PR

### To Publish to PyPI
```bash
python -m build
twine upload dist/*
```

---

## Contact & History

**Original Creator:** Cameron Waeland (cameron@waeland.com)
**Modernization:** October 2025 via Claude Code
**License:** MIT

**Version History:**
- v0.1.0 (2014-02-04) - Initial release
- v0.2.0 (2025-10-21) - Python 3 migration
- v0.2.1 (2025-10-21) - Dependency updates
- v0.3.0 (2025-10-21) - Werkzeug migration
- v0.3.1 (2025-10-22) - Tests and CI/CD

---

**Last Updated:** October 23, 2025
