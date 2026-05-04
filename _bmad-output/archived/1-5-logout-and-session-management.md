# Story 1.5: Logout and Session Management

Status: done

## Story

As a **logged-in user**,
I want **to log out and end my session**,
So that **my account is secure when I'm done**.

## Acceptance Criteria

**Given** I am logged in with a valid JWT
**When** I click the "Logout" button in the navigation
**Then** a POST request is sent to `/logout`
**And** the JWT cookie is cleared (set to empty with immediate expiration)
**And** I am redirected to `/login`
**And** subsequent requests to protected routes return 401 Unauthorized

**Given** my JWT token is 24 hours old
**When** I attempt to access any protected route
**Then** the middleware detects the expired token
**And** I receive a 401 Unauthorized response
**And** I am redirected to `/login`

**Given** I am unauthenticated
**When** I attempt to access any protected route (e.g., `/submissions`)
**Then** I am redirected to `/login`

## Tasks / Subtasks

- [x] Add logout button to navigation (AC: 1)
  - [x] Update templates/layout.html to include logout button when authenticated
  - [x] Button triggers POST to /logout with CSRF token
  - [x] Only show logout button when user is authenticated

- [x] Create logout handler (AC: 1)
  - [x] Create POST /logout handler in handlers/auth.go
  - [x] Clear JWT cookie by setting MaxAge=-1 and empty value
  - [x] Redirect to /login after clearing cookie
  - [x] Require CSRF token validation

- [x] Add logout route to main.go (All AC)
  - [x] Add POST /logout route with CSRF middleware
  - [x] Ensure route is accessible to authenticated users only

- [x] Verify JWT expiration handling (AC: 2)
  - [x] Confirm middleware/auth.go validates exp claim
  - [x] Expired tokens return 401 Unauthorized
  - [x] Test with manually expired token

- [x] Verify unauthenticated redirect (AC: 3)
  - [x] Confirm middleware redirects to /login for missing/invalid JWT
  - [x] Test accessing protected routes without authentication

- [x] Test logout flow (All AC)
  - [x] Test logout clears cookie and redirects to /login
  - [x] Test accessing protected route after logout returns 401
  - [x] Test expired token handling
  - [x] Test unauthenticated access redirects to /login

## Dev Notes

### Critical Architecture Requirements

**CRITICAL DEPENDENCIES:**
- Story 1.3 (JWT Authentication Middleware) MUST be complete - JWT validation and expiration checking
- Story 1.4 (Login Page) MUST be complete - CSRF middleware and login flow
- templates/layout.html MUST exist with navigation structure

**Technology Stack (MUST USE):**
- JWT: golang-jwt/jwt/v5 (already installed in Story 1.3)
- CSRF: Existing middleware from Story 1.4
- Cookie Management: net/http standard library
- Templating: html/template with layout.html base

**Logout Flow (REQUIRED SEQUENCE):**
1. User clicks "Logout" button in navigation
2. Browser sends POST /logout with CSRF token
3. Server validates CSRF token
4. Server clears JWT cookie (MaxAge=-1, empty value)
5. Server redirects to /login
6. User is now unauthenticated

**Cookie Clearing Pattern (MANDATORY):**
```go
// Clear JWT cookie
http.SetCookie(w, &http.Cookie{
    Name:     "auth_token",
    Value:    "",
    Path:     "/",
    MaxAge:   -1,  // Immediate expiration
    HttpOnly: true,
    Secure:   true,
    SameSite: http.SameSiteStrictMode,
})
```

**JWT Expiration Validation:**
The JWT middleware from Story 1.3 already validates the `exp` claim. Expired tokens are rejected with 401 Unauthorized. This story verifies that behavior works correctly.

**Unauthenticated Redirect:**
The auth middleware from Story 1.3 already redirects unauthenticated users to /login. This story verifies that behavior after logout.

### Project Structure Notes

**Files to Modify:**
1. `templates/layout.html` - Add logout button to navigation
2. `handlers/auth.go` - Add HandleLogout function
3. `main.go` - Add POST /logout route

**No New Files Required** - All functionality uses existing infrastructure

**Project Structure After This Story:**
```
powerapps-helper/
├── main.go                 # Add POST /logout route
├── auth/
│   └── jwt.go              # Existing from Story 1.3
├── middleware/
│   ├── logging.go          # Existing from Story 1.1
│   ├── auth.go             # Existing from Story 1.3 (validates expiration)
│   └── csrf.go             # Existing from Story 1.4
├── handlers/
│   └── auth.go             # Add HandleLogout function
├── templates/
│   ├── layout.html         # Add logout button
│   ├── home.html           # Existing from Story 1.4
│   └── login.html          # Existing from Story 1.4
└── static/                 # Existing from Story 1.1
```

**Alignment with Architecture:**
- [Source: architecture.md#Authentication & Security] - JWT expiration validation, secure cookie management
- [Source: architecture.md#API & Communication Patterns] - POST for state-changing operations
- [Source: architecture.md#Frontend Architecture] - Server-rendered navigation with conditional display

### Previous Story Intelligence

**From Story 1.4 (Login Page and Access Code Validation):**
- CSRF middleware validates all POST requests
- templates/layout.html exists with Bootstrap 5 CDN
- handlers/auth.go exists with login handlers
- Cookie attributes: httponly=true, secure=true, SameSite=Strict
- Redirect pattern established: http.Redirect(w, r, "/login", http.StatusSeeOther)

**From Story 1.3 (JWT Authentication Middleware):**
- JWT middleware validates tokens on protected routes
- Expired tokens are rejected (exp claim validation)
- Unauthenticated requests redirect to /login
- auth.SetAuthCookie() function sets JWT cookie with proper attributes
- JWT tokens expire after 24 hours

**From Story 1.1 (Initialize Go Project):**
- Chi router configured and working
- Template rendering helper exists
- zerolog structured logging to stdout

**Key Learnings:**
- Cookie management: Use http.SetCookie with MaxAge=-1 to clear
- CSRF protection: All POST routes require CSRF validation
- Redirect pattern: Use http.StatusSeeOther (303) for POST-redirect-GET
- Template conditionals: Use {{if .User}} to show/hide elements

**Code Patterns Established:**
```go
// Redirect pattern
http.Redirect(w, r, "/login", http.StatusSeeOther)

// Cookie clearing pattern
http.SetCookie(w, &http.Cookie{
    Name:   "cookie_name",
    Value:  "",
    MaxAge: -1,
    // ... other attributes
})

// Template conditional rendering
{{if .User}}
    <button>Logout</button>
{{end}}
```

### Architecture Compliance

**Logout Handler Requirements:**

**POST /logout (handlers/auth.go):**
- Function: `HandleLogout(w http.ResponseWriter, r *http.Request)`
- Clear JWT cookie by setting MaxAge=-1 and empty value
- Maintain same cookie attributes (Path, HttpOnly, Secure, SameSite)
- Redirect to /login with http.StatusSeeOther
- CSRF validation handled by middleware (no manual validation needed)

**Navigation Template Requirements:**

**layout.html Modifications:**
```html
<nav class="navbar navbar-expand-lg navbar-light bg-light">
    <div class="container-fluid">
        <a class="navbar-brand" href="/">PowerApps Helper</a>
        
        {{if .User}}
        <div class="d-flex">
            <span class="navbar-text me-3">
                Logged in as {{.User.Role}}
            </span>
            <form method="POST" action="/logout" class="d-inline">
                <input type="hidden" name="csrf_token" value="{{.CSRFToken}}">
                <button type="submit" class="btn btn-outline-danger btn-sm">Logout</button>
            </form>
        </div>
        {{end}}
    </div>
</nav>

{{template "content" .}}
```

**Template Data Structure:**
```go
type PageData struct {
    User      *User  // nil if not authenticated
    CSRFToken string
    // ... other fields
}

type User struct {
    ID   int
    Role string
}
```

**Middleware Integration:**
The auth middleware from Story 1.3 should already:
- Extract JWT from cookie
- Validate signature and expiration
- Set user context in request
- Redirect to /login if invalid/missing

This story adds:
- Logout handler to clear cookie
- Navigation UI to trigger logout
- Verification that expiration works correctly

### Library & Framework Requirements

**No New Libraries Required** - All functionality uses existing dependencies:
- golang-jwt/jwt/v5 (Story 1.3)
- net/http standard library
- html/template standard library
- Bootstrap 5 CDN (Story 1.4)

**JWT Expiration Validation (Already Implemented):**
```go
// In middleware/auth.go (from Story 1.3)
claims := &Claims{}
token, err := jwt.ParseWithClaims(tokenString, claims, func(token *jwt.Token) (interface{}, error) {
    return jwtSecret, nil
})

// jwt.ParseWithClaims automatically validates exp claim
// If expired, token.Valid will be false
if !token.Valid {
    // Redirect to /login
}
```

**Cookie Management (Standard Library):**
```go
import "net/http"

// Clear cookie
http.SetCookie(w, &http.Cookie{
    Name:     "auth_token",
    Value:    "",
    Path:     "/",
    MaxAge:   -1,
    HttpOnly: true,
    Secure:   true,
    SameSite: http.SameSiteStrictMode,
})
```

### Testing Requirements

**Manual Testing Checklist:**

1. **Logout Flow:**
   - Log in as Student or Cash
   - Verify logout button appears in navigation
   - Click logout button
   - Verify redirect to /login
   - Verify auth_token cookie is cleared (check browser dev tools)
   - Attempt to access /submissions → should redirect to /login

2. **JWT Expiration:**
   - Generate JWT with exp claim set to past time (manual test)
   - Set cookie with expired JWT
   - Attempt to access protected route
   - Verify 401 Unauthorized or redirect to /login
   - Verify error logged with zerolog

3. **Unauthenticated Access:**
   - Clear all cookies
   - Attempt to access /submissions
   - Verify redirect to /login
   - Verify no errors in console

4. **CSRF Protection:**
   - Log in successfully
   - Attempt POST /logout without CSRF token → 403 Forbidden
   - Attempt POST /logout with valid CSRF token → success

5. **Navigation Display:**
   - When not logged in: No logout button visible
   - When logged in as Student: "Logged in as student" + logout button
   - When logged in as Cash: "Logged in as admin" + logout button

6. **Bootstrap Styling:**
   - Verify logout button uses btn-outline-danger btn-sm classes
   - Verify navigation layout is responsive
   - Verify logout form is inline (doesn't break layout)

**Testing Approach:**
- Use browser for manual testing (Chrome/Firefox dev tools)
- Check Application tab for cookie deletion
- Check Network tab for POST /logout request
- Check Console for any JavaScript errors
- Test with both student and admin roles

**Environment Variables Needed:**
- JWT_SECRET (from Story 1.3)
- PORT (from Story 1.1)
- DB_PATH (from Story 1.2)

### Common Pitfalls to Avoid

**❌ DO NOT:**
- Use GET for logout (use POST for security - prevents CSRF via image tags)
- Forget to set MaxAge=-1 when clearing cookie (cookie won't be deleted)
- Change cookie attributes when clearing (must match original attributes)
- Skip CSRF validation on POST /logout (security vulnerability)
- Forget to redirect after logout (user sees blank page)
- Remove JWT validation from middleware (breaks security)
- Show logout button when not authenticated (confusing UX)
- Forget to include CSRF token in logout form

**✅ DO:**
- Use POST method for logout
- Set MaxAge=-1 to immediately expire cookie
- Maintain same cookie attributes (Path, HttpOnly, Secure, SameSite)
- Validate CSRF token on POST /logout
- Redirect to /login after successful logout
- Keep JWT expiration validation in middleware
- Conditionally show logout button only when authenticated
- Include CSRF token in logout form
- Test logout flow with both roles
- Verify cookie is actually cleared in browser dev tools

### Security Considerations

**Logout Security:**
- POST method prevents CSRF via image tags or links
- CSRF token validation prevents forged logout requests
- Cookie clearing ensures session cannot be reused
- Redirect to /login prevents confusion

**JWT Expiration:**
- 24-hour expiration limits exposure window
- Expired tokens are rejected by middleware
- No grace period for expired tokens (strict validation)
- Expiration checked on every protected route

**Cookie Security:**
- httponly prevents XSS attacks
- secure ensures HTTPS-only transmission
- SameSite=Strict prevents CSRF attacks
- MaxAge=-1 ensures immediate deletion

**Session Management:**
- Stateless JWT means no server-side session storage
- Logout only clears client-side cookie
- No server-side session invalidation needed
- Expired tokens are automatically rejected

### Implementation Order

1. **First:** Add HandleLogout function to handlers/auth.go
2. **Second:** Add POST /logout route to main.go with CSRF middleware
3. **Third:** Update templates/layout.html with logout button and user display
4. **Fourth:** Update template data structure to include User and CSRFToken
5. **Fifth:** Test logout flow with both roles
6. **Sixth:** Verify JWT expiration handling
7. **Last:** Verify unauthenticated redirect behavior

### References

**Epic Context:**
- [Source: epics.md#Epic 1: Project Foundation & Authentication] - Story 1.5 completes authentication epic
- [Source: epics.md#Story 1.5] - Complete acceptance criteria and story context

**Architecture Decisions:**
- [Source: architecture.md#Authentication & Security] - JWT expiration validation, secure cookie management
- [Source: architecture.md#API & Communication Patterns] - POST for state-changing operations
- [Source: architecture.md#Frontend Architecture] - Server-rendered navigation with conditional display

**Technology Specifications:**
- golang-jwt/jwt/v5: https://pkg.go.dev/github.com/golang-jwt/jwt/v5
- net/http: https://pkg.go.dev/net/http
- html/template: https://pkg.go.dev/html/template

**Previous Story Context:**
- [Source: 1-3-jwt-authentication-middleware.md] - JWT validation, expiration checking, auth middleware
- [Source: 1-4-login-page-and-access-code-validation.md] - CSRF middleware, cookie management, redirect patterns

## Dev Agent Record

### Agent Model Used

Claude 3.7 Sonnet

### Debug Log References

### Completion Notes List

✅ **Task 1-6: All tasks completed**
- Added navigation bar to layout.html with conditional logout button
- Logout button only displays when User is present in template data
- Button submits POST to /logout with CSRF token
- Created HandleLogout function in handlers/auth.go
- Logout handler clears JWT cookie (MaxAge=-1) and redirects to /login
- Changed route from GET /logout to POST /logout in main.go
- CSRF validation handled by middleware (already applied to all POST routes)
- Updated template data structures to include User field
- Created comprehensive unit tests for logout handler
- Created middleware tests for expired token validation
- JWT expiration validation confirmed in middleware/auth.go (jwt.ParseWithClaims validates exp claim)
- Unauthenticated redirect confirmed in middleware/auth.go

**Implementation Details:**
- auth.ClearAuthCookie() already existed from Story 1.3 with correct attributes
- POST method prevents CSRF via image tags
- CSRF middleware validates all POST requests automatically
- Navigation uses Bootstrap 5 classes for responsive layout
- Template conditionals use {{if .User}} to show/hide logout button

**Code Review Fixes Applied (2026-02-18):**
- Fixed middleware/auth.go to redirect to /login instead of returning 401 (AC compliance)
- Added RequireAuth middleware to POST /logout route (security best practice)
- Changed cookie Secure flag to always true (removed environment check)
- Added placeholder /submissions route to prevent 404 after login
- Removed t.Skip() from expiration test in handlers/auth_test.go
- Created PageData type for template data consistency
- Verified CSRF middleware validates all POST requests including /logout

### File List

- handlers/auth.go (modified - added PageData type, fixed template data consistency)
- handlers/auth_test.go (modified - removed t.Skip from expiration test)
- middleware/auth.go (modified - changed 401 responses to redirects)
- middleware/auth_test.go (created)
- templates/layout.html (modified)
- main.go (modified - added RequireAuth to logout, added /submissions placeholder)
- auth/jwt.go (modified - changed Secure cookie flag to always true)
