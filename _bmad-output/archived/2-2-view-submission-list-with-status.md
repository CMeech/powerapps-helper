# Story 2.2: View Submission List with Status

Status: ready-for-dev

## Story

As a **Student**,
I want **to view all my submissions with their current status**,
So that **I can track which submissions need attention**.

## Acceptance Criteria

1. **Given** I am logged in as Student **When** I navigate to `/submissions` **Then** I see a list of all my submissions (not archived), each showing: title, status badge, created date, version count. Status badges are color-coded: "Submitted" (blue), "Under Review" (yellow), "Needs Revision" (orange), "Approved" (green). Submissions sorted by most recent first. I see a "New Submission" button at the top. Clicking a submission navigates to `/submissions/{id}`.

2. **Given** I am logged in as Cash (admin) **When** I navigate to `/submissions` **Then** I see all submissions from all users (not archived), each showing the submitter's role (Student).

3. **Given** I have no submissions **When** I view `/submissions` **Then** I see a message "No submissions yet" with a link to create one.

## Tasks / Subtasks

- [ ] Task 1: Add model functions for submission detail retrieval (AC: 1, 2)
  - [ ] 1.1 Add `GetSubmissionByID(db, id)` to `models/submission.go`
  - [ ] 1.2 Add `GetLatestVersion(db, submissionID)` to `models/version.go`
  - [ ] 1.3 Update `ListSubmissionsByUser` and `ListAllSubmissions` to filter `archived = 0`

- [ ] Task 2: Make submission rows clickable with links to detail page (AC: 1, 2)
  - [ ] 2.1 Update `templates/submissions.html` — wrap each submission title in `<a href="/submissions/{{.ID}}">` link
  - [ ] 2.2 Add submitter role column visible to admin users in `templates/submissions.html`

- [ ] Task 3: Create submission detail page and handler (AC: 1, 2, 3)
  - [ ] 3.1 Create `templates/submission_detail.html` showing title, status badge, version number, code (read-only textarea), description, test notes, created date, "Back to List" link
  - [ ] 3.2 Add `HandleViewSubmission(db)` handler in `handlers/submission.go` — student can only view own submissions (403 otherwise), admin can view any, 404 for missing
  - [ ] 3.3 Register `GET /submissions/{id}` route in `main.go` with `RequireAuth` middleware

- [ ] Task 4: Add "No submissions yet" empty state with create link (AC: 3)
  - [ ] 4.1 Update `templates/submissions.html` — add "Create your first submission" link in the empty state message (student only)

## Dev Notes

### Critical Architecture Requirements

**CRITICAL DEPENDENCIES:**
- Story 2.1 complete (review status) — submissions + versions tables exist, `HandleListSubmissions`, `HandleCreateSubmission`, `HandleNewSubmissionPage` all working
- `handlers/submission.go` — `SubmissionPageData`, `SubmissionView`, `statusBadgeMap` already defined
- `models/submission.go` — `Submission` struct, `ListSubmissionsByUser`, `ListAllSubmissions`, `scanSubmissions` exist
- `models/version.go` — `Version` struct, `CreateVersion`, `CountVersionsBySubmission` exist
- `middleware/auth.go` — `RequireAuth`, `RequireStudent`, `GetUser`, `SetUserContext` available
- `middleware/csrf.go` — `CSRFProtection`, `GetCSRFToken` available
- Chi v5 URL params: `chi.URLParam(r, "id")` for `{id}` extraction

**Technology Stack (MUST USE):**
- SQLite with `mattn/go-sqlite3` (already in go.mod)
- Go `html/template` with `templates/layout.html` base
- Bootstrap 5 via CDN (already in layout.html)
- Chi v5 router (already configured in main.go)
- zerolog for structured logging
- Docker compose for local dev (`docker-compose up`)

**CRITICAL: LOCAL DEV USES DOCKER — Go is NOT installed on the host machine.**

### Existing Code Patterns to Follow

**Handler pattern** (from `handlers/submission.go`):
- Handlers return `http.HandlerFunc` closures capturing `*sql.DB`
- Use `middleware.GetUser(r)` to get authenticated user
- Use `middleware.GetCSRFToken(r)` for CSRF tokens
- Parse templates inline: `template.ParseFiles("templates/layout.html", "templates/xxx.html")`
- Use `SubmissionPageData` struct for template data (already has Title, CSRFToken, User, Submissions, Flash, Errors, FormData)

**Route registration** (from `main.go`):
```go
r.With(middleware.RequireAuth).Get("/submissions/{id}", handlers.HandleViewSubmission(db))
```

**Chi URL params:**
```go
import "github.com/go-chi/chi/v5"
idStr := chi.URLParam(r, "id")
id, err := strconv.Atoi(idStr)
```

**Redirect pattern**: `http.Redirect(w, r, "/submissions", http.StatusSeeOther)`

**Error logging**: `log.Error().Err(err).Str("user_id", ...).Msg("...")`

### Database Queries Needed

**GetSubmissionByID:**
```sql
SELECT id, user_id, title, status, created_at, updated_at, archived FROM submissions WHERE id = ?
```

**GetLatestVersion:**
```sql
SELECT id, submission_id, version_num, code, description, test_notes, created_at
FROM versions WHERE submission_id = ? ORDER BY version_num DESC LIMIT 1
```

**Filter archived submissions** — update existing queries:
```sql
-- ListSubmissionsByUser
SELECT ... FROM submissions WHERE user_id = ? AND archived = 0 ORDER BY created_at DESC
-- ListAllSubmissions
SELECT ... FROM submissions WHERE archived = 0 ORDER BY created_at DESC
```

### Template Data for Detail Page

Extend `SubmissionPageData` or create a new struct with fields:
- `Submission` — the submission record
- `Version` — the latest version (code, description, test_notes, version_num)
- `User`, `CSRFToken`, `Title` — standard page data

### Status Badge Colors (from UX spec)

Already defined in `statusBadgeMap`:
- `submitted` → `bg-primary` (blue)
- `under_review` → `bg-warning text-dark` (yellow)
- `needs_revision` → `bg-warning` (orange)
- `approved` → `bg-success` (green)

### Authorization Rules

- **Student**: Can only view own submissions (`submission.UserID == user.ID`), return 403 otherwise
- **Admin (Cash)**: Can view any submission
- **404**: Return 404 for non-existent submission IDs

### Common Pitfalls to Avoid

- ❌ DO NOT use JSON API responses — return HTML pages
- ❌ DO NOT allow Student to see other users' submissions (check `user_id`)
- ❌ DO NOT use string concatenation for SQL — prepared statements only
- ❌ DO NOT run `go run` or `go build` directly — use `docker-compose up`
- ❌ DO NOT forget to import `"strconv"` and `"github.com/go-chi/chi/v5"` in handler
- ❌ DO NOT create a CodeMirror editor yet — use a plain `<pre><code>` or read-only `<textarea>` for code display (CodeMirror is Epic 3)
- ✅ DO filter out archived submissions (`archived = 0`) in list queries
- ✅ DO use `chi.URLParam(r, "id")` for route params
- ✅ DO return 403 for student accessing another user's submission
- ✅ DO return 404 for non-existent submissions

### Previous Story Intelligence

**From Story 2.1 (Create Submission with Code and Context) — last completed story:**
- `SubmissionPageData` struct has: Title, CSRFToken, User, Errors, FormData, Submissions, Flash
- `SubmissionView` struct has: ID, Title, Status, StatusBadge, CreatedAt, VersionCount
- `statusBadgeMap` maps status strings to Bootstrap badge classes
- Templates parsed per-request: `template.ParseFiles("templates/layout.html", "templates/xxx.html")`
- Flash messages passed via query param: `?flash=Submission+received`
- Submissions list currently does NOT filter archived — needs fix
- Submissions list rows are NOT clickable — needs links added
- Pre-existing test failures in `middleware/auth_test.go`: 2 tests expect 401 but middleware returns 303 redirect. Not introduced by this story — do not fix.

### Project Structure Notes

**Files to Create:**
- `templates/submission_detail.html` — submission detail page

**Files to Modify:**
- `models/submission.go` — add `GetSubmissionByID`, update list queries to filter archived
- `models/version.go` — add `GetLatestVersion`
- `handlers/submission.go` — add `HandleViewSubmission`
- `templates/submissions.html` — add clickable links, admin role column, improve empty state
- `main.go` — add `GET /submissions/{id}` route

**Alignment with Architecture:**
- [Source: architecture.md#Project Structure & Boundaries] — handlers/submission.go handles all submission routes
- [Source: architecture.md#Naming Patterns] — snake_case DB, PascalCase Go structs, kebab-case routes
- [Source: architecture.md#Process Patterns] — prepared statements mandatory

### Testing Requirements

**Unit Tests to Write:**
- `models/submission_test.go`: Test `GetSubmissionByID` (found, not found), test list queries filter archived
- `models/version_test.go` (new): Test `GetLatestVersion` (found, not found)
- `handlers/submission_test.go`: Test `HandleViewSubmission` — student views own (200), student views other's (403), admin views any (200), not found (404)

**Test Patterns (from existing tests):**
- Use in-memory SQLite: `sql.Open("sqlite3", ":memory:")`
- Call `models.CreateSchema(db)` in test setup
- Use `middleware.SetUserContext()` to inject user into request context
- Use `httptest.NewRecorder()` and `httptest.NewRequest()` for handler tests

### References

- [Source: epics.md#Story 2.2] — Acceptance criteria
- [Source: architecture.md#Data Architecture] — Prepared statements, query patterns
- [Source: architecture.md#Implementation Patterns] — Handler patterns, naming conventions
- [Source: architecture.md#CRITICAL: LOCAL DEVELOPMENT REQUIREMENT] — Docker mandatory
- [Source: ux-design-specification.md#Design System Foundation] — Bootstrap 5, status badges
- [Source: prd.md#Code Submission Management] — FR9, FR10

## Dev Agent Record

### Agent Model Used

### Debug Log References

### Completion Notes List

### File List
