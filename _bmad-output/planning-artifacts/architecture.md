---
stepsCompleted: [1, 2, 3, 4, 5, 6, 7, 8]
inputDocuments: ['_bmad-output/planning-artifacts/prd.md']
workflowType: 'architecture'
project_name: 'powerapps-helper'
user_name: 'Cash'
date: '2026-05-04'
lastStep: 8
status: 'complete'
completedAt: '2026-05-04'
---

# Architecture Decision Document

---

## 🚨 CRITICAL: LOCAL DEVELOPMENT REQUIREMENT 🚨

**MANDATORY: USE DOCKER FOR ALL LOCAL DEVELOPMENT**

The development system does NOT have Python or Node installed locally. All development, testing, and local execution MUST use Docker.

**Local Development Commands:**

```bash
# Development with hot reload (uses docker-compose.override.yml automatically)
docker compose up --watch

# Run unit tests (entrypoint: [] in test compose bypasses entrypoint.sh)
docker compose -f docker-compose.test.yml up --build --abort-on-container-exit

# Run DB migrations
docker compose -f docker-compose.dbmate.yml run --rm dbmate up
```

**DO NOT attempt to run `python`, `flask`, `pytest`, or `npm` directly — the system doesn't have these installed.**

---

## Project Context Analysis

### Requirements Overview

**Functional Requirements:**
PowerApps Helper is a code review tool for async mentor-mentee collaboration. Core capabilities:
- Authentication & Access Control: Simple access code auth (student + teacher), session-based with cached tokens
- Code Submission Management: Submit code with context, view status, resubmit, history
- Review & Annotation: Inline annotations by line, categorization, side-by-side diffs, status workflow
- Version Control & History: Immutable version tracking, compare versions, timestamps
- Archive & Data Management: Soft delete, archive/unarchive, filter active vs archived

**Not in MVP:**
- Real-time notifications (no WebSocket, no polling — manual page refresh)

**Authentication Model (SIMPLIFIED):**
- Two users only: student and teacher
- Access via environment-variable-defined access codes (plaintext comparison, no DB users table)
- `STUDENT_ACCESS_CODE` and `TEACHER_ACCESS_CODE` env vars
- Flask session-based auth (server-side session cookie)
- No user registration, no password hashing for access codes — they're just shared secrets

**Scale & Complexity:**
- 2 users, internal tool, no regulatory compliance
- Weekend MVP scope

### Technical Constraints & Dependencies

- **Timeline**: Weekend implementation
- **Infrastructure**: 2GB RAM VPS, one other service already running
- **Technology stack**: Flask + SQLite + Alpine.JS + DaisyUI/Tailwind (proven from film-zone)
- **Browser support**: Modern evergreen browsers only
- **Deployment model**: Docker container on VPS

---

## Foundation: film-zone Architecture

This project is built on the proven architecture from [CMeech/film-zone](https://github.com/CMeech/film-zone). We keep the following from that project:

**Kept (foundation features):**
- `features/actuator/` — health check endpoint
- `features/auth/` — auth view + service pattern (adapted for access-code-only)
- `features/dashboard/` — dashboard view (landing page after login)
- `features/db/` — SQLite connection helpers
- `libs/` — auth, cache, context, hash, init, logging, security, template utilities
- `config/` — environment-based config (EnvConfig, DevConfig, TestConfig)
- `tests/` — pytest with conftest.py fixtures
- Docker setup: Dockerfile, Dockerfile.dev, docker-compose.yml, docker-compose.override.yml, docker-compose.test.yml, docker-compose.dbmate.yml
- esbuild + Tailwind build pipeline
- nginx reverse proxy config

**Omitted (film-zone-specific features):**
- `features/announcements/`, `features/events/`, `features/games/`, `features/players/`, `features/teams/`, `features/users/`
- Any DB migrations related to those features
- Templates related to those features

---

## Core Architectural Decisions

### Technology Stack

| Layer | Technology | Rationale |
|-------|-----------|-----------|
| Backend | Flask 3.x + Gunicorn | Proven in film-zone, simple, Python |
| Database | SQLite (via dbmate migrations) | Single file, no server, sufficient for 2 users |
| Frontend JS | Alpine.JS (CSP build) | Lightweight reactivity, already in film-zone |
| Code Editor | CodeMirror 6 (`codemirror` meta-package) | Real editor UX, no syntax highlighting needed |
| CSS | Tailwind 4 + DaisyUI 5 | Utility-first + component library, proven |
| Build | esbuild + Tailwind CLI | Fast bundling, already configured |
| Testing | pytest | Already in requirements.txt and docker-compose.test.yml |
| Dev | Docker Compose with watch mode | Hot reload without local installs |
| Prod | Docker + Gunicorn | Single container deployment |

### Authentication

**No database users table.** Auth is access-code-based with server-side token caching (same pattern as film-zone):

```python
# config/env_config.py additions
STUDENT_ACCESS_CODE = get_env_var("STUDENT_ACCESS_CODE", None)
TEACHER_ACCESS_CODE = get_env_var("TEACHER_ACCESS_CODE", None)
```

**Login flow:**
1. User enters access code on login page
2. Server compares against `STUDENT_ACCESS_CODE` and `TEACHER_ACCESS_CODE` env vars
3. On match, generate a unique token (UUID + hash), store a Profile in Flask-Caching with role info
4. Set `session['auth_token']` to the generated token
5. On subsequent requests, look up token from session in cache to identify user and role

**Authorization:**
- Middleware decorator retrieves profile from cache via `session['auth_token']`
- `@login_required` — any authenticated user (valid token in cache)
- `@teacher_required` — token resolves to teacher role

### Database Schema (Minimal)

No users table. Only domain tables:

```sql
-- submissions
CREATE TABLE submissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    role TEXT NOT NULL,  -- 'student' or 'teacher' (who submitted)
    title TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'submitted',  -- submitted, under_review, needs_revision, approved
    archived INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- versions (immutable history, code lives here not on submissions)
CREATE TABLE versions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    submission_id INTEGER NOT NULL REFERENCES submissions(id),
    version_num INTEGER NOT NULL,
    code TEXT NOT NULL,
    description TEXT,
    test_notes TEXT,
    edited_code TEXT,  -- teacher's corrected version (NULL if no edits)
    created_by TEXT NOT NULL,  -- 'student' or 'teacher'
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- annotations
CREATE TABLE annotations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    version_id INTEGER NOT NULL REFERENCES versions(id),
    line_number INTEGER NOT NULL,
    type TEXT NOT NULL DEFAULT 'info',  -- error, warning, info, praise
    message TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- remarks (overall feedback on a submission)
CREATE TABLE remarks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    submission_id INTEGER NOT NULL REFERENCES submissions(id),
    message TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
```

Migrations managed by dbmate in `db/migrations/20260504010000_create_schema.sql`.

### API & Communication Patterns

**Server-rendered HTML + Alpine.JS for interactivity:**
- Flask renders Jinja2 templates
- Alpine.JS handles client-side state (modals, toggles, form validation)
- No SPA, no client-side routing
- Forms submit normally or via Alpine.JS `fetch()` for partial updates
- No WebSocket / real-time features in MVP. Manual refresh or page navigation for updates.

### Frontend Architecture

- **Templates**: Jinja2 with template inheritance (`base.html` → page templates)
- **CSS**: Tailwind 4 + DaisyUI 5 components (buttons, cards, modals, alerts)
- **JS**: Alpine.JS for interactivity, esbuild bundles from `assets/js/`
- **Code editor**: CodeMirror 6 via the `codemirror` meta-package (avoids duplicate `@codemirror/state` instances)
  - Import only from `codemirror` — do NOT import from `@codemirror/state` or `@codemirror/view` directly
  - Uses `basicSetup` + `EditorView` constructor API (no `EditorState.create()`)
  - Used for code submission (student editing) and code display (read-only in detail view)
  - Bundled via esbuild as a separate entry point at `static/js/components/editor/editor.js`
  - Exposes `window.createEditor(element, options)` for use in templates

---

## Project Structure

```
powerapps-helper/
├── app.py                           # Flask app factory
├── requirements.txt                 # Python dependencies
├── package.json                     # Node deps (Tailwind, Alpine, esbuild, CodeMirror)
├── esbuild.config.js                # JS bundler config
├── Dockerfile                       # Production image (multi-stage)
├── Dockerfile.dev                   # Dev image with hot reload
├── docker-compose.yml               # Production compose
├── docker-compose.override.yml      # Dev overrides (watch mode, bundler)
├── docker-compose.test.yml          # Test runner (entrypoint: [] override)
├── docker-compose.dbmate.yml        # DB migration runner
├── .dockerignore
├── .gitignore
│
├── config/
│   ├── config.py                    # Config selector (dev/test/env)
│   ├── env_config.py                # All env vars with defaults (PAH_ prefix for cache)
│   ├── dev_config.py                # Dev overrides
│   └── test_config.py               # Test overrides
│
├── features/
│   ├── actuator/
│   │   └── health_view.py           # GET /actuator/health
│   ├── auth/
│   │   ├── auth_view.py             # Login/logout routes
│   │   └── auth_service.py          # Access code validation + token generation
│   ├── dashboard/
│   │   └── dashboard_view.py        # GET /dashboard
│   ├── db/
│   │   └── db.py                    # SQLite connection helpers
│   ├── submissions/
│   │   ├── submission_view.py       # Submission CRUD + diff + resubmit + archive routes
│   │   └── submission_repository.py # All DB queries (submissions, versions, annotations, remarks)
│   ├── review/
│   │   └── review_view.py           # Review/annotation routes (uses submission_repository)
│   └── register_views.py            # Blueprint registration
│
├── libs/
│   ├── auth/                        # Auth decorators (require_auth, require_teacher), profile
│   ├── cache/                       # Flask-Caching setup
│   ├── context/                     # Request context (current user profile)
│   ├── hash/                        # Token generation
│   ├── init/
│   │   └── init_app.py              # App setup orchestration
│   ├── logging/                     # Structured logging
│   ├── security/                    # Rate limiting, security headers, CSRF
│   └── template/                    # Jinja2 filters
│
├── templates/
│   ├── base-nav/
│   │   └── base-nav.html            # Base layout (nav, DaisyUI theme)
│   ├── auth/
│   │   └── login.html               # Access code login form
│   ├── dashboard/
│   │   └── dashboard.html           # Landing page after login
│   ├── submissions/
│   │   ├── list.html                # Submission list (active/archived tabs)
│   │   ├── detail.html              # Single submission view + version history
│   │   ├── create.html              # New submission form
│   │   ├── resubmit.html            # Resubmit form (pre-filled)
│   │   └── diff.html                # Side-by-side diff view
│   ├── review/
│   │   └── review.html              # Review interface (editable code + annotations)
│   └── test/
│       └── editor-test.html         # Temporary CodeMirror test page (TODO: remove)
│
├── assets/
│   ├── css/
│   │   └── input.css                # Tailwind input (imports, custom)
│   └── js/
│       ├── app.js                   # Alpine.JS entry
│       └── components/
│           └── editor/
│               └── editor.js        # CodeMirror 6 setup (imports from 'codemirror' meta-package only)
│
├── static/                          # Built assets (generated)
│   ├── css/
│   │   └── tailwind.css             # Built Tailwind output
│   └── js/
│       ├── alpine/                  # Built Alpine.JS
│       ├── gsap/                    # Built GSAP
│       └── components/
│           └── editor/
│               └── editor.js        # Built CodeMirror bundle
│
├── db/
│   └── migrations/
│       └── 20260504010000_create_schema.sql
│
├── entrypoint/
│   └── entrypoint.sh               # Docker entrypoint (runs dbmate up + gunicorn/flask)
│
├── nginx/                           # Nginx config for production
│
└── tests/
    ├── conftest.py                  # pytest fixtures (app, client, schema apply, table cleanup)
    ├── actuator/
    │   └── test_health.py
    ├── auth/
    │   └── test_auth.py
    ├── dashboard/
    │   └── test_dashboard.py
    ├── submissions/
    │   ├── test_create_submission.py
    │   ├── test_list_submissions.py
    │   ├── test_view_submission.py
    │   ├── test_diff.py
    │   ├── test_resubmit.py
    │   ├── test_version_history.py
    │   └── test_archive.py
    └── review/
        └── test_review.py
```

---

## Implementation Patterns

### Naming Conventions

- **Python files**: snake_case (`submission_view.py`, `auth_service.py`)
- **Database tables**: snake_case, plural (`submissions`, `annotations`)
- **Database columns**: snake_case (`created_at`, `version_num`)
- **Templates**: snake_case in feature directories (`list.html`, `detail.html`)
- **Routes**: kebab-case URLs (`/submissions/create`, `/review/{id}`)
- **CSS classes**: DaisyUI components + Tailwind utilities

### Feature Pattern

Each feature follows the film-zone pattern:
- `*_view.py` — Flask Blueprint with route handlers
- `*_repository.py` — Database queries (uses `features/db/db.py` helpers)
- `*_service.py` — Business logic (only if needed, skip for simple CRUD)

### Error Handling

- Flash messages for user-facing errors
- Python logging for server errors
- Return appropriate HTTP status codes
- Never expose internal errors to users

### Auth Pattern

```python
from functools import wraps
from flask import session, redirect, flash
from libs.cache.cache import get_value

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = session.get('auth_token')
        if not token or get_value(token) is None:
            return redirect('/login')
        return f(*args, **kwargs)
    return decorated

def teacher_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = session.get('auth_token')
        profile = get_value(token) if token else None
        if not profile or profile.role != 'teacher':
            flash('Access denied')
            return redirect('/dashboard')
        return f(*args, **kwargs)
    return decorated
```

### Database Query Pattern

All queries use context managers to prevent connection leaks, with `row_factory` for dict results:

```python
from features.db.db import get_connection

def _dict_factory(cursor, row):
    return {col[0]: row[idx] for idx, col in enumerate(cursor.description)}

def get_submission(submission_id):
    with get_connection() as conn:
        conn.row_factory = _dict_factory
        return conn.execute("SELECT * FROM submissions WHERE id = ?", (submission_id,)).fetchone()

def create_submission(role, title):
    with get_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT INTO submissions (role, title) VALUES (?, ?)", (role, title))
        conn.commit()
        return c.lastrowid
```

All repository functions live in `features/submissions/submission_repository.py` (shared by both submission and review views).

---

## Testing

**Yes, the stack supports unit tests.** The project includes:

- `pytest==8.3.5` in requirements.txt
- `tests/conftest.py` with Flask test client fixtures, schema application, and table cleanup between tests
- `docker-compose.test.yml` with `entrypoint: []` to bypass entrypoint.sh and run pytest directly:

```bash
docker compose -f docker-compose.test.yml up --build --abort-on-container-exit
```

**conftest.py pattern:**
- Creates app via `create_app()` from `app.py`
- Applies migration SQL with `IF NOT EXISTS` (no dbmate in test)
- Cleans all tables before each test (DELETE, not DROP)
- Disables CSRF for test client

Test structure mirrors features:
```
tests/
├── conftest.py
├── actuator/
│   └── test_health.py
├── auth/
│   └── test_auth.py
├── dashboard/
│   └── test_dashboard.py
├── submissions/
│   ├── test_create_submission.py
│   ├── test_list_submissions.py
│   ├── test_view_submission.py
│   ├── test_diff.py
│   ├── test_resubmit.py
│   ├── test_version_history.py
│   └── test_archive.py
└── review/
    └── test_review.py
```

---

## Environment Variables

```bash
# Auth
STUDENT_ACCESS_CODE=<shared-secret-for-student>
TEACHER_ACCESS_CODE=<shared-secret-for-teacher>

# Flask
FLASK_SECRET_KEY=<random-session-key>  # MUST be set in production (no safe default)
FLASK_ENV=development|production
FLASK_DEBUG=1|0

# Database
DB_FILE=stats-data/stats.db
DATABASE_URL=sqlite:stats-data/stats.db  # Used by dbmate

# Session
PERMANENT_SESSION_LIFETIME=86400  # 24 hours
SESSION_COOKIE_SECURE=True        # production only
SESSION_COOKIE_SAMESITE=Strict

# Cache (PAH_ prefix to avoid collision with other apps on same VPS)
PAH_CACHE_TYPE=SimpleCache|RedisCache
PAH_CACHE_REDIS_HOST=localhost
PAH_CACHE_REDIS_PORT=6379
PAH_CACHE_REDIS_DB=1              # DB 1 to avoid collision (other app uses DB 0)
PAH_CACHE_REDIS_PASSWORD=<optional>

# Logging
LOG_LEVEL=DEBUG|INFO
```

---

## Deployment

**Production:** Single Docker container via `docker-compose.yml`
- Multi-stage build: Node (build assets) → Python (run app)
- Gunicorn serves Flask app
- dbmate runs migrations on container start (entrypoint.sh)
- SQLite data persisted via Docker volume
- Nginx reverse proxy for TLS termination

**Development:** `docker compose up --watch`
- Dockerfile.dev with both Python and Node
- File sync via Docker Compose watch mode
- Bundler service watches assets and rebuilds Tailwind + JS
- Flask debug mode with auto-reload

---

## Architecture Status: COMPLETE ✅

This architecture is ready for iterative implementation. Start with:
1. Project scaffolding (copy film-zone foundation)
2. Simplified auth (access codes from env vars)
3. Dashboard
4. Submissions feature
5. Review feature (later iteration)
6. Real-time notifications (later iteration)
