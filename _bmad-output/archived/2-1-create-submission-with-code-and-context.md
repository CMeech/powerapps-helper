# Story 2.1: Create Submission with Code and Context

Status: review

## Story

As a **Student**,
I want **to submit PowerApps code with description and test notes**,
So that **Cash can review my code with full context**.

## Acceptance Criteria

**Given** I am logged in as Student
**When** I navigate to `/submissions/new`
**Then** I see a submission form with fields: Title, Code (textarea), Description (what it does), Test Notes (how I tested it)
**And** the form uses Bootstrap 5 styling
**And** CSRF token is included in the form

**Given** I fill out all required fields
**When** I submit the form
**Then** a `submissions` table is created if it doesn't exist with columns: id, user_id, title, status, created_at, updated_at, archived
**And** a `versions` table is created with columns: id, submission_id, version_num, code, description, test_notes, created_at
**And** a new submission record is created with status "submitted" and archived false
**And** a new version record is created with version_num 1
**And** I see a success message "Submission received"
**And** I am redirected to `/submissions`
**And** the new submission appears in my list

**Given** I submit the form with missing required fields
**When** I click submit
**Then** I see inline validation errors for each missing field
**And** no database records are created

## Tasks / Subtasks

- [x] Task 1: Create submissions and versions database tables (AC: 2)
  - [x] Add `submissions` table schema to `models/schema.go`
  - [x] Add `versions` table schema to `models/schema.go`
  - [x] Update `CreateSchema()` to execute both new table DDL statements

- [x] Task 2: Create submission and version models (AC: 2)
  - [x] Create `models/submission.go` with `Submission` struct and `CreateSubmission()` function
  - [x] Create `models/version.go` with `Version` struct and `CreateVersion()` function
  - [x] Use transaction pattern for creating submission + version atomically

- [x] Task 3: Create submission form page (AC: 1)
  - [x] Create `templates/submission_new.html` with Title, Code, Description, Test Notes fields
  - [x] Bootstrap 5 styling, CSRF token, form validation
  - [x] Add GET `/submissions/new` handler in `handlers/submission.go`

- [x] Task 4: Create submission POST handler (AC: 2, 3)
  - [x] Add POST `/submissions` handler in `handlers/submission.go`
  - [x] Validate required fields, return inline errors if missing
  - [x] Create submission + version v1 in transaction
  - [x] Redirect to `/submissions` with success flash

- [x] Task 5: Update submissions list page (AC: 2)
  - [x] Replace placeholder `/submissions` handler with real implementation
  - [x] Create `templates/submissions.html` listing submissions with title, status badge, date, version count
  - [x] Student sees own submissions only; Cash sees all
  - [x] Add "New Submission" button

- [x] Task 6: Register routes in main.go (All AC)
  - [x] Add GET `/submissions/new` (student only)
  - [x] Add POST `/submissions` (student only)
  - [x] Update GET `/submissions` to use new handler

## Dev Notes

### Critical Architecture Requirements

**CRITICAL DEPENDENCIES:**
- Epic 1 complete — auth, JWT, CSRF, layout template, database all working
- `models/schema.go` CreateSchema() runs on startup — new tables auto-created
- `handlers/auth.go` PageData struct exists for template rendering
- `middleware/auth.go` RequireAuth, RequireStudent, GetUser all available
- `middleware/csrf.go` CSRFProtection middleware + GetCSRFToken() available

**Technology Stack (MUST USE):**
- SQLite with `mattn/go-sqlite3` (already in go.mod)
- Go `html/template` with `templates/layout.html` base
- Bootstrap 5 via CDN (already in layout.html)
- Chi v5 router (already configured in main.go)
- zerolog for structured logging
- Docker compose for local dev (`docker-compose up`)

**CRITICAL: LOCAL DEV USES DOCKER — Go is NOT installed on the host machine.**

### Database Schema

```sql
CREATE TABLE IF NOT EXISTS submissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'submitted' CHECK(status IN ('submitted', 'under_review', 'needs_revision', 'approved')),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    archived INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS versions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    submission_id INTEGER NOT NULL,
    version_num INTEGER NOT NULL,
    code TEXT NOT NULL,
    description TEXT NOT NULL,
    test_notes TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (submission_id) REFERENCES submissions(id)
);

CREATE INDEX IF NOT EXISTS idx_submissions_user_id ON submissions(user_id);
CREATE INDEX IF NOT EXISTS idx_versions_submission_id ON versions(submission_id);
```

### Transaction Pattern (MANDATORY)

Creating a submission and its first version MUST be atomic:

```go
tx, err := db.Begin()
if err != nil { return err }
defer tx.Rollback()

result, err := tx.Exec(`INSERT INTO submissions ...`)
// get submissionID
_, err = tx.Exec(`INSERT INTO versions ...`, submissionID, 1, code, desc, notes)

return tx.Commit()
```

### Existing Code Patterns to Follow

**Handler pattern** (from `handlers/auth.go`):
- Handlers return `http.HandlerFunc` closures that capture `*sql.DB`
- Use `middleware.GetUser(r)` to get authenticated user
- Use `middleware.GetCSRFToken(r)` for CSRF tokens
- Parse templates inline: `template.ParseFiles("templates/layout.html", "templates/xxx.html")`
- Use `PageData` struct (already defined in `handlers/auth.go`) — extend it or create `SubmissionPageData`

**Route registration** (from `main.go`):
```go
r.With(middleware.RequireAuth).Get("/submissions", ...)
r.With(middleware.RequireAuth, middleware.RequireStudent).Get("/submissions/new", ...)
r.With(middleware.RequireAuth, middleware.RequireStudent).Post("/submissions", ...)
```

**Redirect pattern**: `http.Redirect(w, r, "/submissions", http.StatusSeeOther)`

**Error logging**: `log.Error().Err(err).Str("user_id", ...).Msg("...")`

### Project Structure Notes

**Files to Create:**
- `handlers/submission.go` — HandleNewSubmissionPage, HandleCreateSubmission, HandleListSubmissions
- `models/submission.go` — Submission struct, CreateSubmission, ListByUser, ListAll
- `models/version.go` — Version struct, CreateVersion
- `templates/submissions.html` — submission list page
- `templates/submission_new.html` — submission form page

**Files to Modify:**
- `models/schema.go` — add submissions + versions table DDL
- `main.go` — add new routes, remove placeholder submissionsHandler

**Alignment with Architecture:**
- [Source: architecture.md#Project Structure & Boundaries] — handlers/submission.go handles all submission routes
- [Source: architecture.md#Naming Patterns] — snake_case DB columns, PascalCase Go structs, kebab-case routes
- [Source: architecture.md#Process Patterns] — prepared statements mandatory, transaction pattern for multi-step ops

**No conflicts detected** — new files follow established flat package structure.

### Status Badge Colors (from UX spec)

- `submitted` → blue (`bg-primary`)
- `under_review` → yellow (`bg-warning text-dark`)
- `needs_revision` → orange (`bg-warning`)
- `approved` → green (`bg-success`)

### Common Pitfalls to Avoid

- ❌ DO NOT use JSON API responses — return HTML pages
- ❌ DO NOT skip CSRF token in forms
- ❌ DO NOT allow Student to see other users' submissions (check `user_id` in queries)
- ❌ DO NOT use string concatenation for SQL — prepared statements only
- ❌ DO NOT forget `defer tx.Rollback()` in transaction pattern
- ❌ DO NOT run `go run` or `go build` directly — use `docker-compose up`
- ✅ DO use `sql.NullString` for nullable columns if needed
- ✅ DO validate all required fields server-side before DB insert
- ✅ DO use RFC3339 timestamps consistently

### Previous Story Intelligence

**From Story 1.5 (Logout and Session Management) — last completed story:**
- `PageData` struct in `handlers/auth.go` has: Title, CSRFToken, Error, User
- Template rendering: `tmpl.ExecuteTemplate(w, "layout.html", data)`
- Templates parsed per-request: `template.ParseFiles("templates/layout.html", "templates/xxx.html")`
- Redirect after POST: `http.StatusSeeOther` (303)
- CSRF token included via hidden form field `<input type="hidden" name="csrf_token" value="{{.CSRFToken}}">`
- Navigation bar with logout button conditionally rendered via `{{if .User}}`

**From Story 1.2 (Database Setup):**
- `models.InitDB()` returns `*sql.DB`, calls `CreateSchema()` on startup
- WAL mode enabled, file permissions 0600
- Transaction pattern: `db.Begin()` → operations → `tx.Commit()` with `defer tx.Rollback()`

**Key: No git history exists yet — all Epic 1 code was implemented but not committed.**

### Library & Framework Requirements

**No new dependencies required.** All functionality uses existing packages:
- `database/sql` — transactions, prepared statements
- `html/template` — server-side rendering
- `net/http` — handlers, redirects
- `github.com/go-chi/chi/v5` — routing
- `github.com/rs/zerolog` — logging
- Bootstrap 5 CDN — already in layout.html

### Testing Requirements

**Manual Testing Checklist:**

1. **Form Display:** Navigate to `/submissions/new` as Student → form renders with 4 fields + CSRF
2. **Successful Submit:** Fill all fields, submit → "Submission received", redirect to `/submissions`, submission in list
3. **Validation:** Submit with empty fields → inline errors, no DB records created
4. **Role Access:** Student can create submissions; Cash cannot access `/submissions/new`
5. **List View (Student):** Only sees own submissions with status badges
6. **List View (Cash):** Sees all submissions from all users
7. **Empty State:** New user with no submissions sees "No submissions yet" message
8. **Database:** Verify submissions and versions tables created, records inserted correctly

### References

- [Source: epics.md#Epic 2: Code Submission Workflow] — Story 2.1 acceptance criteria
- [Source: architecture.md#Data Architecture] — Hybrid normalized + JSON schema, transaction patterns
- [Source: architecture.md#Implementation Patterns] — Naming conventions, handler patterns, prepared statements
- [Source: architecture.md#Project Structure & Boundaries] — File responsibilities, handlers/submission.go scope
- [Source: architecture.md#CRITICAL: LOCAL DEVELOPMENT REQUIREMENT] — Docker mandatory for dev
- [Source: ux-design-specification.md#Design System Foundation] — Bootstrap 5, form patterns
- [Source: ux-design-specification.md#Student Submission Flow] — 4-field form, inline validation, success redirect
- [Source: prd.md#Code Submission Management] — FR6, FR7, FR8, FR9, FR10

## Dev Agent Record

### Agent Model Used
Kiro CLI - Claude

### Debug Log References
- Pre-existing test failures in `middleware/auth_test.go`: 2 tests expect 401 but middleware returns 303 redirect. Not introduced by this story.
- Pre-existing unused imports in `handlers/auth_test.go` fixed (net/url, strings).

### Completion Notes List
- Task 1: Added submissions + versions table DDL with status CHECK constraint and indexes to `models/schema.go`. Refactored CreateSchema to iterate over DDL slice.
- Task 2: Created `models/submission.go` (Submission struct, CreateSubmission, ListSubmissionsByUser, ListAllSubmissions) and `models/version.go` (Version struct, CreateVersion, CountVersionsBySubmission). Transaction pattern used for atomic create.
- Task 3: Created `templates/submission_new.html` with Bootstrap 5 form, CSRF token, inline validation errors. Created `HandleNewSubmissionPage` in `handlers/submission.go`.
- Task 4: Created `HandleCreateSubmission` with server-side validation for all 4 required fields, transaction-based insert of submission + version v1, redirect with flash message.
- Task 5: Created `templates/submissions.html` with status badges, version count, "New Submission" button (student only), empty state. Created `HandleListSubmissions` — student sees own, admin sees all.
- Task 6: Updated `main.go` — removed placeholder `submissionsHandler`, removed unused `template` and `database/sql` imports, registered 3 new routes with proper middleware (RequireAuth, RequireStudent).
- Added `middleware.SetUserContext()` helper for test context injection.

### File List
- models/schema.go (modified — added submissions + versions DDL)
- models/submission.go (new — Submission model)
- models/version.go (new — Version model)
- models/schema_test.go (new — 4 schema tests)
- models/submission_test.go (new — 4 model tests)
- handlers/submission.go (new — 3 handlers)
- handlers/submission_test.go (new — 4 handler tests)
- handlers/auth_test.go (modified — fixed pre-existing unused imports)
- templates/submission_new.html (new — submission form)
- templates/submissions.html (new — submission list)
- main.go (modified — new routes, removed placeholder)
- middleware/auth.go (modified — added SetUserContext helper)

### Change Log
- 2026-03-17: Implemented Story 2.1 — full submission creation workflow with form, validation, transaction-based persistence, and list views with role-based filtering.
