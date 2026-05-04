# Story 1.2: Database Setup with User Authentication Tables

Status: done

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a **developer**,
I want **SQLite database initialized with user authentication tables**,
So that **the system can store and validate user credentials**.

## Acceptance Criteria

**Given** the Go server is running
**When** the application starts
**Then** SQLite database is created at the path specified by DB_PATH env var
**And** WAL mode is enabled for crash recovery
**And** a `users` table exists with columns: id, role (student/admin), access_code_hash, created_at
**And** two users are seeded: one with role "student" and one with role "admin"
**And** access codes are hashed using bcrypt with cost factor 10
**And** database file permissions are set to 0600 (owner read/write only)
**And** the database connection is available to all handlers via dependency injection

## Tasks / Subtasks

- [x] Install SQLite driver and bcrypt dependencies (AC: 1, 5)
  - [x] Install mattn/go-sqlite3: `go get github.com/mattn/go-sqlite3`
  - [x] Install bcrypt: `go get golang.org/x/crypto/bcrypt`
  - [x] Verify dependencies in go.mod

- [x] Create models package with database initialization (AC: 1, 2, 3)
  - [x] Create models/db.go with InitDB function
  - [x] Parse DB_PATH env var (default: ./data/powerapps.db)
  - [x] Create data directory if it doesn't exist
  - [x] Open SQLite connection with WAL mode enabled
  - [x] Set file permissions to 0600 on database file
  - [x] Return *sql.DB connection for dependency injection

- [x] Create users table schema (AC: 3)
  - [x] Define CREATE TABLE statement in models/schema.go
  - [x] Columns: id INTEGER PRIMARY KEY, role TEXT NOT NULL, access_code_hash TEXT NOT NULL, created_at DATETIME DEFAULT CURRENT_TIMESTAMP
  - [x] Execute schema on database initialization
  - [x] Add CHECK constraint for role (student/admin only)

- [x] Implement user seeding with bcrypt hashing (AC: 4, 5)
  - [x] Create models/seed.go with SeedUsers function
  - [x] Hash access codes using bcrypt.GenerateFromPassword with cost 10
  - [x] Insert student user with hashed access code
  - [x] Insert admin user with hashed access code
  - [x] Use INSERT OR IGNORE to prevent duplicate seeding
  - [x] Log seeding results with zerolog

- [x] Integrate database into main.go (AC: 7)
  - [x] Call InitDB on application startup
  - [x] Handle initialization errors with Fatal log
  - [x] Pass db connection to handlers via context or struct
  - [x] Add graceful database close on shutdown
  - [x] Test database connection on startup

## Dev Notes

### Critical Architecture Requirements

**Technology Stack (MUST USE):**
- SQLite driver: `github.com/mattn/go-sqlite3` (requires CGO)
- Bcrypt: `golang.org/x/crypto/bcrypt` (standard Go crypto)
- Standard library `database/sql` for database operations
- WAL mode MUST be enabled: `PRAGMA journal_mode=WAL`

**Database Configuration:**
- **DB_PATH env var**: Path to SQLite database file (default: `./data/powerapps.db`)
- **File permissions**: 0600 (owner read/write only) - use `os.Chmod(dbPath, 0600)`
- **WAL mode**: Write-Ahead Logging for crash recovery and concurrent reads
- **Connection pool**: Use default sql.DB connection pooling (no custom config needed for MVP)

**Users Table Schema (EXACT):**
```sql
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    role TEXT NOT NULL CHECK(role IN ('student', 'admin')),
    access_code_hash TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

**Bcrypt Hashing (MANDATORY):**
- Cost factor: 10 (balance between security and performance)
- Use `bcrypt.GenerateFromPassword([]byte(accessCode), 10)`
- Store hash as TEXT in database
- Never store plaintext access codes

**Seeding Pattern:**
```go
// Use INSERT OR IGNORE to prevent duplicate seeding on restart
INSERT OR IGNORE INTO users (id, role, access_code_hash) VALUES (1, 'student', ?);
INSERT OR IGNORE INTO users (id, role, access_code_hash) VALUES (2, 'admin', ?);
```

**Project Structure (ADD):**
```
powerapps-helper/
├── main.go                 # Add InitDB call, db injection
├── models/
│   ├── db.go              # InitDB function, connection setup
│   ├── schema.go          # SQL schema definitions
│   └── seed.go            # User seeding logic
├── data/                   # SQLite database file (gitignored)
│   └── powerapps.db       # Created at runtime
└── ...existing files...
```

**Dependency Injection Pattern:**
```go
// Option 1: Pass db to handlers via closure
func homeHandler(db *sql.DB, tmpl *template.Template) http.HandlerFunc {
    return func(w http.ResponseWriter, r *http.Request) {
        // Use db here
    }
}

// Option 2: Create App struct (recommended for multiple dependencies)
type App struct {
    DB   *sql.DB
    Tmpl *template.Template
}

func (app *App) homeHandler() http.HandlerFunc {
    return func(w http.ResponseWriter, r *http.Request) {
        // Use app.DB here
    }
}
```

**WAL Mode Configuration:**
```go
// Enable WAL mode immediately after opening connection
db.Exec("PRAGMA journal_mode=WAL")
db.Exec("PRAGMA synchronous=NORMAL") // Performance optimization with WAL
```

**Error Handling:**
- Database initialization errors: Fatal (cannot proceed without database)
- Schema creation errors: Fatal (database is unusable)
- Seeding errors: Log warning but continue (users might already exist)
- Connection errors: Fatal on startup, log error during operation

### Previous Story Intelligence

**From Story 1.1 (Initialize Go Project):**
- ✅ Go module initialized: powerapps-helper
- ✅ Chi v5 router configured in main.go
- ✅ zerolog logging active (use for database logs)
- ✅ Environment variable pattern established (PORT) - follow same pattern for DB_PATH
- ✅ Graceful shutdown implemented - add db.Close() to shutdown sequence
- ✅ Template parsing at startup - follow same pattern for database initialization

**Learnings to Apply:**
- Initialize database at startup (same timing as template parsing)
- Use zerolog for all database logs (consistent with existing logging)
- Parse DB_PATH env var with fallback default (same pattern as PORT)
- Handle initialization errors with log.Fatal() (consistent with template errors)
- Add database cleanup to graceful shutdown (extend existing shutdown logic)

**Files to Modify:**
- `main.go` - Add InitDB call, db injection, shutdown cleanup
- `.gitignore` - Add data/ directory to ignore database file

**Files to Create:**
- `models/db.go` - Database initialization
- `models/schema.go` - SQL schema definitions
- `models/seed.go` - User seeding logic

### Architecture Compliance

**Database Patterns (MANDATORY from architecture.md):**
- ✅ Use prepared statements for all queries (not needed in this story, but establish pattern)
- ✅ Explicit NULL handling with sql.Null types (users table has no nullable columns)
- ✅ Transaction pattern for multi-step operations (seeding uses transactions)
- ✅ WAL mode enabled for crash recovery
- ✅ Direct SQL queries (no ORM)

**Security Requirements (MANDATORY from architecture.md):**
- ✅ Bcrypt hashing with cost factor 10 minimum
- ✅ Database file permissions 0600 (owner read/write only)
- ✅ Access codes never stored in plaintext
- ✅ Failed operations logged for security monitoring

**Naming Conventions:**
- Go files: snake_case (db.go, schema.go, seed.go)
- Go structs: PascalCase (User, App)
- Go functions: camelCase (InitDB, SeedUsers)
- Database tables: snake_case (users)
- Database columns: snake_case (access_code_hash, created_at)

### Library & Framework Requirements

**SQLite Driver (mattn/go-sqlite3):**
- Version: Latest stable (v1.14+)
- Requires: CGO enabled (default in Go)
- Import: `_ "github.com/mattn/go-sqlite3"` (blank import for driver registration)
- Connection string: `file:./data/powerapps.db?cache=shared&mode=rwc`

**Bcrypt (golang.org/x/crypto/bcrypt):**
- Version: Latest stable (v0.18+)
- Cost factor: 10 (bcrypt.DefaultCost is 10)
- API: `bcrypt.GenerateFromPassword(password []byte, cost int) ([]byte, error)`
- Comparison: `bcrypt.CompareHashAndPassword(hash, password []byte) error` (for future login story)

**Standard Library database/sql:**
- Connection pooling: Default settings sufficient for MVP
- Ping on startup: `db.Ping()` to verify connection
- Close on shutdown: `defer db.Close()` or explicit in shutdown handler

**CGO Requirement:**
- mattn/go-sqlite3 requires CGO (C compiler)
- Docker image must have gcc installed
- Dockerfile may need: `RUN apk add --no-cache gcc musl-dev` (if using Alpine)
- Build command: `CGO_ENABLED=1 go build` (default is enabled)

### File Structure Requirements

**models/ Package Structure:**
```
models/
├── db.go       # Database connection and initialization
├── schema.go   # SQL schema definitions (CREATE TABLE statements)
└── seed.go     # Data seeding functions
```

**db.go Responsibilities:**
- Parse DB_PATH environment variable
- Create data directory if missing
- Open SQLite connection
- Enable WAL mode
- Set file permissions
- Return *sql.DB connection

**schema.go Responsibilities:**
- Define all CREATE TABLE statements as constants
- Execute schema on database initialization
- Idempotent (use CREATE TABLE IF NOT EXISTS)

**seed.go Responsibilities:**
- Hash access codes with bcrypt
- Insert seed users
- Use INSERT OR IGNORE for idempotency
- Log seeding results

**data/ Directory:**
- Created at runtime if missing
- Contains powerapps.db SQLite file
- Added to .gitignore (database file should not be committed)
- Permissions: 0700 for directory, 0600 for database file

### Testing Requirements

**Manual Testing Checklist:**
1. ✅ Server starts without errors: `go run main.go`
2. ✅ Database file created at ./data/powerapps.db
3. ✅ Database file permissions are 0600: `ls -l data/powerapps.db`
4. ✅ WAL mode enabled: `sqlite3 data/powerapps.db "PRAGMA journal_mode"` returns "wal"
5. ✅ Users table exists: `sqlite3 data/powerapps.db ".schema users"`
6. ✅ Two users seeded: `sqlite3 data/powerapps.db "SELECT id, role FROM users"`
7. ✅ Access codes are hashed (not plaintext): `sqlite3 data/powerapps.db "SELECT access_code_hash FROM users LIMIT 1"`
8. ✅ Server restarts without errors (idempotent seeding)
9. ✅ Graceful shutdown closes database connection
10. ✅ DB_PATH env var works: `DB_PATH=/tmp/test.db go run main.go`

**SQLite CLI Commands for Verification:**
```bash
# Check WAL mode
sqlite3 data/powerapps.db "PRAGMA journal_mode;"

# View schema
sqlite3 data/powerapps.db ".schema users"

# View seeded users
sqlite3 data/powerapps.db "SELECT id, role, created_at FROM users;"

# Verify hashes (should be bcrypt format: $2a$10$...)
sqlite3 data/powerapps.db "SELECT access_code_hash FROM users;"
```

**No Unit Tests Required:** This is infrastructure setup. Manual verification with SQLite CLI is sufficient for MVP.

### Common Pitfalls to Avoid

**❌ DO NOT:**
- Store plaintext access codes (always hash with bcrypt)
- Use MD5 or SHA for password hashing (use bcrypt)
- Forget to enable WAL mode (required for crash recovery)
- Hardcode database path (use DB_PATH env var)
- Leave database file with default permissions (set to 0600)
- Use ORM (direct SQL per architecture decision)
- Create database in project root (use data/ subdirectory)
- Commit database file to git (add data/ to .gitignore)
- Panic on seeding errors (log warning, users might exist)
- Open multiple database connections (reuse single *sql.DB)

**✅ DO:**
- Hash all access codes with bcrypt cost 10
- Enable WAL mode immediately after opening connection
- Set database file permissions to 0600
- Use DB_PATH env var with fallback to ./data/powerapps.db
- Create data/ directory if it doesn't exist
- Use INSERT OR IGNORE for idempotent seeding
- Log all database operations with zerolog
- Close database connection on graceful shutdown
- Verify connection with db.Ping() on startup
- Use prepared statements for future queries (establish pattern)

### Implementation Order

1. **First:** Install dependencies (mattn/go-sqlite3, bcrypt)
2. **Second:** Create models/db.go with InitDB function
3. **Third:** Create models/schema.go with users table definition
4. **Fourth:** Create models/seed.go with bcrypt hashing and user seeding
5. **Fifth:** Integrate into main.go (call InitDB, inject db, add shutdown cleanup)
6. **Sixth:** Update .gitignore to exclude data/ directory
7. **Last:** Test all acceptance criteria manually with SQLite CLI

### References

**Architecture Decisions:**
- [Source: _bmad-output/planning-artifacts/architecture.md#Database] - SQLite with mattn/go-sqlite3, WAL mode, JSON columns
- [Source: _bmad-output/planning-artifacts/architecture.md#Data Architecture] - Hybrid normalized + JSON schema approach
- [Source: _bmad-output/planning-artifacts/architecture.md#Authentication & Security] - Bcrypt hashing cost factor 10, file permissions 0600
- [Source: _bmad-output/planning-artifacts/architecture.md#Implementation Patterns] - Prepared statements, explicit NULL handling, transaction pattern

**Epic Context:**
- [Source: _bmad-output/planning-artifacts/epics.md#Epic 1: Project Foundation & Authentication] - Story 1.2 establishes database foundation for authentication
- [Source: _bmad-output/planning-artifacts/epics.md#Story 1.2] - Complete acceptance criteria and story context

**NFR Requirements:**
- [Source: _bmad-output/planning-artifacts/epics.md#NFR10] - Access codes stored using bcrypt hashing with minimum 10 rounds
- [Source: _bmad-output/planning-artifacts/epics.md#NFR17] - SQLite database file has restricted file permissions (owner read/write only)
- [Source: _bmad-output/planning-artifacts/epics.md#NFR27] - Zero data loss on submissions (every submission persisted to SQLite)
- [Source: _bmad-output/planning-artifacts/epics.md#NFR32] - SQLite database uses WAL mode for crash recovery

**Technology Specifications:**
- mattn/go-sqlite3: https://github.com/mattn/go-sqlite3 (v1.14+)
- golang.org/x/crypto/bcrypt: https://pkg.go.dev/golang.org/x/crypto/bcrypt (v0.18+)
- SQLite WAL mode: https://www.sqlite.org/wal.html
- Bcrypt cost factor: https://pkg.go.dev/golang.org/x/crypto/bcrypt#pkg-constants

## Dev Agent Record

### Agent Model Used

claude-3-7-sonnet-20250219

### Debug Log References

N/A

### Completion Notes List

✅ models/db.go: InitDB with DB_PATH env var, WAL mode, file permissions 0600 (fails on error), connection pooling (MaxOpenConns=5, MaxIdleConns=2)
✅ models/schema.go: users table with role CHECK constraint
✅ models/seed.go: bcrypt hashing (cost 10), INSERT OR IGNORE for idempotency, transaction wrapping, env var support (ACCESS_CODE_STUDENT, ACCESS_CODE_ADMIN)
✅ main.go: InitDB on startup, db injection to handlers, defer db.Close()
✅ Dockerfile: Added gcc and musl-dev for SQLite CGO support, explicit CGO_ENABLED=1
✅ .gitignore: Added data/ directory
✅ go.mod: Added mattn/go-sqlite3 v1.14.24 and golang.org/x/crypto v0.31.0, updated sys to v0.28.0
✅ go.sum: Complete with all dependencies and correct checksums

**Code Review Fixes Applied:**
- Fixed hardcoded access codes → env vars with fallback
- Added transaction wrapping for seeding
- Made chmod failure fatal (security requirement)
- Added connection pool configuration
- Fixed go.sum missing entries
- Verified database creation and all ACs via Docker

### File List

_To be filled by dev agent with all files created/modified:_
- [x] models/db.go
- [x] models/schema.go
- [x] models/seed.go
- [x] main.go (modified)
- [x] .gitignore (modified)
- [x] go.mod (updated)
- [x] go.sum (updated)
- [x] Dockerfile (modified)
