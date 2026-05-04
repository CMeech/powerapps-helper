---
stepsCompleted: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
inputDocuments: ['_bmad-output/planning-artifacts/prd.md', '_bmad-output/planning-artifacts/architecture.md']
---

# UX Design Specification powerapps-helper

**Author:** Cash
**Date:** 2026-02-17T15:55:45-06:00

---

## Executive Summary

### Project Vision

PowerApps Helper digitizes the in-person code review workflow for remote mentor-mentee collaboration. Rather than forcing adoption of generic code review platforms, it replicates the specific patterns that work: pointing at lines becomes inline annotations, pair programming edits become side-by-side diffs, and immediate feedback becomes real-time notifications. The tool eliminates meeting overhead while preserving the clarity and teaching effectiveness of in-person reviews.

### Target Users

**Student (Submitter)**: Younger developer learning PowerApps, comfortable with code editors but lacking experience with best practices and common patterns. Needs clear, specific feedback that explains *why* something matters, not just what to fix. Success means learning faster through tight feedback loops without waiting for meeting slots.

**Cash (Reviewer)**: Remote mentor transitioning from in-person to async reviews. Needs efficient workflow that doesn't sacrifice teaching quality or create meeting overhead. Success means eliminating 2 meetings per week while maintaining code review effectiveness and seeing Student's improvement over time.

### Key Design Challenges

1. **Making annotations feel like conversation, not criticism**: Inline feedback must be supportive and clear enough to eliminate follow-up questions. Student should feel guided, not judged. Tone and specificity are critical.

2. **Maintaining context across versions**: When Student resubmits after fixes, both users need instant clarity on what changed and whether previous issues were addressed. Diff views must make version comparison effortless.

3. **Balancing immediacy with flexibility**: Real-time notifications keep the feedback loop tight, but neither user should feel pressured for instant responses. Presence indicators signal availability without creating urgency. Async-first with real-time awareness.

### Design Opportunities

1. **Visual learning through diffs**: Side-by-side comparisons where Cash demonstrates corrections become teaching moments. Student sees "before and after" clearly, learning patterns through example rather than explanation alone.

2. **Progress visibility**: Version history becomes a visual record of Student's improvement over time. Tracking growth motivates continued learning and shows tangible progress beyond individual reviews.

3. **Reducing repetitive explanations**: Clear, specific annotations reduce back-and-forth clarifications. Post-MVP opportunity for reusable teaching snippets when Cash explains the same pattern repeatedly.

## Core User Experience

### Defining Experience

The core experience revolves around three critical actions: **submitting code, annotating with clarity, and seeing changes effortlessly**. Student submits PowerApps code with context, Cash adds inline annotations that explain *why* something matters, and Student views diffs that make changes instantly obvious. The entire async loop (submit → annotate → fix → resubmit) depends on these interactions being frictionless and clear.

### Platform Strategy

**Web application, desktop-only** - Optimized for 1280x720+ resolution with mouse and keyboard interaction. Modern evergreen browsers only (Chrome, Firefox, Edge, Safari). Always-online architecture with real-time WebSocket notifications. CodeMirror 6 editor provides familiar code editing experience. No mobile responsive design needed - this is a focused desktop workflow tool.

### Effortless Interactions

1. **Instant diff visibility** - Seeing what changed between versions requires zero hunting. Side-by-side diff view shows changes immediately when comparing versions.

2. **Obvious annotation discovery** - When Student opens a reviewed submission, annotations visually jump out. No scrolling past feedback.

3. **One-click annotation creation** - Cash clicks a line, inline editor appears, types feedback, done. No multi-step modal flows or context switching.

4. **Persistent context** - When viewing v2, Student sees their original v1 code, Cash's annotations, their fixes, and the diff - all in one coherent view.

### Critical Success Moments

**Student's "Aha!" moment**: Opening Cash's review and immediately understanding what needs fixing from annotations alone - no confusion, no follow-up questions needed.

**Student's confidence moment**: Viewing the diff after fixing issues and knowing "I got it right this time" before resubmitting.

**Cash's efficiency moment**: Reviewing a submission and adding multiple annotations in under 10 minutes - pure flow, zero friction.

**Cash's teaching validation**: Seeing Student's v2 submission with all issues correctly fixed - proof the async workflow actually works for learning.

**Make-or-break interaction**: If annotations aren't clear enough or diffs are confusing, the entire async model fails and users revert to meetings. Clarity is non-negotiable.

### Experience Principles

1. **Clarity over cleverness** - Annotations and diffs must be immediately understandable. No ambiguity, no need for clarification calls. Explain *why*, not just *what*.

2. **Effortless comparison** - Seeing what changed between versions should be instant and obvious. Context is always visible. No cognitive load to understand changes.

3. **Frictionless annotation** - Adding feedback should be as fast as pointing at a screen in person. Click, type, done. No ceremony, no multi-step flows.

4. **Async-first, real-time aware** - Notifications keep the feedback loop tight, but no pressure for instant responses. Flexibility with awareness. Work when it works for you.

## Desired Emotional Response

### Primary Emotional Goals

Users should feel **supported, efficient, and clear** throughout the async code review workflow. Student feels guided and encouraged, never judged. Cash feels productive and effective as a mentor. Both users experience clarity without confusion, efficiency without pressure.

### Emotional Journey Mapping

**First discovery/login**: Simple, frictionless. "I can start immediately."

**Student submitting code**: Confident sharing work, not anxious about judgment. "It's safe to show what I don't know."

**Cash reviewing/annotating**: In flow, efficient. "I'm teaching effectively without wasting time."

**Student receiving feedback**: Supported and clear. "I know exactly what to do, and I feel guided, not criticized."

**Student fixing and resubmitting**: Accomplished. "I'm getting better at this."

**Cash seeing fixed v2**: Satisfied. "They got it. This is working."

**If something goes wrong**: Calm, not frustrated. Clear error messages prevent panic.

### Micro-Emotions

**Critical micro-emotions to cultivate:**
- **Confidence vs. Confusion**: Student must feel confident they understand feedback, never confused about what to fix
- **Trust vs. Skepticism**: Student trusts Cash's annotations are helping them learn, not just criticizing
- **Accomplishment vs. Frustration**: Seeing progress in version history creates accomplishment, not frustration over past mistakes
- **Calm vs. Anxiety**: Async nature removes meeting anxiety, creates calm focused work

**Emotions to actively avoid:**
- Judgment or shame when receiving feedback
- Pressure or urgency from real-time notifications
- Overwhelm from too much information at once
- Frustration from unclear diffs or hidden annotations

### Design Implications

**For "Supported"**: Annotation tone and language matter - use encouraging phrasing like "Consider adding..." not "You forgot...". Visual design should feel warm and approachable, not clinical or harsh. Color choices for annotation types (error, warning, praise) should reinforce supportive tone.

**For "Efficient"**: One-click actions, no multi-step flows. Cash adds annotations in seconds with inline editor. Student sees changes instantly with immediate diff rendering. No ceremony, no waiting, pure flow.

**For "Clear"**: High contrast visual treatment for annotations so they jump out. Obvious visual hierarchy in diff views (additions in green, deletions in red, unchanged context in neutral). Persistent context ensures nothing is hidden - all relevant information visible simultaneously.

### Emotional Design Principles

1. **Guide, don't judge** - Every interaction reinforces learning and growth, never criticism or shame. Language, visual design, and interaction patterns all support mentorship.

2. **Clarity creates confidence** - When users understand exactly what's happening and what to do next, they feel confident. Ambiguity creates anxiety.

3. **Efficiency feels respectful** - Fast, frictionless interactions show respect for users' time. Every saved click reinforces "this tool works for me."

4. **Async removes pressure** - Real-time awareness without real-time demands. Notifications inform, they don't pressure. Users work when it works for them.

## UX Pattern Analysis & Inspiration

### Inspiring Products Analysis

**GitLab - Simple UI Excellence:**
GitLab's code review interface demonstrates the power of simplicity and focus. Clean, uncluttered design where code and comments dominate the screen. Side-by-side diff views make changes immediately obvious. Inline comments appear exactly where they belong, attached to specific line numbers. Navigation is straightforward - users always know where they are. Information hierarchy is clear: most important content (code, feedback) takes visual priority over UI chrome.

**Real-Time Notifications Done Right:**
Effective real-time notifications inform without interrupting. Unobtrusive visual indicators (toast notifications, presence dots, badge counts) provide awareness without demanding immediate attention. Clear, actionable messages: "New submission" or "Review completed" - users know exactly what happened. Dismissible and non-accumulating - they don't create noise or overwhelm.

### Transferable UX Patterns

**From GitLab's Simplicity:**
- **Side-by-side diff view** - Makes version comparison effortless, supports "seeing what changed" core experience goal
- **Inline annotations attached to line numbers** - Comments appear exactly where they're relevant, no hunting required
- **Minimal chrome, maximum content** - Focus on code and feedback, not UI decoration. Every pixel serves the core workflow.
- **Clear visual hierarchy** - Code is primary, annotations are secondary but visually obvious through contrast and positioning

**From Real-Time Notifications:**
- **Toast notifications in corner** - "Student submitted new code" with direct link, appears briefly then dismisses
- **Simple presence indicator** - Green dot = online, gray dot = offline. No complexity, instant understanding.
- **Notification badges** - "2 new submissions" on list view, provides count without interruption
- **Visual-only awareness** - No sounds, no modal interruptions. Information available when user looks, not forced upon them.

### Anti-Patterns to Avoid

**Overloaded UI** - Don't add features "just in case" or because competitors have them. Two users, focused workflow. Every UI element must justify its existence. Complexity is the enemy of efficiency.

**Notification spam** - Only notify on meaningful events: submission created, review completed. Not every annotation added, not every page view. Respect attention as a scarce resource.

**Hidden context** - Never make users hunt for information they need. If annotations exist, make them visually obvious. If versions changed, show the diff immediately. No "click here to see more" when the information is critical.

**Complex navigation** - Two users, simple workflow (submit → review → resubmit). Don't over-architect navigation with deep hierarchies or multiple paths to the same content. One clear path to each destination.

### Design Inspiration Strategy

**What to Adopt Directly:**
- GitLab's side-by-side diff pattern - proven, clear, supports core "seeing what changed" goal
- Simple presence indicators - minimal visual weight, maximum information
- Toast notifications for async events - inform without interrupting

**What to Adapt:**
- GitLab's inline comment UI - adapt for teaching tone (supportive, not just informational)
- Notification patterns - simplify further for two-user context (no @mentions, no threading, just direct events)

**What to Avoid:**
- Feature bloat from enterprise code review tools - no PR workflows, no approval chains, no complex permissions
- Aggressive notifications - no sounds, no browser push, no email (unless post-MVP user request)
- Navigation complexity - keep it flat and obvious

**Guiding Principle:** When in doubt, choose simplicity. GitLab's clarity comes from focus, not features. Real-time awareness works because it's unobtrusive. Every design decision should ask: "Does this make the core workflow simpler or more complex?"

## Design System Foundation

### Design System Choice

**Bootstrap 5** - Established design system optimized for rapid development with server-rendered HTML. Provides proven component library with minimal JavaScript requirements, making it ideal for Go + HTMX + html/template stack. Pre-built components (forms, cards, badges, toasts, grid system) accelerate weekend MVP timeline while maintaining professional polish.

### Rationale for Selection

**Speed over uniqueness**: Weekend timeline (20 hours) prioritizes rapid development. Bootstrap's pre-built components save hours compared to custom CSS implementation.

**HTMX compatibility**: Bootstrap 5 works seamlessly with server-rendered HTML and HTMX partial updates. Minimal JavaScript conflicts, no framework dependencies.

**Proven patterns**: Form validation, toast notifications, badge indicators, and grid layouts all built-in. No need to reinvent common UI patterns.

**Internal tool context**: No brand differentiation requirements. Bootstrap's professional defaults are appropriate for internal code review tool.

**Layout support**: Grid system perfectly supports side-by-side diff view (col-6 + col-6) and responsive card layouts for submission lists.

### Implementation Approach

**Setup**: Include Bootstrap 5 CSS/JS via CDN or embed in Go binary using embed directive. No build process required for MVP.

**Core Components Used**:
- **Forms** - Submission form with built-in validation styling
- **Cards** - Submission list items with consistent spacing and borders
- **Badges** - Status indicators (submitted, needs revision, approved), notification counts
- **Toast notifications** - Real-time event notifications (new submission, review completed)
- **Grid system** - Side-by-side diff layout, responsive submission lists
- **Buttons** - Primary actions, annotation triggers with consistent styling

**Integration with CodeMirror**: Bootstrap handles page layout and UI chrome. CodeMirror 6 handles code editor with its own styling. Clear separation of concerns.

### Customization Strategy

**Maintain simplicity**: Avoid generic "Bootstrap look" while preserving speed benefits. Customize strategically, not comprehensively.

**Color System**:
- Override primary color if brand requirements emerge
- Use muted colors for UI chrome, high contrast for critical content
- Annotation type colors: Error (red/danger), Warning (yellow/warning), Info (blue/info), Praise (green/success)
- Presence indicators: Green dot (online), gray dot (offline)

**Typography**:
- Monospace font for code (CodeMirror default)
- Clean sans-serif for UI text (Bootstrap default Segoe UI/system fonts)
- Clear hierarchy: headings, body text, code all visually distinct

**Spacing & Layout**:
- Generous whitespace - don't cram content
- Bootstrap spacing utilities (m-3, p-4) for consistency
- Focus on content, minimal decoration

**Simplification Principle**: Don't use every Bootstrap component. Only include what serves the core workflow. Remove unnecessary borders, shadows, and decoration. GitLab-inspired simplicity: content dominates, UI recedes.

## Core User Experience Definition

### Defining Experience

**"See exactly what changed and why"** - The moment Student opens a reviewed submission and instantly understands what to fix through clear annotations and side-by-side diffs. This is the make-or-break interaction: if Student comprehends feedback without follow-up questions, the async workflow succeeds. If confusion occurs, users revert to meetings. Everything else in the product supports this single critical moment of clarity.

### User Mental Model

**Current solution (in-person reviews):** Cash points at the screen saying "This line needs a null check." Student sees exactly where and understands immediately. Visual + verbal explanation creates instant clarity.

**User expectations when opening a review:**
- Annotations should jump out visually - no hunting required
- Each annotation attached to the exact line it references
- The "why" explanation clear enough to act on without asking questions
- Diff view feels like natural "before and after" comparison

**Confusion points to avoid:**
- Annotations buried or hard to find in the interface
- "Why" explanations too brief or unclear
- Version comparison requires mental gymnastics
- Missing context (what was the original code?)

**Why existing solutions fail:**
- **GitHub PRs**: Too much ceremony, designed for team workflows not mentor-mentee teaching
- **Email/Slack**: Annotations get separated from code, context is lost across messages
- **Both**: Hard to see "before and after" clearly, requires clicking through multiple views

### Success Criteria

**Student opens a reviewed submission and experiences:**

1. **Instant visual clarity** - Annotations immediately obvious through high contrast, clear indicators on annotated lines. No scrolling or searching required.

2. **Zero ambiguity** - Each annotation explains *what* to fix and *why* it matters. Student can act on feedback without follow-up questions.

3. **Effortless comparison** - Side-by-side diff shows original vs. current (or Cash's suggested edits). Changes color-coded (green additions, red deletions). Context lines show surrounding code.

4. **Persistent context** - Student sees original submission notes, Cash's overall remarks, and line-by-line annotations all in one view. Nothing hidden behind clicks.

5. **Confidence to act** - After viewing review, Student feels "I know exactly what to do" not "I need to ask Cash what they meant."

**Success indicators:**
- Student resubmits v2 without asking clarifying questions
- Annotations address actual issues (v2 fixes match v1 feedback)
- Time from "review completed" notification to "v2 submitted" is short (same day)

**Automatic behaviors:**
- Diff view generates on page load (no "click to compare" button)
- Annotations appear inline with code (no separate panel to toggle)
- Version history visible (Student sees they're on v1, can navigate to v2, etc.)

### UX Pattern Strategy

**Established patterns adopted:**
- **Side-by-side diff view** - Proven pattern from GitLab, GitHub, every code review tool. Users understand green = added, red = removed.
- **Inline annotations** - Comments attached to line numbers. Familiar from Google Docs, GitHub, code review tools.
- **Version history** - Timeline of changes. Users understand v1 → v2 → v3 progression.

**Unique twist within familiar patterns:**
- **Teaching tone in annotations** - Not just "fix this" but "here's why this matters" (supportive, not critical)
- **Automatic diff display** - No clicking to compare, it's just there (removes friction)
- **Persistent context** - Everything visible at once, no toggling panels or tabs (reduces cognitive load)

**No novel patterns needed** - Users bring mental models from existing code review tools. We're not teaching new interactions, we're making familiar patterns work better for the mentor-mentee use case.

### Experience Mechanics

**1. Initiation:**
- Student receives notification: "Cash completed review"
- Clicks notification or navigates to submission from list
- Page loads with review view

**2. Interaction:**
- **Visual scan**: Student's eyes immediately see annotated lines (highlighted, icon/badge indicator)
- **Read annotations**: Click or hover on line to read Cash's feedback (inline or tooltip)
- **View diff**: Side-by-side comparison shows original (left) vs. current or Cash's edits (right)
- **Read overall remarks**: Cash's summary at top or bottom of review

**3. Feedback:**
- **Annotation indicators**: Visual markers (colored dots, badges) show which lines have feedback
- **Annotation types**: Color-coded by severity (error=red, warning=yellow, info=blue, praise=green)
- **Diff highlighting**: Green background for additions, red for deletions, neutral for unchanged context
- **Status badge**: "Needs Revision" or "Approved" clearly visible

**4. Completion:**
- Student understands all feedback
- Knows exactly what to fix
- Clicks "Resubmit" button (or navigates to submission form)
- Feels confident: "I got this"

## Visual Design Foundation

### Color System

**Bootstrap 5 semantic colors with strategic customization for code review context:**

**Semantic Color Mapping:**
- **Primary (blue)**: Main actions, links, interactive elements - Bootstrap default
- **Success (green)**: Approved status badges, praise annotations, diff additions (added lines)
- **Warning (yellow/orange)**: Warning annotations, "needs revision" status, caution indicators
- **Danger (red)**: Error annotations, critical issues, diff deletions (removed lines)
- **Info (blue)**: Info annotations, neutral feedback, helpful tips

**UI Chrome Colors:**
- **Light grays (#f8f9fa, #e9ecef)**: Backgrounds, subtle borders, UI separation
- **Dark grays (#212529, #495057)**: Body text, headings, high-contrast content
- **White (#ffffff)**: Content areas, cards, code backgrounds

**Annotation Visual Strategy:**
High contrast indicators ensure annotations jump out visually. Colored badges or dots on line numbers use full saturation semantic colors. Annotation text maintains WCAG AA contrast ratios (4.5:1 minimum) for readability.

**Accessibility Compliance:**
All color combinations meet WCAG AA standards. Color is never the only indicator - icons and text labels accompany color coding. Diff views use both color and symbols (+/-) for additions/deletions.

### Typography System

**Professional and clean tone with system font stack for performance and familiarity.**

**Font Families:**
- **UI Text**: Bootstrap default system font stack (Segoe UI, Roboto, Helvetica Neue, Arial, sans-serif) - native, fast, familiar
- **Code**: Monospace (handled by CodeMirror 6) - Consolas, Monaco, Courier New fallbacks

**Type Scale:**
- **H1 (2.5rem/40px)**: Page titles (rare, only main headings)
- **H2 (2rem/32px)**: Section headings (Submission title, Review heading)
- **H3 (1.75rem/28px)**: Subsection headings (Version history, Overall remarks)
- **H4 (1.5rem/24px)**: Component headings (rarely used)
- **Body (1rem/16px)**: Default text, annotations, form labels
- **Small (0.875rem/14px)**: Metadata, timestamps, secondary information

**Line Heights:**
- Headings: 1.2 (tight, impactful)
- Body text: 1.5 (readable, comfortable)
- Code: 1.6 (extra space for readability in dense code)

**Font Weights:**
- Regular (400): Body text, annotations
- Medium (500): Emphasis, active states
- Bold (700): Headings, critical information

**Rationale:** System fonts load instantly, feel native to each platform, and require zero configuration. Professional without being corporate. Clean without being cold.

### Spacing & Layout Foundation

**Airy and spacious layout prioritizing code visibility and teaching clarity.**

**Spacing System:**
- **Base unit: 8px** (Bootstrap's default spacing scale)
- **Spacing utilities**: Bootstrap's m-* and p-* classes (m-3 = 1rem = 16px, m-4 = 1.5rem = 24px)
- **Generous whitespace**: Teaching tool, not data-dense dashboard
- **Breathing room**: More space around critical content (code blocks, annotations)

**Layout Principles:**

1. **Code dominates the viewport** - Side-by-side diff takes 80%+ of screen width, minimal sidebar/chrome
2. **Vertical rhythm** - Consistent spacing between sections (24px between major sections, 16px between related elements)
3. **Grid-based layout** - Bootstrap's 12-column grid for side-by-side diffs (col-6 + col-6 for equal split)
4. **Single-column for forms** - Submission form is simple, centered (max-width 800px), focused on task

**Content Density:**
- **Low density**: One primary task per screen (submit code OR review code, not both)
- **Focused attention**: Minimal navigation, no competing elements
- **Scrollable content**: Code can be long, vertical scroll is natural for developers

**Responsive Strategy:**
Desktop-only (1280x720 minimum). No mobile breakpoints needed. Optimize for typical developer screens (1920x1080+).

### Accessibility Considerations

**WCAG AA Compliance:**
- **Text contrast**: Minimum 4.5:1 for body text, 3:1 for large text (18px+)
- **Interactive elements**: Minimum 3:1 contrast for focus indicators and UI components
- **Color independence**: Never rely on color alone - use icons, labels, and text

**Keyboard Navigation:**
- **Tab order**: Logical flow through interactive elements (forms, buttons, annotations)
- **Focus indicators**: Clear visual focus states (Bootstrap default outline + custom highlight)
- **Keyboard shortcuts**: Enter to submit forms, Escape to close modals, arrow keys for navigation (future enhancement)

**Readability:**
- **Minimum font size**: 16px body text (no text smaller than 14px except metadata)
- **Line length**: Max 80-100 characters per line for prose (code can be wider)
- **Line height**: 1.5 for body text ensures comfortable reading

**Screen Reader Support:**
- Semantic HTML (proper heading hierarchy, form labels, ARIA labels where needed)
- Alt text for icons and visual indicators
- Status announcements for real-time notifications (ARIA live regions)

**Visual Clarity:**
- High contrast for critical information (annotations, status badges)
- Generous spacing prevents visual crowding
- Clear visual hierarchy guides attention to important content

## Design Direction Decision

### Design Directions Explored

Three focused variations were explored for the critical Review page experience:

**Direction 1: Inline Annotations Always Visible** - Annotations expand inline when clicked, with colored badges on line numbers. All feedback visible without hidden panels or hover states.

**Direction 2: Hover-to-Reveal Annotations** - Colored dots on annotated lines with tooltip details on hover. Cleaner initial view with details on demand.

**Direction 3: Annotation Sidebar** - Code on left (8 columns), annotations panel on right (4 columns). Traditional code review pattern with separated concerns.

### Chosen Direction

**Direction 1: Inline Annotations Always Visible**

This direction provides maximum clarity and aligns perfectly with the core experience goal "See exactly what changed and why." All annotations are immediately visible inline below their corresponding code lines, with colored badges and border indicators for visual prominence.

**Key Visual Elements:**
- **Colored badges on line numbers**: Error (red), Warning (yellow), Info (blue), Praise (green)
- **Inline annotation expansion**: Annotations appear directly below annotated lines with matching color-coded left borders
- **Status badge**: Clearly visible in submission header (Needs Revision, Approved)
- **Overall remarks section**: Summary feedback at bottom of review
- **Side-by-side diff view**: Integrated below annotations for version comparison

### Design Rationale

**Supports core experience**: Direction 1 ensures Student sees all feedback immediately without hunting, hovering, or clicking through panels. This directly supports the defining experience of "instant understanding without follow-up questions."

**Aligns with emotional goals**: 
- **Supported**: Annotations are prominent and explanatory, creating a teaching environment not a critical one
- **Efficient**: No extra clicks or hovers required, all information visible at once
- **Clear**: Color coding, visual hierarchy, and inline positioning eliminate ambiguity

**Matches inspiration**: GitLab's inline comment pattern proven effective for code review. We're adopting this familiar pattern with enhanced teaching tone and visual clarity.

**Teaching-focused**: Annotations are not just markers but full explanations visible by default. Student can read through all feedback in one pass, understanding context and reasoning for each suggestion.

**Accessibility**: All information visible without interaction requirements. Screen readers can navigate linearly through code and annotations. Color coding supplemented with text labels (Error, Warning, Praise).

### Implementation Approach

**Component Structure:**
- Bootstrap 5 cards for submission containers
- Custom CSS for code line styling and annotation display
- CodeMirror 6 for code editing interface (Cash's review mode)
- HTMX for dynamic annotation additions without full page reload

**Visual Hierarchy:**
1. Submission header with title and status badge (most prominent)
2. Code with inline annotations (primary content, 80%+ viewport width)
3. Overall remarks (summary, secondary importance)
4. Side-by-side diff view (comparison tool, below primary content)

**Interaction Pattern:**
- Annotations always visible (no click to expand in MVP)
- Scroll to navigate through code and feedback
- Click "Resubmit" button to create new version
- Future enhancement: Click annotation badge to highlight/focus

**Color Application:**
- Error annotations: Red badge (#dc3545), red left border, light red background (#f8d7da)
- Warning annotations: Yellow badge (#ffc107), yellow left border, light yellow background (#fff3cd)
- Info annotations: Blue badge (#0dcaf0), blue left border, light blue background
- Praise annotations: Green badge (#198754), green left border, light green background (#d1e7dd)

**Spacing:**
- 24px between major sections (header, code, remarks)
- 16px between code lines and inline annotations
- 8px padding within annotation boxes
- Generous whitespace around code blocks (16px padding)

## User Journey Flows

### Student Submission Flow

**Goal:** Submit PowerApps code for review with context and test notes.

**Entry Point:** Student has code ready for review, navigates to tool.

**Flow Diagram:**

```mermaid
flowchart TD
    Start([Student has code to review]) --> Login{Logged in?}
    Login -->|No| LoginPage[Navigate to login page]
    LoginPage --> EnterCode[Enter access code]
    EnterCode --> Dashboard[Dashboard/Submission list]
    Login -->|Yes| Dashboard
    
    Dashboard --> NewSubmission[Click 'New Submission' button]
    NewSubmission --> SubmissionForm[Submission form page]
    
    SubmissionForm --> EnterTitle[Enter submission title]
    EnterTitle --> PasteCode[Paste PowerApps code]
    PasteCode --> AddContext[Add context: what it does]
    AddContext --> AddTests[Add test notes: how tested]
    AddTests --> Preview{Preview looks good?}
    
    Preview -->|No| EditForm[Edit form fields]
    EditForm --> Preview
    Preview -->|Yes| Submit[Click 'Submit' button]
    
    Submit --> Validate{Form valid?}
    Validate -->|No| ShowError[Show validation errors inline]
    ShowError --> EditForm
    Validate -->|Yes| SaveSubmission[Save to database]
    
    SaveSubmission --> NotifyCash[Send WebSocket notification to Cash]
    NotifyCash --> ShowSuccess[Show success message]
    ShowSuccess --> RedirectList[Redirect to submission list]
    RedirectList --> SeeSubmission[See new submission with 'Submitted' status]
    SeeSubmission --> End([Wait for review])
```

**Key Interactions:**
- 4-field form: title, code, context, test notes
- Inline validation prevents submission errors
- Success confirmation with redirect to submission list
- WebSocket notification sent to Cash automatically

**Success Criteria:** Student sees "Submission received" confirmation and new submission appears in list with "Submitted" status.

### Cash Review Flow

**Goal:** Review submitted code, add inline annotations, set status, notify Student.

**Entry Point:** Cash receives WebSocket notification "New submission from Student" or navigates to dashboard.

**Flow Diagram:**

```mermaid
flowchart TD
    Start([Cash receives notification]) --> NotifClick{Click notification?}
    NotifClick -->|Yes| ReviewPage[Open review page directly]
    NotifClick -->|No| Dashboard[Navigate to dashboard later]
    Dashboard --> SubmissionList[See submission list]
    SubmissionList --> ClickSubmission[Click submission to review]
    ClickSubmission --> ReviewPage
    
    ReviewPage --> ViewCode[View submitted code]
    ViewCode --> ReadContext[Read Student's context & test notes]
    ReadContext --> StartReview[Begin code review]
    
    StartReview --> ReviewLine{Review each line}
    ReviewLine --> NeedAnnotation{Need annotation?}
    NeedAnnotation -->|Yes| ClickLine[Click line number]
    ClickLine --> InlineEditor[Inline annotation editor appears]
    InlineEditor --> SelectType[Select type: error/warning/info/praise]
    SelectType --> TypeMessage[Type annotation message]
    TypeMessage --> SaveAnnotation[Save annotation]
    SaveAnnotation --> ReviewLine
    
    NeedAnnotation -->|No| NextLine[Move to next line]
    NextLine --> MoreLines{More lines?}
    MoreLines -->|Yes| ReviewLine
    MoreLines -->|No| AddRemarks[Add overall remarks]
    
    AddRemarks --> SetStatus{Set status}
    SetStatus -->|Needs Revision| MarkRevision[Mark 'Needs Revision']
    SetStatus -->|Approved| MarkApproved[Mark 'Approved']
    
    MarkRevision --> SaveReview[Save review]
    MarkApproved --> SaveReview
    SaveReview --> NotifyStudent[Send WebSocket notification to Student]
    NotifyStudent --> ShowConfirm[Show 'Review completed' confirmation]
    ShowConfirm --> End([Return to dashboard])
```

**Key Interactions:**
- Click line number to add annotation (inline editor appears)
- Select annotation type: error, warning, info, praise
- Type message with teaching tone
- Add overall remarks at end
- Set status: Needs Revision or Approved
- Automatic notification to Student

**Success Criteria:** Cash completes review in under 10 minutes. Student receives clear, actionable feedback without needing clarification.

### Student Resubmission Flow

**Goal:** View feedback, understand issues, fix code, resubmit new version.

**Entry Point:** Student receives "Review completed" notification.

**Flow Diagram:**

```mermaid
flowchart TD
    Start([Student receives 'Review completed' notification]) --> OpenReview[Click notification → Open review page]
    OpenReview --> ViewAnnotations[See inline annotations on code]
    ViewAnnotations --> ReadFeedback[Read each annotation]
    ReadFeedback --> ViewRemarks[Read overall remarks]
    ViewRemarks --> CheckStatus{Status?}
    
    CheckStatus -->|Approved| Celebrate[Celebrate success!]
    Celebrate --> End1([Done - no resubmission needed])
    
    CheckStatus -->|Needs Revision| UnderstandIssues{Understand all issues?}
    UnderstandIssues -->|No| AskCash[Ask Cash for clarification]
    AskCash --> UnderstandIssues
    UnderstandIssues -->|Yes| FixCode[Fix code based on annotations]
    
    FixCode --> LocalEdit[Edit code locally in PowerApps]
    LocalEdit --> TestFixes[Test the fixes]
    TestFixes --> FixesWork{Fixes work?}
    FixesWork -->|No| FixCode
    FixesWork -->|Yes| ReadyResubmit[Ready to resubmit]
    
    ReadyResubmit --> ClickResubmit[Click 'Resubmit' button on review page]
    ClickResubmit --> ResubmitForm[Resubmission form pre-filled]
    ResubmitForm --> UpdateCode[Update code with fixes]
    UpdateCode --> UpdateContext[Update context: what changed]
    UpdateContext --> PreviewV2{Preview looks good?}
    
    PreviewV2 -->|No| EditResubmit[Edit form]
    EditResubmit --> PreviewV2
    PreviewV2 -->|Yes| SubmitV2[Click 'Submit' button]
    
    SubmitV2 --> ValidateV2{Form valid?}
    ValidateV2 -->|No| ShowErrorV2[Show validation errors]
    ShowErrorV2 --> EditResubmit
    ValidateV2 -->|Yes| CreateVersion[Create new version v2]
    
    CreateVersion --> NotifyCashV2[Send notification to Cash]
    NotifyCashV2 --> ShowSuccessV2[Show 'v2 submitted' success]
    ShowSuccessV2 --> ViewDiff[View diff: v1 vs v2]
    ViewDiff --> End2([Wait for v2 review])
```

**Key Interactions:**
- View all annotations inline (Direction 1 design)
- Read overall remarks for summary
- Fix code locally, test changes
- Click "Resubmit" button from review page
- Form pre-filled with previous submission
- Update code and context
- View diff showing v1 vs v2 changes

**Success Criteria:** Student understands all feedback without asking questions. Resubmits same day with issues fixed. Feels confident about improvements.

### Journey Patterns

**Notification → Action Pattern:**
- WebSocket notification appears (toast in corner)
- Click notification → Direct to relevant page
- Or navigate manually later from dashboard
- Used in: Cash receives submission, Student receives review

**Form → Validate → Save Pattern:**
- Fill form fields (title, code, context)
- Preview before submit (optional but encouraged)
- Inline validation errors (red text, specific field)
- Success confirmation (green message, redirect)
- Used in: Submission, Resubmission

**Review → Annotate → Complete Pattern:**
- View content (code with context)
- Add feedback inline (click line, type annotation)
- Set status (Needs Revision or Approved)
- Notify other user (automatic WebSocket)
- Used in: Cash review flow

**Version Comparison Pattern:**
- View current version
- Select previous version to compare
- Side-by-side diff view (v1 left, v2 right)
- Color-coded changes (green added, red removed)
- Used in: Resubmission review, version history

### Flow Optimization Principles

**1. Minimize steps to value:**
- Student submits in 4 fields (title, code, context, tests) - no unnecessary ceremony
- Cash reviews and annotates without page changes - inline editor keeps flow
- Resubmit button on review page - no navigation back to forms

**2. Clear progress indicators:**
- Status badges show current state (Submitted, Needs Revision, Approved)
- Notifications confirm actions completed ("Review completed", "v2 submitted")
- Version numbers visible (v1, v2, v3) show progression

**3. Error recovery:**
- Validation errors show inline with specific field guidance
- Student can ask for clarification if annotations unclear (edge case, not primary flow)
- All versions preserved - can always view previous submissions

**4. Moments of delight:**
- Success messages celebrate accomplishments ("Great! Your submission has been received")
- Diff view shows progress visually (Student sees their improvements)
- Praise annotations (green) highlight what Student did well

**5. Reduce cognitive load:**
- One primary task per screen (submit OR review, not both)
- Persistent context (all relevant info visible, no hidden panels)
- Familiar patterns (form submission, inline comments, diff views)
