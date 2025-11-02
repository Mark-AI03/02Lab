# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) whenever we start cutting tagged releases.

## [Unreleased]
### Added
- Introduced glassmorphism-inspired shared layout with navigation bar, animated background, and 3D tilt cards.
- Created centralized styling (`static/css/main.css`) and interactivity script (`static/js/main.js`) for validation, loading states, and password toggles.
- Implemented user management console with account listing, single deletion, and bulk removal (`/manage-users`).
- Added pytest suite covering auth, dashboard persistence, PDF export, and admin operations (`tests/test_app.py`).
- Authored comprehensive project documentation (`README.md`).

### Changed
- Refined all templates (`register.html`, `login.html`, `dashboard.html`, `search.html`) to extend the new base layout and use modern form designs.
- Updated models and routes to enforce one-to-one `User`-`Profile` relationship with cascading deletes.

### Fixed
- Resolved `UnmappedInstanceError` when deleting users by adjusting relationship configuration and deletion logic.
- Replaced `Query.get` usage with `db.session.get` in critical paths to align with SQLAlchemy 2.x best practices.

[Unreleased]: https://github.com/your-user/your-repo/compare/HEAD~0...HEAD
