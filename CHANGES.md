# Changelog

All notable changes to Courier will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Comprehensive README.md with examples and usage guide
- MIT LICENSE.md with proper copyright notice
- CONTRIBUTING.md with detailed contribution guidelines
- Example blog API application demonstrating Courier features
- GitHub issue and PR templates (future)

### Changed
- Documentation structure improved for public release
- Examples added to help new users get started

## [0.3.1] - 2025-10-22

### Fixed
- Corrected voluptuous version requirement from 0.15.2 to 0.14.2
- Fixed GitHub Actions CI failure

### Added
- Comprehensive test suite with pytest
  - 19+ tests covering core functionality
  - Tests for APIMethod utility functions
  - Tests for validation functions
  - Tests for Courier routing
- GitHub Actions CI/CD pipeline
  - Multi-version testing (Python 3.8-3.12)
  - Code coverage reporting
  - Codecov integration
- pytest configuration (pytest.ini)
- Updated .gitignore with modern patterns

## [0.3.0] - 2025-10-21

### Changed
- **BREAKING**: Replaced unmaintained Selector library with Werkzeug >= 3.0.0
- Complete rewrite of routing system using werkzeug.routing
- Improved HTTP exception handling (404, 405)
- Better WSGI request/response handling

### Added
- Proper HTTP exception classes from Werkzeug
- Enhanced error handling with structured responses

### Deprecated
- Selector dependency completely removed

### Notes
- This is a major version bump due to the Selector → Werkzeug migration
- Public API remains backward compatible
- Internal routing implementation significantly improved

## [0.2.1] - 2025-10-21

### Changed
- Updated voluptuous from 0.8.5 to >= 0.14.2
- Updated itsdangerous from 0.24 to >= 2.2.0
- Removed deprecated setup_requires and tests_require

### Added
- requirements.txt for production dependencies
- requirements-dev.txt for development dependencies
  - pytest >= 8.0.0
  - pytest-cov >= 4.1.0
  - ruff >= 0.1.0
  - black >= 24.0.0
  - mypy >= 1.8.0

## [0.2.0] - 2025-10-21

### Changed
- **BREAKING**: Dropped Python 2.x support
- Minimum Python version is now 3.8
- Updated all Python 2 syntax to Python 3
  - Replaced `basestring` with `str`
  - Replaced `unicode()` with `str()`
  - Replaced `.iteritems()` with `.items()`
  - Updated `urllib` imports to `urllib.parse`
  - Fixed method introspection (`im_class` → `__self__.__class__`)

### Added
- Python version classifiers (3.8, 3.9, 3.10, 3.11, 3.12)
- long_description_content_type for better PyPI rendering
- Automatic package discovery with find_packages()

### Fixed
- Fixed relative imports to absolute imports
- Corrected WSGI bytes vs strings handling for Python 3

### Notes
- This release modernizes Courier for Python 3
- No API changes - existing code should work without modifications (except Python 3.8+ requirement)

## [0.1.0] - 2014-02-04

### Added
- Initial release
- Package-based routing framework
- APIMethod base class for endpoints
- Automatic route discovery from package structure
- Request parameter validation with Voluptuous
- Token-based authentication with itsdangerous
- CORS support
- camelCase ↔ snake_case parameter transformation
- JSON response serialization
- Error handling with structured responses
- WSGI compliance

### Dependencies
- selector == 0.10.1
- voluptuous == 0.8.5
- itsdangerous == 0.24

---

## Version History Summary

- **0.3.1** (2025-10-22): Tests and CI/CD
- **0.3.0** (2025-10-21): Werkzeug migration
- **0.2.1** (2025-10-21): Dependency updates
- **0.2.0** (2025-10-21): Python 3 migration
- **0.1.0** (2014-02-04): Initial release

[Unreleased]: https://github.com/cwaeland/courier/compare/v0.3.1...HEAD
[0.3.1]: https://github.com/cwaeland/courier/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/cwaeland/courier/compare/v0.2.1...v0.3.0
[0.2.1]: https://github.com/cwaeland/courier/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/cwaeland/courier/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/cwaeland/courier/releases/tag/v0.1.0
