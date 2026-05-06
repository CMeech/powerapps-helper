---
inputDocuments: ['_bmad-output/planning-artifacts/architecture.md']
project_name: 'powerapps-helper'
date: '2026-05-04'
status: 'complete'
---

# powerapps-helper - Dev Tasks

Flat list of implementation tasks in dependency order. Each task is self-contained and results in a working increment.

---

## Task 1: Repo Cleanup (from film-zone clone) ✅

After cloning film-zone as the starting point, remove all domain-specific code and rename artifacts to fit powerapps-helper.

**Done when:**
- `features/register_views.py` only registers: `actuator`, `auth`, `dashboard` blueprints (remove announcements, events, games, players, teams, users, etc.)
- Deleted feature directories: `features/announcements/`, `features/events/`, `features/games/`, `features/players/`, `features/teams/`, `features/users/`
- Deleted templates for removed features (keep `base.html`, `auth/`, `dashboard/`)
- `game_schema.json` (or similar) renamed to `demo_schema.json` or removed if not needed
- Removed any film-zone-specific DB migrations from `db/migrations/`
- Removed film-zone-specific tests from `tests/` (keep `conftest.py`, `tests/actuator/`)
- Updated `README.md` to say "powerapps-helper"
- `config/env_config.py` updated: remove film-zone-specific vars (e.g. team-related), add `STUDENT_ACCESS_CODE` and `TEACHER_ACCESS_CODE`
- `libs/auth/` adapted: remove team/player-specific logic, keep token + cache pattern
- `docker compose up --watch` starts cleanly with no import errors
- `/actuator/health` returns 200
- `/login` renders without errors (even if auth logic isn't wired yet)
- Existing pytest suite passes (no broken imports from deleted features)

---

## Task 2: Project Setup (new dependencies + base template) ✅

> **TODO:** Remove `/test/editor` route and `templates/test/` once CodeMirror is used in a real page.

Add powerapps-helper-specific dependencies and set up the base UI.

**Done when:**
- `package.json` includes `codemirror` (base), `@codemirror/view`, `@codemirror/state`, `@codemirror/basic-setup` (or minimal equivalent for line numbers + base editor)
- `esbuild.config.js` bundles CodeMirror alongside Alpine.JS
- Base template (`templates/base.html`) renders with DaisyUI + Tailwind + nav bar
- A simple page confirms CodeMirror loads in the browser (can be a temp test page, removed later)
- `docker compose up --watch` starts the app and bundler with hot reload
- `docker compose -f docker-compose.test.yml up --build --abort-on-container-exit` runs pytest

---

## Task 3: Authentication (Access Code Login) ✅

Single login page. User enters access code, server matches against env vars, generates token, stores profile in cache.

**Done when:**
- `features/auth/auth_view.py` has routes: `GET /login`, `POST /login`, `GET /logout`
- `features/auth/auth_service.py` compares input against `STUDENT_ACCESS_CODE` and `TEACHER_ACCESS_CODE` env vars
- On match: generates unique token, stores Profile (with role) in Flask-Caching, sets `session['auth_token']`
- On mismatch: flash error "Invalid access code", re-render login page
- Logout clears session and redirects to `/login`
- `@login_required` decorator checks token in cache, redirects to `/login` if invalid
- `@teacher_required` decorator checks role is `'teacher'`, flashes error and redirects if not
- Unauthenticated requests to protected routes redirect to `/login`
- Session lifetime is 24 hours (`PERMANENT_SESSION_LIFETIME`)
- Failed login attempts are logged
- Test: `tests/auth/test_auth.py` covers login success (both roles), login failure, logout, and protected route redirect

---

## Task 4: Dashboard ✅

Landing page after login. Shows role-appropriate content.

**Done when:**
- `features/dashboard/dashboard_view.py` has route: `GET /dashboard` (protected with `@login_required`)
- Template shows welcome message with user role
- Navigation bar shows: app name, dashboard link, submissions link, logout button
- Navigation is in `base.html` and visible on all authenticated pages
- After login, user is redirected to `/dashboard`
- Test: `tests/dashboard/test_dashboard.py` covers authenticated access and redirect when unauthenticated

---

## Task 5: Database Schema ✅

Create the submission/version/annotation/remarks tables via dbmate migration.

**Done when:**
- `db/migrations/001_create_schema.sql` creates tables: `submissions`, `versions`, `annotations`, `remarks`
- Schema matches architecture doc (see architecture.md "Database Schema" section)
- `docker compose -f docker-compose.dbmate.yml run --rm dbmate up` applies migration
- `entrypoint.sh` runs dbmate migrations on container start

---

## Task 6: Create Submission ✅

Student submits code with context using CodeMirror editor.

**Done when:**
- `features/submissions/submission_view.py` has route: `GET /submissions/new` (protected, any role)
- Template has form with: Title (text input), Code (CodeMirror 6 editor, no syntax highlighting, line numbers enabled), Description (textarea), Test Notes (textarea)
- CodeMirror value is synced to a hidden input on form submit
- `POST /submissions` creates a submission record (status='submitted', role from session) and a version record (version_num=1)
- `features/submissions/submission_repository.py` handles DB queries
- On success: flash "Submission created", redirect to `/submissions`
- On validation failure (missing title or code): re-render form with errors
- Test: `tests/submissions/test_create_submission.py` covers creation and validation

---

## Task 7: Submission List ✅

View all submissions with status badges.

**Done when:**
- `GET /submissions` (protected) shows list of active (non-archived) submissions
- Student sees only their own submissions; teacher sees all
- Each item shows: title, status badge (color-coded via DaisyUI badge component), created date, version count
- Status colors: submitted=info, under_review=warning, needs_revision=error, approved=success
- Sorted by most recent first
- "New Submission" button links to `/submissions/new`
- Empty state: "No submissions yet" with link to create
- Test: `tests/submissions/test_list_submissions.py` covers list filtering by role

---

## Task 8: View Submission Detail ✅

View a single submission with code, context, and annotations.

**Done when:**
- `GET /submissions/<id>` (protected) shows submission detail
- Student can only view their own; teacher can view any
- Shows: title, status badge, version number, code in read-only CodeMirror, description, test notes, created date
- If annotations exist on current version: displayed inline below their respective lines (colored by type)
- If remarks exist: shown in a section below the code
- Teacher sees "Review" button linking to `/review/<id>`
- Student sees "Resubmit" button when status is `needs_revision`
- 403 if student tries to view another's submission; 404 if not found
- Test: `tests/submissions/test_view_submission.py` covers access control

---

## Task 9: Review Page (Teacher) ✅

Teacher reviews code, adds annotations, remarks, and updates status.

**Done when:**
- `GET /review/<id>` (protected, `@teacher_required`) shows review interface
- Shows: submission title, student's description and test notes
- Code displayed in editable CodeMirror (teacher can edit to demonstrate corrections)
- Line numbers are clickable — clicking opens an inline annotation form (type dropdown + message textarea + Save/Cancel)
- "Overall Remarks" textarea below the code
- Status dropdown: submitted, under_review, needs_revision, approved
- "Save Review" button
- `POST /review/<id>` saves: annotations to `annotations` table, remarks to `remarks` table, updates submission status, saves edited code (if changed) to `versions.edited_code` column
- On success: flash "Review saved", redirect to `/submissions`
- 403 if student accesses this route
- Test: `tests/review/test_review.py` covers saving annotations, remarks, status update

---

## Task 10: Diff View ✅

Side-by-side diff comparing original code to teacher's edits, or comparing two versions.

**Done when:**
- `GET /submissions/<id>/diff` shows side-by-side diff
- If teacher edited code: left = original, right = teacher's edits
- Uses Python `difflib` for generating unified/side-by-side diff (no external library needed)
- Diff rendered in HTML with DaisyUI styling: deleted lines red, added lines green, context lines neutral
- Both sides show line numbers
- "Back to Submission" link returns to detail view
- Only shown when `edited_code` exists on the version OR when comparing two versions
- `GET /submissions/<id>/diff?from=1&to=2` compares version 1 code to version 2 code
- Test: `tests/submissions/test_diff.py` covers diff generation

---

## Task 11: Resubmit (New Version) ✅

Student resubmits improved code after feedback.

**Done when:**
- `GET /submissions/<id>/resubmit` (protected, student only, only when status=`needs_revision`)
- Form pre-filled with previous version's code, description, test notes (editable)
- Code in CodeMirror editor (editable)
- `POST /submissions/<id>/resubmit` creates new version record (version_num incremented), resets submission status to `submitted`
- On success: flash "Version N submitted", redirect to `/submissions/<id>`
- Test: `tests/submissions/test_resubmit.py` covers version creation and status reset

---

## Task 12: Version History ✅

View all versions of a submission and navigate between them.

**Done when:**
- Submission detail page shows "Version History" section listing all versions (version number, date, author)
- Clicking a version shows that version's code, description, test notes, and annotations
- "Compare Versions" UI: two dropdowns (from/to) + "Show Diff" button → navigates to diff view with query params
- Current version is highlighted in the list
- Test: `tests/submissions/test_version_history.py` covers listing and navigation

---

## Task 13: Archive & Unarchive ✅

Teacher can archive/unarchive submissions.

**Done when:**
- Submission list has "Active" / "Archived" filter tabs
- Teacher sees "Archive" button on approved submissions
- `POST /submissions/<id>/archive` sets `archived=1`
- Archived view shows archived submissions with "Unarchive" button
- `POST /submissions/<id>/unarchive` sets `archived=0`
- Student sees their archived submissions (read-only, no archive/unarchive buttons)
- Test: `tests/submissions/test_archive.py` covers archive, unarchive, and filtering

---

## Task 14: File Attachments ✅

Students and teachers can attach screenshot files to submissions and reviews.

**Done when:**

### Schema
- New DB migration `db/migrations/20260506010000_add_attachments.sql` creates `attachments` table:
  ```sql
  CREATE TABLE attachments (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      version_id INTEGER NOT NULL REFERENCES versions(id),
      filename TEXT NOT NULL,
      file_path TEXT NOT NULL,
      created_at TEXT NOT NULL DEFAULT (datetime('now'))
  );
  ```

### Backend
- `features/attachments/attachment.py` — dataclass: `id`, `filename`, `file_path`, `version_id`
- `features/attachments/attachment_repository.py` — CRUD: `create_attachment`, `get_attachments_for_version`, `delete_attachment`
- File upload handling adapted from `features/resources/resource_view.py`:
  - `UPLOAD_FOLDER` = `uploads/` directory at app root
  - `ALLOWED_EXTENSIONS` = `{'png', 'jpg', 'jpeg', 'gif', 'webp'}`
  - Files stored at `uploads/<version_id>/<secure_filename>`
  - `allowed_file()` validates extension
- `POST /submissions/` (create) — accepts `multipart/form-data`, saves uploaded files to new version
- `POST /submissions/<id>/resubmit` — accepts `multipart/form-data`, saves uploaded files to new version
- `POST /review/<id>` — accepts `multipart/form-data`, saves uploaded files to current version
- `GET /attachments/<id>` — serves file via `send_file` (protected, access-checked against submission ownership)
- Existing `submission_view.py` and `review_view.py` updated to handle file uploads in their POST handlers

### Templates
- `templates/submissions/create.html` — add file input (`multiple`, accept images) below test notes
- `templates/submissions/resubmit.html` — add file input (`multiple`, accept images) below test notes
- `templates/review/review.html` — add file input (`multiple`, accept images) in the review form
- `templates/submissions/detail.html` — show "Attachments" card listing filenames for current version; each filename is a link to `/attachments/<id>` (opens in new tab for preview)
- Forms updated to `enctype="multipart/form-data"`

### Tests
- `tests/attachments/test_attachments.py` covers: upload on create, upload on resubmit, upload on review, view attachment (access control), invalid file type rejected

---

## Dependency Order

```
Task 1 (repo cleanup)
  → Task 2 (new deps + base template)
    → Task 3 (auth)
      → Task 4 (dashboard)
      → Task 5 (schema)
        → Task 6 (create submission)
          → Task 7 (list submissions)
          → Task 8 (view submission)
            → Task 9 (review)
            → Task 10 (diff)
            → Task 11 (resubmit)
            → Task 12 (version history)
              → Task 13 (archive)
              → Task 14 (file attachments)
```

Tasks 6-13 all depend on schema (Task 5). Tasks 9-13 can be done in any order after Task 8 is complete. Task 14 depends on Tasks 6, 9, and 11 (create, review, resubmit).
