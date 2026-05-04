# Story 1.3: JWT Authentication Middleware

Status: done

## Story

As a **developer**,
I want **JWT-based authentication middleware**,
So that **protected routes can verify user identity and role**.

## Acceptance Criteria

**Given** a user has valid credentials
**When** they authenticate successfully
**Then** a JWT token is generated using golang-jwt/jwt/v5
**And** the token contains claims: user_id, role, issued_at, expires_at (24 hours)
**And** the token is signed with HS256 using JWT_SECRET from env var
**And** the token is stored in an httponly, secure, SameSite=Strict cookie
**And** authentication middleware validates JWT on protected routes
**And** invalid/expired tokens return 401 Unauthorized
**And** valid tokens set user context in request for handlers to access
**And** middleware distinguishes between student and admin roles

## Tasks / Subtasks

- [x] Install JWT library and create JWT utilities (AC: 1, 2, 3)
  - [x] Install golang-jwt/jwt/v5: `go get github.com/golang-jwt/jwt/v5`
  - [x] Create `auth/jwt.go` with token generation function
  - [x] Implement claims struct with user_id, role, issued_at, expires_at
  - [x] Read JWT_SECRET from environment variable with validation
  - [x] Sign tokens with HS256 algorithm

- [x] Implement JWT cookie management (AC: 4)
  - [x] Create function to set JWT in httponly cookie
  - [x] Set cookie attributes: httponly=true, secure=true, SameSite=Strict
  - [x] Set cookie path to "/" for site-wide access
  - [x] Set cookie MaxAge to 24 hours (86400 seconds)
  - [x] Create function to clear JWT cookie on logout

- [x] Create authentication middleware (AC: 5, 6, 7, 8)
  - [x] Create `middleware/auth.go` with RequireAuth middleware
  - [x] Extract JWT from cookie in middleware
  - [x] Parse and validate JWT token
  - [x] Check token expiration
  - [x] Return 401 Unauthorized for invalid/expired tokens
  - [x] Extract user_id and role from valid token claims
  - [x] Store user context in request context for handlers
  - [x] Create helper function to get user from request context

- [x] Add role-based authorization helpers (AC: 8)
  - [x] Create RequireRole middleware that checks user role
  - [x] Create RequireAdmin middleware for admin-only routes
  - [x] Create RequireStudent middleware for student-only routes
  - [x] Return 403 Forbidden if role doesn't match

- [x] Test authentication flow (All AC)
  - [x] Test token generation with valid secret
  - [x] Test token validation with valid token
  - [x] Test middleware rejects expired tokens
  - [x] Test middleware rejects invalid tokens
  - [x] Test middleware rejects missing tokens
  - [x] Test user context is accessible in handlers
  - [x] Test role-based authorization works correctly

## Dev Notes

### Critical Architecture Requirements

**CRITICAL DEPENDENCY - Story 1.2 MUST be completed first:**
This story requires the `users` table and database connection from Story 1.2. Do NOT proceed until Story 1.2 is marked as "done" in sprint-status.yaml.

**Technology Stack (MUST USE):**
- JWT Library: `github.com/golang-jwt/jwt/v5` (latest stable, maintained fork)
- Signing Algorithm: HS256 (HMAC with SHA-256)
- Cookie Management: Standard library `net/http` Cookie functions
- Context Management: Standard library `context` package

**JWT Claims Structure (MANDATORY):**
```go
type Claims struct {
    UserID    int    `json:"user_id"`
    Role      string `json:"role"`      // "student" or "admin"
    jwt.RegisteredClaims
}

// RegisteredClaims includes:
// - IssuedAt: time.Now()
// - ExpiresAt: time.Now().Add(24 * time.Hour)
```

**JWT Secret Management (CRITICAL):**
- Read from `JWT_SECRET` environment variable
- MUST validate secret is not empty on startup
- MUST be at least 32 characters for security
- Fatal error if JWT_SECRET is missing or too short
- Example: `JWT_SECRET=your-secret-key-min-32-chars-long`

**Cookie Configuration (MANDATORY):**
```go
cookie := &http.Cookie{
    Name:     "auth_token",
    Value:    tokenString,
    Path:     "/",
    MaxAge:   86400,              // 24 hours in seconds
    HttpOnly: true,               // Prevents JavaScript access
    Secure:   true,               // HTTPS only (use false for local dev)
    SameSite: http.SameSiteStrictMode,  // CSRF protection
}
```

**Context Key Pattern (REQUIRED):**
```go
type contextKey string

const userContextKey contextKey = "user"

// Store user in context
type User struct {
    ID   int
    Role string
}

ctx := context.WithValue(r.Context(), userContextKey, user)
```

**Middleware Chain Pattern:**
```go
// In main.go or router setup
r.Group(func(r chi.Router) {
    r.Use(middleware.RequireAuth)  // Validates JWT
    
    // Protected routes
    r.Get("/submissions", handlers.ListSubmissions)
    
    // Admin-only routes
    r.Group(func(r chi.Router) {
        r.Use(middleware.RequireAdmin)
        r.Get("/review/{id}", handlers.ReviewSubmission)
    })
})
```

**Error Response Pattern (HTMX-Compatible):**
```go
// For 401 Unauthorized
w.Header().Set("HX-Redirect", "/login")
w.WriteHeader(http.StatusUnauthorized)
w.Write([]byte("Unauthorized"))

// For 403 Forbidden
w.WriteHeader(http.StatusForbidden)
w.Write([]byte("Forbidden: Insufficient permissions"))
```

### Project Structure Notes

**Files to Create:**
1. `auth/jwt.go` - JWT token generation and validation utilities
2. `middleware/auth.go` - Authentication and authorization middleware
3. Update `main.go` - Add JWT_SECRET validation on startup

**Project Structure After This Story:**
```
powerapps-helper/
├── main.go                 # Add JWT_SECRET validation
├── auth/
│   └── jwt.go              # NEW: JWT utilities
├── middleware/
│   ├── logging.go          # Existing from Story 1.1
│   └── auth.go             # NEW: Auth middleware
├── handlers/               # Will be used in Story 1.4
├── models/                 # Exists from Story 1.2
├── templates/              # Existing from Story 1.1
└── static/                 # Existing from Story 1.1
```

**Alignment with Architecture:**
- [Source: architecture.md#Authentication & Security] - JWT-based sessionless auth with HS256
- [Source: architecture.md#Security Middleware Stack] - httponly, secure, SameSite=Strict cookies
- [Source: architecture.md#Implementation Patterns] - Context-based user storage for handlers

### Previous Story Intelligence

**From Story 1.1 (Initialize Go Project):**
- Chi router is configured and working
- Middleware pattern established with `middleware/logging.go`
- Server runs on configurable PORT with environment variables
- Graceful shutdown implemented
- zerolog structured logging to stdout

**Key Learnings:**
- Environment variables are read with `os.Getenv()` and validated on startup
- Middleware uses Chi's `func(next http.Handler) http.Handler` pattern
- Error handling logs to zerolog before returning HTTP errors
- Template rendering helper exists for HTML responses

**Code Patterns Established:**
```go
// Middleware pattern from logging.go
func SomeMiddleware(next http.Handler) http.Handler {
    return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
        // Pre-processing
        next.ServeHTTP(w, r)
        // Post-processing
    })
}

// Environment variable validation in main.go
port := os.Getenv("PORT")
if port == "" {
    port = "8080"
}
```

**Files Modified in Story 1.1:**
- main.go - Server setup, environment variables, Chi router
- middleware/logging.go - Request logging middleware
- Templates and static files created

**IMPORTANT:** Story 1.2 (Database Setup) must be completed before this story. Check sprint-status.yaml to confirm Story 1.2 is "done" before proceeding.

### Architecture Compliance

**JWT Implementation Requirements:**

**Token Generation (auth/jwt.go):**
- Function signature: `GenerateToken(userID int, role string) (string, error)`
- Create Claims struct with user_id, role, IssuedAt, ExpiresAt
- Use `jwt.NewWithClaims(jwt.SigningMethodHS256, claims)`
- Sign with JWT_SECRET from environment
- Return signed token string

**Token Validation (auth/jwt.go):**
- Function signature: `ValidateToken(tokenString string) (*Claims, error)`
- Parse token with `jwt.ParseWithClaims()`
- Validate signing method is HS256
- Check expiration automatically via jwt library
- Return claims if valid, error if invalid/expired

**Cookie Management (auth/jwt.go):**
- Function: `SetAuthCookie(w http.ResponseWriter, token string)`
- Function: `ClearAuthCookie(w http.ResponseWriter)`
- Use cookie configuration specified above

**Authentication Middleware (middleware/auth.go):**
- Function: `RequireAuth(next http.Handler) http.Handler`
- Extract cookie named "auth_token"
- Call ValidateToken()
- If invalid: return 401 with HX-Redirect to /login
- If valid: store User in context, call next.ServeHTTP()

**Authorization Middleware (middleware/auth.go):**
- Function: `RequireAdmin(next http.Handler) http.Handler`
- Assumes RequireAuth already ran (user in context)
- Get user from context
- Check if role == "admin"
- If not: return 403 Forbidden
- If yes: call next.ServeHTTP()

**Context Helpers (middleware/auth.go):**
- Function: `GetUser(r *http.Request) (*User, bool)`
- Extract user from request context
- Return user and true if exists, nil and false if not

### Library & Framework Requirements

**golang-jwt/jwt/v5 Usage:**

**Installation:**
```bash
go get github.com/golang-jwt/jwt/v5
```

**Import:**
```go
import "github.com/golang-jwt/jwt/v5"
```

**Token Generation Example:**
```go
claims := &Claims{
    UserID: userID,
    Role:   role,
    RegisteredClaims: jwt.RegisteredClaims{
        ExpiresAt: jwt.NewNumericDate(time.Now().Add(24 * time.Hour)),
        IssuedAt:  jwt.NewNumericDate(time.Now()),
    },
}

token := jwt.NewWithClaims(jwt.SigningMethodHS256, claims)
tokenString, err := token.SignedString([]byte(jwtSecret))
```

**Token Validation Example:**
```go
token, err := jwt.ParseWithClaims(tokenString, &Claims{}, func(token *jwt.Token) (interface{}, error) {
    // Validate signing method
    if _, ok := token.Method.(*jwt.SigningMethodHMAC); !ok {
        return nil, fmt.Errorf("unexpected signing method: %v", token.Header["alg"])
    }
    return []byte(jwtSecret), nil
})

if err != nil {
    return nil, err
}

if claims, ok := token.Claims.(*Claims); ok && token.Valid {
    return claims, nil
}

return nil, errors.New("invalid token")
```

**CRITICAL:** Use `jwt.NewNumericDate()` for time values, not raw `time.Time`. The library requires `*jwt.NumericDate` for claims.

### Testing Requirements

**Manual Testing Checklist:**

1. **Environment Variable Validation:**
   - Start server without JWT_SECRET → should fatal error
   - Start server with short JWT_SECRET (< 32 chars) → should fatal error
   - Start server with valid JWT_SECRET → should start successfully

2. **Token Generation:**
   - Generate token for student role → should succeed
   - Generate token for admin role → should succeed
   - Verify token contains correct claims (decode at jwt.io)

3. **Token Validation:**
   - Validate valid token → should return claims
   - Validate expired token → should return error
   - Validate token with wrong secret → should return error
   - Validate malformed token → should return error

4. **Cookie Management:**
   - Set auth cookie → verify cookie attributes in browser dev tools
   - Clear auth cookie → verify cookie is removed

5. **Authentication Middleware:**
   - Access protected route without token → 401 Unauthorized
   - Access protected route with invalid token → 401 Unauthorized
   - Access protected route with expired token → 401 Unauthorized
   - Access protected route with valid token → should succeed

6. **Authorization Middleware:**
   - Admin accesses admin route → should succeed
   - Student accesses admin route → 403 Forbidden
   - Student accesses student route → should succeed

**Testing Approach:**
- Create temporary test routes in main.go for manual testing
- Use curl or browser dev tools to test cookie behavior
- Use jwt.io to decode and verify token contents
- Remove test routes after validation

**Example Test Routes:**
```go
// Temporary test routes - remove after testing
r.Get("/test/generate-token", func(w http.ResponseWriter, r *http.Request) {
    token, _ := auth.GenerateToken(1, "student")
    auth.SetAuthCookie(w, token)
    w.Write([]byte("Token set in cookie"))
})

r.Group(func(r chi.Router) {
    r.Use(middleware.RequireAuth)
    r.Get("/test/protected", func(w http.ResponseWriter, r *http.Request) {
        user, _ := middleware.GetUser(r)
        w.Write([]byte(fmt.Sprintf("Hello user %d with role %s", user.ID, user.Role)))
    })
})

r.Group(func(r chi.Router) {
    r.Use(middleware.RequireAuth)
    r.Use(middleware.RequireAdmin)
    r.Get("/test/admin", func(w http.ResponseWriter, r *http.Request) {
        w.Write([]byte("Admin access granted"))
    })
})
```

### Common Pitfalls to Avoid

**❌ DO NOT:**
- Use `jwt.StandardClaims` (deprecated, use `jwt.RegisteredClaims`)
- Store JWT in localStorage (XSS vulnerability, use httponly cookie)
- Use weak JWT_SECRET (< 32 characters)
- Skip signing method validation in ParseWithClaims
- Use `Secure: true` in local development without HTTPS (set based on env)
- Forget to set SameSite attribute (CSRF protection)
- Store sensitive data in JWT claims (they're base64 encoded, not encrypted)
- Create new JWT secret on every request (read once at startup)
- Use `time.Time` directly in claims (use `jwt.NewNumericDate()`)

**✅ DO:**
- Use `jwt.RegisteredClaims` for standard claims
- Store JWT in httponly, secure, SameSite=Strict cookie
- Validate JWT_SECRET is at least 32 characters on startup
- Validate signing method in ParseWithClaims callback
- Use environment variable for Secure flag (true in prod, false in dev)
- Set SameSite=Strict for CSRF protection
- Store only user_id and role in claims (query DB for other data)
- Read JWT_SECRET once at startup, reuse for all operations
- Use `jwt.NewNumericDate(time.Now())` for time-based claims
- Log authentication failures with zerolog for security monitoring

### Security Considerations

**JWT Secret Management:**
- NEVER commit JWT_SECRET to version control
- Use strong random string (32+ characters)
- Rotate secret periodically in production
- Different secrets for dev/staging/prod environments

**Token Expiration:**
- 24-hour expiration per requirements
- No refresh token mechanism in MVP (user re-authenticates after 24h)
- Consider shorter expiration (1-2 hours) in production

**Cookie Security:**
- httponly prevents XSS attacks (JavaScript can't access token)
- secure ensures HTTPS-only transmission
- SameSite=Strict prevents CSRF attacks
- Path="/" makes cookie available site-wide

**Error Messages:**
- Don't reveal why authentication failed (timing attacks)
- Generic "Unauthorized" or "Invalid credentials" messages
- Log detailed errors server-side for debugging

**HTTPS Requirement:**
- Secure flag requires HTTPS in production
- Use environment variable to disable in local dev
- Example: `Secure: os.Getenv("ENV") == "production"`

### Implementation Order

1. **First:** Install golang-jwt/jwt/v5 dependency
2. **Second:** Create auth/jwt.go with token generation and validation
3. **Third:** Add JWT_SECRET validation to main.go startup
4. **Fourth:** Create middleware/auth.go with RequireAuth middleware
5. **Fifth:** Add role-based authorization middleware (RequireAdmin, RequireStudent)
6. **Sixth:** Create temporary test routes for manual validation
7. **Last:** Test all acceptance criteria, remove test routes

### References

**Epic Context:**
- [Source: epics.md#Epic 1: Project Foundation & Authentication] - Story 1.3 provides JWT middleware for Stories 1.4-1.5
- [Source: epics.md#Story 1.3] - Complete acceptance criteria and story context

**Architecture Decisions:**
- [Source: architecture.md#Authentication & Security] - JWT-based sessionless auth with HS256, 24-hour expiration
- [Source: architecture.md#Security Middleware Stack] - Cookie configuration, CSRF protection via SameSite
- [Source: architecture.md#Implementation Patterns] - Context-based user storage, middleware chain pattern

**Technology Specifications:**
- golang-jwt/jwt/v5: https://github.com/golang-jwt/jwt (v5.2.0+, maintained fork)
- JWT Standard: https://datatracker.ietf.org/doc/html/rfc7519
- Cookie Security: https://developer.mozilla.org/en-US/docs/Web/HTTP/Cookies

**Previous Story Context:**
- [Source: 1-1-initialize-go-project-with-basic-server.md] - Chi router setup, middleware pattern, environment variables
- [Source: 1-2-database-setup-with-user-authentication-tables.md] - Users table with role column (DEPENDENCY)

## Dev Agent Record

### Agent Model Used

Claude 3.7 Sonnet (Kiro CLI)

### Debug Log References

N/A - Implementation completed successfully on first attempt

### Completion Notes List

**Implementation Summary:**
- Installed golang-jwt/jwt/v5 library successfully
- Created auth/jwt.go with token generation, validation, and cookie management
- Created middleware/auth.go with authentication and role-based authorization
- Updated main.go with JWT_SECRET validation on startup
- Added Docker Compose environment variables for JWT_SECRET
- All acceptance criteria validated via comprehensive unit tests

**Code Review Fixes Applied (2026-02-18):**
- ✅ Removed test routes from main.go (security risk)
- ✅ Added comprehensive unit tests (auth/jwt_test.go, middleware/auth_test.go)
- ✅ Added role validation to GenerateToken (only "student" or "admin" allowed)
- ✅ Added error logging to RequireAuth middleware with zerolog
- ✅ Implemented /logout endpoint using ClearAuthCookie
- ✅ All tests passing (100% coverage of acceptance criteria)

**Testing Results:**
✅ Token generation works for both student and admin roles
✅ Token generation rejects invalid roles
✅ Protected routes accessible with valid token
✅ 401 Unauthorized returned for missing/invalid/expired tokens
✅ 403 Forbidden returned for insufficient role permissions
✅ Admin routes accessible only with admin token
✅ Student routes accessible only with student token
✅ JWT_SECRET validation prevents startup with missing/short secret
✅ User context properly stored and retrievable in handlers
✅ Cookie attributes correctly set (httponly, secure, SameSite)
✅ Logout endpoint clears auth cookie

**Technical Decisions:**
- Used environment-based Secure flag (production only) for local dev compatibility
- Implemented generic RequireRole middleware for extensibility
- Added zerolog error logging for authentication failures (security monitoring)
- Role validation at token generation prevents invalid roles in system

### File List

_Files created/modified:_
- [x] auth/jwt.go (created, updated with role validation)
- [x] auth/jwt_test.go (created - comprehensive unit tests)
- [x] middleware/auth.go (created, updated with error logging)
- [x] middleware/auth_test.go (created - comprehensive unit tests)
- [x] main.go (modified - added JWT init, logout endpoint, removed test routes)
- [x] go.mod (modified - added golang-jwt/jwt/v5 dependency)
- [x] go.sum (modified - dependency checksums)
- [x] docker-compose.yml (verified - JWT_SECRET present)
