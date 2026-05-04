---
stepsCompleted: ['step-01-init', 'step-02-discovery', 'step-02b-vision', 'step-02c-executive-summary', 'step-03-success', 'step-04-journeys', 'step-05-domain', 'step-06-innovation', 'step-07-project-type', 'step-08-scoping', 'step-09-functional', 'step-10-nonfunctional', 'step-11-polish']
inputDocuments: ['_bmad-output/brainstorming/brainstorming-session-2026-02-17.md']
workflowType: 'prd'
documentCounts:
  briefCount: 0
  researchCount: 0
  brainstormingCount: 1
  projectDocsCount: 0
classification:
  projectType: 'web_app'
  domain: 'developer_tool'
  complexity: 'low-medium'
  projectContext: 'greenfield'
---

# Product Requirements Document - powerapps-helper

**Author:** Cash
**Date:** 2026-02-17T14:57:23-06:00

## Executive Summary

PowerApps Helper is a web-based code review tool that preserves the clarity and immediacy of in-person code reviews for remote work. Built for async collaboration between a PowerApps developer and their mentor, it eliminates the friction of reviewing code over email, Slack, or shared documents when in-person reviews are no longer feasible.

The tool enables a coworker to submit PowerApps code snippets with context (what it does, how they tested it), receive inline annotations on specific lines, view side-by-side diffs of suggested edits, and track version history across resubmissions. Real-time WebSocket notifications keep the feedback loop tight without requiring synchronous meetings.

Target users: Small teams (2-3 people) conducting regular code reviews where one person mentors another, specifically for PowerApps development but adaptable to other low-code platforms.

### What Makes This Special

This tool digitizes an existing in-person workflow rather than forcing adoption of generic code review platforms. Inline annotations replace pointing at a screen. Diff views show edits like pair programming. Real-time notifications maintain the immediacy of in-person feedback without requiring meetings.

The core insight: remote code review tools fail when they don't replicate the specific workflow teams already use. PowerApps Helper is purpose-built for the mentor-mentee async review pattern, not enterprise-scale PR workflows.

## Project Classification

**Project Type:** Web application (Go backend, CodeMirror editor, SQLite database)  
**Domain:** Developer tools / Internal tooling  
**Complexity:** Low-medium (no regulatory requirements, internal use, standard web security)  
**Project Context:** Greenfield (new product, weekend MVP scope)

## Success Criteria

### User Success

The coworker experiences success when:
- They receive feedback the same day they submit code (no waiting for scheduled meetings)
- Inline annotations are clear enough to understand without requiring clarification calls
- They can fix issues and resubmit without needing an in-person meeting

Success moment: Coworker submits code in the morning, receives annotated feedback by afternoon, fixes issues, and resubmits — all without a single meeting.

### Business Success

Primary metric: **Eliminate 2 in-person code review meetings per week**

Current state: 2 scheduled meetings per week for code reviews
Target state: Zero required meetings for standard code reviews (async-first workflow)

ROI: Cash can work remotely full-time while maintaining effective code review quality. Time saved: ~2-4 hours per week in meeting overhead (prep, meeting time, context switching).

### Technical Success

**Performance:**
- Page loads under 2 seconds
- Editor feels responsive (no typing lag, instant feedback)
- Diff view renders in under 1 second
- Overall experience: not clunky, feels fast

**Deployment:**
- Quick deployment to VPS using scripts
- Single binary with minimal configuration
- Systemd service management (start/stop/restart with one command)
- No manual database migrations required

**Data Integrity:**
- Zero data loss on submissions (every submission is saved)
- Annotations never disappear once created
- Version history is immutable (can always see what was submitted)
- Archive system preserves all historical data

### Measurable Outcomes

**Week 1 (MVP Launch):**
- Tool deployed and accessible
- First successful submission → review → resubmit cycle completed async
- Zero meetings required for that review cycle

**Month 1:**
- 8 meetings eliminated (2 per week × 4 weeks)
- 100% of code reviews handled async through the tool
- Zero data loss incidents

**Month 3:**
- 24 meetings eliminated
- Coworker comfortable with async workflow (no requests for in-person reviews)
- Tool performance remains under 2-second page loads

## Product Scope

### MVP - Minimum Viable Product (Weekend)

**Core Features:**
1. **Access Code Authentication** - Simple login for coworker, separate admin access for Cash
2. **Code Submission Flow** - Submit PowerApps code with comments and test notes
3. **Review Interface** - Inline annotations on specific lines, side-by-side diff view, overall remarks
4. **Real-time Notifications** - WebSocket presence indicator, notifications for new submissions and completed reviews
5. **Version History** - Immutable version tracking, compare any two versions with diff view
6. **Archive System** - Soft delete with archive flag, browse archived submissions

**Technical Stack:**
- Go backend with Chi router
- SQLite with JSON columns
- CodeMirror 6 editor
- gorilla/websocket for real-time features
- Single binary deployment via systemd

**Success Criteria for MVP:**
- Coworker can complete full submission → review → resubmit cycle
- All 6 core features functional
- Deployed to VPS and accessible
- Performance targets met (under 2 seconds)

### Growth Features (Post-MVP / Phase 2)

**Local-First Sync:**
- Draft submissions in browser localStorage
- Sync when online
- Offline review remarks
- Conflict resolution

**Enhanced Teaching Features:**
- Reusable teaching snippets library
- Progress dashboard with stats
- Rubric-based scoring system
- Self-assessment before submission

**Timeline:** Phase 2 features added incrementally after MVP proves the async workflow eliminates meetings.

### Vision (Future)

**Multi-User Expansion:**
- Support for multiple reviewers
- Team-wide code review workflows
- Role-based permissions

**Platform Expansion:**
- Adapt for other low-code platforms beyond PowerApps
- Generic code review mode for any language

**Advanced Analytics:**
- Code quality trends over time
- Common mistake patterns
- Learning velocity metrics

**Timeline:** Vision features considered only after Phase 2 validates broader use cases beyond the initial mentor-mentee workflow.

## User Journeys

### Journey 1: Student (Submitter) - Learning Through Async Feedback

**Opening Scene:**

Student is a younger developer eager to learn PowerApps but lacking experience with code patterns. They've just finished writing a PowerApps formula for a data validation feature. They think it works — it ran without errors in their tests — but they're unsure if it's "right." Is it following best practices? Are there edge cases they missed? Common mistakes they don't even know to look for?

In the past, they'd wait for Cash to be in the office, schedule time to sit together, and get feedback. But Cash is remote now. Student has been waiting two days for a meeting slot, and their momentum is gone. They're stuck, unsure whether to move forward or wait.

**Rising Action:**

Student opens PowerApps Helper and logs in with their access code. They see a clean submission form. They paste their PowerApps code, add a comment explaining what the code does ("validates user input before saving to database"), and notes how they tested it ("tested with valid data, works fine").

They hit submit. Within seconds, they see a notification: "Submission received." They can keep working on other tasks while waiting for Cash's review.

Later that afternoon, a notification pops up: "Review completed by Cash." Student opens the review interface and sees their code with inline annotations on specific lines:

- Line 8: "Missing null check here — what happens if the user leaves this field blank?"
- Line 15: "Good pattern! This is the right way to handle this."
- Line 22: "Common mistake: this will fail if the text contains special characters. Use `Text()` function instead."

Each annotation is clear, specific, and explains *why* something matters. Student immediately understands what needs fixing. No meeting required. No waiting for clarification.

**Climax:**

Student fixes the issues based on Cash's annotations, adds the null check, updates the special character handling, and resubmits. They can see the diff view showing exactly what changed between v1 and v2. 

Within an hour, Cash marks it "Approved" with a final remark: "Much better. You caught the edge cases this time."

**Resolution:**

Student has completed a full learning cycle in one day — submit, receive clear feedback, fix, resubmit, approved — all without a single meeting. They feel confident deploying the code. More importantly, they've learned *why* null checks and special character handling matter, not just that they need to do it.

Over time, Student can browse their version history and see their own improvement. The common mistakes decrease. The "Good pattern!" annotations increase. They're learning faster because the feedback loop is tight and the explanations are clear.

---

### Journey 2: Cash (Reviewer) - Efficient Remote Mentorship

**Opening Scene:**

Cash is working remotely, focused on other projects. They used to do in-person code reviews twice a week with Student — sitting together, pointing at the screen, explaining patterns in real-time. But now they're remote, and scheduling those meetings is a pain. Two hours per week lost to meeting overhead, plus the context switching kills productivity.

Student sends a Slack message: "Hey, can you review my code when you get a chance?" Cash knows this means either scheduling another meeting or trying to review code over Slack, which never works well. Annotations get lost, explanations are unclear, and they end up needing a call anyway.

**Rising Action:**

Cash opens PowerApps Helper and sees a notification: "New submission from Student." They click through and see Student's code with context already provided (what it does, how it was tested). 

Cash reviews the code directly in the browser. They click on line 8 and add an inline annotation: "Missing null check here — what happens if the user leaves this field blank?" They click line 15: "Good pattern! This is the right way to handle this." Line 22: "Common mistake: this will fail if the text contains special characters. Use `Text()` function instead."

They add an overall remark: "Good start. Fix the null check and special character handling, then resubmit." They mark the status as "Needs Revision" and hit save.

**Climax:**

The entire review took 10 minutes. No meeting scheduled. No back-and-forth Slack messages. No context switching. Cash goes back to their other work.

Later, they get a notification: "Student resubmitted v2." Cash opens the diff view, sees exactly what changed, verifies the fixes are correct, and marks it "Approved" with a quick remark: "Much better. You caught the edge cases this time."

Total time: 5 minutes for the second review.

**Resolution:**

Cash has eliminated two meetings this week. Instead of 2-4 hours of meeting overhead (scheduling, prep, context switching), they've spent 30 minutes total on async reviews. Student is learning faster because feedback is same-day instead of waiting for meeting slots.

Cash can work remotely full-time without sacrificing code review quality. The inline annotations are clearer than verbal explanations because Student can reference them while fixing issues. The version history shows Student's improvement over time, which is satisfying to see as a mentor.

The tool has digitized the in-person review workflow. No meetings required.

---

### Journey Requirements Summary

These journeys reveal the following capability requirements:

**Submission & Context Capture:**
- Simple submission form (code + comments + test notes)
- Clear submission confirmation
- Submission list view (active vs archived)

**Review & Annotation:**
- Inline annotations on specific lines
- Annotation types (error, warning, praise)
- Overall remarks field
- Status workflow (submitted → needs revision → approved)
- Side-by-side diff view for edited code

**Real-Time Feedback Loop:**
- WebSocket notifications (new submission, review completed)
- Presence indicator (who's online)
- Same-day feedback capability

**Version History & Learning:**
- Immutable version tracking
- Compare any two versions with diff view
- Track improvement over time
- Archive system for completed reviews

**Authentication & Access:**
- Simple access code for Student
- Separate admin access for Cash
- Session-based auth

**Performance & Deployment:**
- Fast page loads (under 2 seconds)
- Responsive editor (no lag)
- Quick deployment to VPS
- Single binary with systemd management

## Web Application Specific Requirements

### Project-Type Overview

PowerApps Helper is a server-rendered web application using Go + html/template with HTMX for SPA-style interactions. The architecture prioritizes simplicity and performance: server-side rendering for initial page loads, HTMX for dynamic updates without full page reloads, and WebSocket for real-time notifications.

Target deployment: Single binary on VPS with systemd management. Internal tool behind authentication, no public-facing requirements.

### Technical Architecture Considerations

**Architecture Pattern:**
- Server-rendered HTML with Go html/template
- HTMX for SPA-style interactions (partial page updates, dynamic content loading)
- WebSocket (gorilla/websocket) for real-time presence and notifications
- No heavy JavaScript framework required

**Browser Support:**
- Modern evergreen browsers only (Chrome, Firefox, Edge, Safari latest versions)
- No legacy browser support (IE11, older Safari versions)
- Assumes auto-updating browsers in corporate environment

**SEO Requirements:**
- None - internal tool behind authentication
- No search engine indexing needed
- No public-facing pages

**Real-Time Features:**
- WebSocket for presence indicator (who's online)
- WebSocket for notifications (new submission, review completed)
- Graceful degradation: if WebSocket fails, fall back to polling every 10 seconds

**Accessibility:**
- Basic keyboard navigation support (tab order, enter/escape keys)
- No WCAG compliance required (internal tool, known users)
- Focus on usability over formal accessibility standards

### Browser Matrix

| Browser | Minimum Version | Notes |
|---------|----------------|-------|
| Chrome | Latest | Primary development target |
| Firefox | Latest | Full support |
| Edge | Latest (Chromium) | Full support |
| Safari | Latest | Full support |

No support for: IE11, older Safari versions, mobile browsers (desktop-only tool)

### Responsive Design

**Target:** Desktop-only (1280x720 minimum resolution)
- No mobile responsive design required
- No tablet optimization needed
- Optimized for typical developer workstation screens (1920x1080+)

### Performance Targets

**Page Load:**
- Initial page load: < 2 seconds
- HTMX partial updates: < 500ms
- Diff view rendering: < 1 second

**Editor Performance:**
- CodeMirror typing: no perceptible lag (< 16ms per keystroke)
- Syntax highlighting: real-time, no blocking

**WebSocket:**
- Connection established within 1 second of page load
- Notification delivery: < 500ms from server event

### Implementation Considerations

**Static Asset Strategy:**
- Embed static assets in Go binary using `embed` directive
- No CDN required (internal tool)
- CodeMirror 6 bundled and served locally

**Session Management:**
- Cookie-based sessions (httponly, secure flags)
- Session timeout: 24 hours
- No "remember me" functionality needed

**CSRF Protection:**
- CSRF tokens for all state-changing operations
- SameSite cookie attribute for additional protection

**Error Handling:**
- User-friendly error messages in UI
- Detailed error logging to stdout (captured by systemd)
- No error tracking service needed (internal tool, low volume)

**Deployment:**
- Single Go binary with embedded assets
- Systemd service for process management
- Environment variables for configuration (access codes, port)
- SQLite database file in data directory
- No Docker in production (VPS with systemd)

## Project Scoping & Phased Development

### MVP Strategy & Philosophy

**MVP Approach:** Problem-solving MVP focused on eliminating 2 in-person code review meetings per week. The weekend timeline enforces lean thinking and prevents scope creep. Success is measured by completing one full async review cycle (submit → review → resubmit → approve) without requiring a meeting.

**MVP Timeline:** Weekend implementation (2 days, ~20 hours total development time)

**Resource Requirements:** 
- Solo developer (Cash) with professional development experience
- Learning Go during implementation (new language, familiar concepts)
- Existing expertise: WebSocket, JavaScript/TypeScript, VPS deployment, systemd

**Technical Constraints:**
- 2GB RAM VPS (sufficient for Go application)
- One other small service already running on VPS
- No automated backups required initially
- Systemd deployment (no Docker in production)

### MVP Feature Set (Phase 1 - Weekend)

**Core User Journeys Supported:**
- Journey 1: Student submits code, receives inline annotations, fixes issues, resubmits
- Journey 2: Cash reviews submissions, adds annotations, approves/requests revisions

**Must-Have Capabilities:**

1. **Access Code Authentication**
   - Simple login for Student (shared access code)
   - Separate admin access for Cash
   - Session-based auth with cookies
   - No password reset or user management needed

2. **Code Submission Flow**
   - Submit PowerApps code snippet
   - Add context (what it does, how tested)
   - View submission list (active vs archived)
   - Clear submission confirmation

3. **Review Interface**
   - Inline annotations on specific lines
   - Annotation types: error, warning, info, praise
   - Side-by-side diff view for code edits
   - Overall remarks field
   - Status workflow: submitted → needs revision → approved

4. **Real-Time Notifications**
   - WebSocket presence indicator (who's online)
   - Notification: new submission received
   - Notification: review completed
   - Graceful fallback to polling if WebSocket fails

5. **Version History**
   - Immutable version tracking (append-only)
   - Compare any two versions with diff view
   - Track improvement over time
   - Each resubmission creates new version

6. **Archive System**
   - Soft delete with archive flag
   - Browse archived submissions
   - Unarchive capability
   - Never lose historical context

**MVP Success Criteria:**
- All 6 features functional and tested
- Deployed to VPS and accessible
- Performance targets met (< 2 second page loads)
- Student and Cash complete one full review cycle without a meeting

### Post-MVP Features

**Phase 2 (Post-MVP - After Weekend):**

**Local-First Sync:**
- Draft submissions in browser localStorage
- Sync when online
- Offline review remarks
- Conflict resolution for concurrent edits

**Enhanced Teaching Features:**
- Reusable teaching snippets library (common patterns Cash explains repeatedly)
- Progress dashboard with stats (submissions over time, approval rate trends)
- Rubric-based scoring system (structured feedback categories)
- Self-assessment before submission (Student rates own confidence)

**Timeline:** Phase 2 features added incrementally after MVP proves the async workflow eliminates meetings. Priority based on actual usage patterns observed in first month.

**Phase 3 (Expansion - Future Vision):**

**Multi-User Expansion:**
- Support for multiple reviewers (not just Cash)
- Team-wide code review workflows
- Role-based permissions (submitter, reviewer, admin)

**Platform Expansion:**
- Adapt for other low-code platforms (Salesforce, Mendix, OutSystems)
- Generic code review mode for any language
- Syntax highlighting for multiple languages

**Advanced Analytics:**
- Code quality trends over time
- Common mistake pattern detection
- Learning velocity metrics
- Automated suggestions based on historical patterns

**Timeline:** Vision features considered only after Phase 2 validates broader use cases beyond the initial two-person mentor-mentee workflow. Requires evidence of demand from other teams or use cases.

### Risk Mitigation Strategy

**Technical Risks:**

*Risk:* Learning Go while implementing on a weekend timeline  
*Mitigation:* 
- Parallel learning strategy (Day 1 basics, Day 2 features)
- Copy-paste acceleration from existing Go examples
- Feature flags to disable problematic features if needed
- Fallback: if WebSocket fails, use polling; if annotations fail, use simple text remarks

*Risk:* CodeMirror integration complexity  
*Mitigation:*
- Use CodeMirror 6 with minimal configuration
- Start with basic editor, add features incrementally
- Separate concerns: editor rendering vs annotation logic

**Market Risks:**

*Risk:* Tool doesn't actually eliminate meetings (workflow doesn't translate to async)  
*Mitigation:*
- MVP validates core assumption in first week
- Success metric: complete one review cycle without meeting
- If async doesn't work, pivot to meeting-assistant mode (take notes during meetings)

*Risk:* Student prefers in-person feedback despite tool availability  
*Mitigation:*
- Measure actual meeting reduction in first month
- Gather feedback on what's missing from async experience
- Iterate on annotation clarity and explanation quality

**Resource Risks:**

*Risk:* Weekend timeline proves insufficient  
*Mitigation:*
- Feature flags allow shipping with incomplete features
- Minimum viable feature set: authentication + submission + basic review (no WebSocket, no version history)
- Can extend to following weekend if needed

*Risk:* VPS resources insufficient (2GB RAM)  
*Mitigation:*
- Go's low memory footprint makes this unlikely
- SQLite is lightweight
- Monitor resource usage in first week
- Upgrade VPS if needed (low cost)

**Contingency Plan:**

If weekend MVP fails to deliver all 6 features:
- Ship with 3 core features: authentication, submission, basic review (text-only annotations)
- Add remaining features (WebSocket, version history, archive) in following week
- Still achieves core goal: async code review without meetings

## Functional Requirements

### Authentication & Access Control

- FR1: Student can log in using a shared access code
- FR2: Cash can log in using a separate admin access code
- FR3: System can maintain user sessions for 24 hours
- FR4: Users can log out and end their session
- FR5: System can distinguish between Student role and Cash (admin) role

### Code Submission Management

- FR6: Student can submit a PowerApps code snippet
- FR7: Student can add a description of what the code does
- FR8: Student can add notes about how they tested the code
- FR9: Student can view a list of their submissions
- FR10: Student can view the current status of each submission (submitted, under review, needs revision, approved)
- FR11: Student can resubmit code after receiving feedback
- FR12: Student can view their submission history

### Review & Annotation

- FR13: Cash can view all submitted code
- FR14: Cash can add inline annotations to specific lines of code
- FR15: Cash can categorize annotations by type (error, warning, info, praise)
- FR16: Cash can add overall remarks to a submission
- FR17: Cash can change submission status (submitted → under review → needs revision → approved)
- FR18: Cash can edit submitted code to demonstrate corrections
- FR19: Student can view inline annotations on their submitted code
- FR20: Student can view overall remarks from Cash
- FR21: Student can view a side-by-side diff comparing original code to Cash's edits

### Real-Time Collaboration

- FR22: Users can see who is currently online (presence indicator)
- FR23: Student can receive real-time notification when Cash completes a review
- FR24: Cash can receive real-time notification when Student submits new code
- FR25: System can fall back to periodic updates if real-time connection fails

### Version Control & History

- FR26: System can track all versions of a submission
- FR27: Student can view all previous versions of their submission
- FR28: Student can compare any two versions of their submission with a diff view
- FR29: Cash can view all previous versions of a submission
- FR30: System can preserve immutable history (versions cannot be deleted or modified)
- FR31: Users can see timestamps and authors for each version

### Archive & Data Management

- FR32: Cash can archive completed submissions
- FR33: Cash can view archived submissions separately from active submissions
- FR34: Cash can unarchive a submission if needed
- FR35: System can preserve all data when submissions are archived (soft delete)
- FR36: Users can filter submissions by status (active vs archived)

## Non-Functional Requirements

### Performance

**Page Load Performance:**
- NFR1: Initial page load completes in under 2 seconds on modern browsers over broadband connection
- NFR2: HTMX partial page updates complete in under 500ms
- NFR3: Diff view rendering completes in under 1 second for code snippets up to 500 lines

**Editor Performance:**
- NFR4: CodeMirror editor typing has no perceptible lag (< 16ms per keystroke)
- NFR5: Syntax highlighting applies in real-time without blocking user input

**Real-Time Performance:**
- NFR6: WebSocket connection establishes within 1 second of page load
- NFR7: Notification delivery occurs within 500ms of server event
- NFR8: Presence indicator updates within 2 seconds of user status change

**Fallback Performance:**
- NFR9: If WebSocket fails, polling fallback occurs every 10 seconds with minimal performance impact

### Security

**Authentication & Session Management:**
- NFR10: Access codes are stored using bcrypt hashing with minimum 10 rounds
- NFR11: Session cookies use httponly and secure flags
- NFR12: Session timeout occurs after 24 hours of inactivity
- NFR13: Failed login attempts are logged for security monitoring

**Data Protection:**
- NFR14: All HTTP traffic uses TLS 1.2 or higher (HTTPS only)
- NFR15: CSRF tokens protect all state-changing operations
- NFR16: SameSite cookie attribute prevents CSRF attacks
- NFR17: SQLite database file has restricted file permissions (owner read/write only)
- NFR18: Content Security Policy (CSP) headers restrict script sources and prevent XSS attacks

**Access Control:**
- NFR19: Student role can only access their own submissions
- NFR20: Cash (admin) role can access all submissions
- NFR21: Unauthenticated users are redirected to login page

**Error Handling:**
- NFR22: Error messages do not expose sensitive system information
- NFR23: Detailed error logs are written to stdout (captured by systemd) for debugging

### Reliability

**Uptime & Availability:**
- NFR24: System targets 95% uptime during business hours (M-F, 8am-6pm local time)
- NFR25: Planned maintenance occurs outside business hours when possible
- NFR26: System degrades gracefully if WebSocket fails (falls back to polling)

**Data Integrity:**
- NFR27: Zero data loss on submissions (every submission is persisted to SQLite)
- NFR28: Annotations are persisted immediately upon creation
- NFR29: Version history is immutable (no deletion or modification of historical versions)
- NFR30: Archive operations use soft delete (data is never physically deleted)

**Recovery:**
- NFR31: System restarts automatically via systemd if process crashes
- NFR32: SQLite database uses WAL mode for crash recovery
- NFR33: Manual database backup can be performed by copying SQLite file

### Usability

**Keyboard Navigation:**
- NFR34: All interactive elements are accessible via keyboard (tab order, enter/escape keys)
- NFR35: Form submissions can be triggered via Enter key
- NFR36: Modal dialogs can be dismissed via Escape key

**Browser Compatibility:**
- NFR37: System functions correctly on latest versions of Chrome, Firefox, Edge, and Safari
- NFR38: No support required for IE11 or mobile browsers

**Deployment:**
- NFR39: System deploys as single Go binary with embedded assets
- NFR40: Configuration via environment variables (no config files required)
- NFR41: Deployment to VPS completes in under 5 minutes using provided scripts
