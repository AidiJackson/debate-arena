# UI Brief & Figma Design Specifications

**Project:** Debate Arena - Frontend UI
**Backend API:** Debate Arena REST API
**Design Tool:** Figma
**Target Platform:** Web (Framer)

---

## Overview

This document outlines the UI/UX design requirements for the Debate Arena frontend. The interface should provide an intuitive, engaging experience for users to create AI-vs-AI debates and explore the results.

---

## Design Principles

### 1. **Clarity**
- Clear visual hierarchy
- Easy-to-scan debate transcripts
- Obvious call-to-action buttons

### 2. **Engagement**
- Dynamic, conversational feel
- Visual distinction between advocate/skeptic
- Celebratory moments (debate complete, winner revealed)

### 3. **Efficiency**
- Minimal clicks to start a debate
- Smart defaults for all parameters
- Quick access to suggested lines

### 4. **Accessibility**
- WCAG 2.1 AA compliance
- High contrast text
- Keyboard navigation
- Screen reader support

---

## Color Palette

### Primary Colors
- **Advocate Blue:** `#3B82F6` (For advocate side, positive actions)
- **Skeptic Orange:** `#F59E0B` (For skeptic side, cautionary tones)
- **Neutral Gray:** `#6B7280` (For neutral elements)
- **Background:** `#F9FAFB` (Light mode), `#1F2937` (Dark mode)

### Semantic Colors
- **Success:** `#10B981` (Completed debates, confirmation)
- **Error:** `#EF4444` (Errors, warnings)
- **Info:** `#3B82F6` (Information, tips)
- **Balanced:** `#8B5CF6` (When debate is balanced)

### Text Colors
- **Primary Text:** `#111827` (Light mode), `#F9FAFB` (Dark mode)
- **Secondary Text:** `#6B7280`
- **Disabled Text:** `#D1D5DB`

---

## Typography

### Font Family
- **Primary:** Inter, -apple-system, system-ui
- **Monospace (code):** 'Fira Code', 'Courier New', monospace

### Type Scale
- **H1 (Page Title):** 36px / 2.25rem, Bold, Line height 1.2
- **H2 (Section):** 24px / 1.5rem, Semibold, Line height 1.3
- **H3 (Subsection):** 18px / 1.125rem, Semibold, Line height 1.4
- **Body:** 16px / 1rem, Regular, Line height 1.6
- **Small:** 14px / 0.875rem, Regular, Line height 1.5
- **Caption:** 12px / 0.75rem, Regular, Line height 1.4

---

## Layout & Structure

### Main Views

#### 1. **Debate Creation Form** (Entry Point)

**Components:**
- Hero section with tagline
- Form with debate parameters
- Preview of what will happen
- Submit button (primary CTA)

**Layout:**
```
┌─────────────────────────────────────────────────┐
│  Header (Logo, Navigation)                      │
├─────────────────────────────────────────────────┤
│                                                 │
│  [Hero Section]                                 │
│  "Explore complex decisions through AI debate" │
│                                                 │
│  ┌─────────────────────────────────────────┐   │
│  │  Debate Topic                           │   │
│  │  [Text Area]                            │   │
│  │                                         │   │
│  │  Frame: [Dropdown]  Rounds: [Slider]   │   │
│  │  Audience: [Dropdown]  Tone: [Buttons] │   │
│  │  Length: [Toggle: Short/Standard]      │   │
│  │                                         │   │
│  │  [Generate Debate] (Primary Button)    │   │
│  └─────────────────────────────────────────┘   │
│                                                 │
└─────────────────────────────────────────────────┘
```

---

#### 2. **Loading State** (During Generation)

**Components:**
- Animated spinner/progress indicator
- Encouraging message ("AI is debating...")
- Estimated time remaining (optional)
- Cancel button (optional)

**Layout:**
```
┌─────────────────────────────────────────────────┐
│                                                 │
│               [Animated Spinner]                │
│                                                 │
│         AI is debating your scenario...         │
│                                                 │
│           This may take 10-30 seconds           │
│                                                 │
└─────────────────────────────────────────────────┘
```

---

#### 3. **Debate Results** (Primary View)

**Sections:**
1. Session metadata (topic, frame, settings)
2. Debate transcript (all turns)
3. Judge summary
4. Action buttons (Copy, Share, Save, New Debate)

**Layout:**
```
┌─────────────────────────────────────────────────┐
│  Header                        [New Debate]     │
├─────────────────────────────────────────────────┤
│  Topic: "Should I offer 20% discount?"          │
│  Frame: Business Decision  |  Rounds: 3         │
├─────────────────────────────────────────────────┤
│                                                 │
│  ┌─────────────────────────────────────────┐   │
│  │  Round 1 - Opening                      │   │
│  │  ┌────────────────────────────────────┐ │   │
│  │  │ 👍 Advocate                        │ │   │
│  │  │ [Argument text...]                 │ │   │
│  │  └────────────────────────────────────┘ │   │
│  │  ┌────────────────────────────────────┐ │   │
│  │  │ 👎 Skeptic                         │ │   │
│  │  │ [Counter-argument text...]         │ │   │
│  │  └────────────────────────────────────┘ │   │
│  └─────────────────────────────────────────┘   │
│                                                 │
│  [... Rounds 2 & 3 ...]                         │
│                                                 │
│  ┌─────────────────────────────────────────┐   │
│  │  Judge's Decision: BALANCED 🏆          │   │
│  │  ───────────────────────────────────    │   │
│  │  Rationale: [Judge's analysis...]       │   │
│  │                                         │   │
│  │  Key Points For:                        │   │
│  │  • [Point 1]                            │   │
│  │  • [Point 2]                            │   │
│  │                                         │   │
│  │  Key Points Against:                    │   │
│  │  • [Counter 1]                          │   │
│  │  • [Counter 2]                          │   │
│  │                                         │   │
│  │  Recommended Stance: [Advice...]        │   │
│  │                                         │   │
│  │  Suggested Lines:                       │   │
│  │  ┌──────────────────────────────────┐  │   │
│  │  │ "You might say: ..."        [Copy]│  │   │
│  │  └──────────────────────────────────┘  │   │
│  └─────────────────────────────────────────┘   │
│                                                 │
│  [Share] [Save to History] [New Debate]        │
│                                                 │
└─────────────────────────────────────────────────┘
```

---

## Component Specifications

### Debate Turn Card

**Visual Design:**
- Card with subtle shadow
- Left border color-coded (blue for advocate, orange for skeptic)
- Avatar/icon for side
- Round and role label
- Expandable/collapsible (optional)

**States:**
- Default
- Expanded (if long content)
- Highlighted (when referenced in summary)

**Specifications:**
```
┌─────────────────────────────────────────┐
│ 👍 Advocate     Round 1 - Opening       │
├─────────────────────────────────────────┤
│                                         │
│ [Argument content text, properly        │
│  formatted with paragraphs...]          │
│                                         │
└─────────────────────────────────────────┘

Border-left: 4px solid #3B82F6
Padding: 16px
Border-radius: 8px
Background: White
```

---

### Summary Section

**Visual Design:**
- Prominent section at end of debate
- Winner badge/trophy icon
- Collapsible subsections for each element
- Copy buttons on suggested lines

**Components:**
1. **Winner Badge:** Large, celebratory
2. **Rationale:** Paragraph text, readable
3. **Key Points:** Bulleted lists, icon-prefixed
4. **Recommended Stance:** Highlighted box
5. **Suggested Lines:** Copyable cards

---

### Form Inputs

#### Topic Input (Text Area)
- **Placeholder:** "E.g., Should I offer a 20% discount to close this client?"
- **Min height:** 80px
- **Max length:** 2000 characters
- **Character counter:** Show remaining

#### Frame Selector (Dropdown)
- **Options:**
  - 💼 Business Decision
  - 🤝 Negotiation
  - ✉️ Email Response
  - 🎭 General / Fun
- **Default:** General / Fun

#### Rounds Slider
- **Range:** 1-5
- **Default:** 3
- **Visual:** Show number + slider

#### Target Audience (Dropdown)
- **Options:** Client, Partner, Investor, General
- **Default:** General

#### Tone Selector (Button Group)
- **Options:** Calm, Balanced, Aggressive
- **Default:** Balanced
- **Visual:** Toggle buttons, highlighted selection

#### Debate Length (Toggle)
- **Options:** Short, Standard
- **Default:** Standard
- **Visual:** iOS-style toggle switch

---

### Action Buttons

#### Primary CTA (Generate Debate)
- **Style:** Solid blue, white text
- **Size:** Large (48px height)
- **State:** Default, Hover, Disabled, Loading
- **Icon:** Optional sparkle/magic wand

#### Secondary Actions
- **Copy:** Outline button, clipboard icon
- **Share:** Outline button, share icon
- **Save:** Outline button, bookmark icon
- **New Debate:** Outline button, plus icon

---

## Interaction Patterns

### 1. Form Submission
- User fills form → clicks "Generate Debate"
- Form validates inputs
- Show loading state
- On success: Transition to results view
- On error: Show inline error message

### 2. Viewing Results
- Scroll through debate turns
- Turns auto-scroll into view
- Summary sticky at bottom (or scroll to reveal)

### 3. Copy Suggested Line
- Click copy button
- Show success toast ("Copied!")
- Button changes to checkmark temporarily

### 4. Regenerate Summary
- Advanced option (accordion/modal)
- Change audience or tone
- Keep same debate turns
- Update only summary section

---

## Responsive Design

### Desktop (>1024px)
- Two-column layout: Form on left, instructions on right
- Full-width transcript
- Sticky summary section

### Tablet (768px - 1024px)
- Single column
- Full-width form and results
- Collapsible sections

### Mobile (<768px)
- Stack all elements
- Simplified form (one input per row)
- Scrollable debate turns
- Fixed "New Debate" button at bottom

---

## Animations & Transitions

### Loading Animation
- Fade in/out transitions (300ms)
- Spinner rotation
- Optional: Progress bar or step indicator

### Debate Turn Reveal
- Stagger animation: Each turn fades in sequentially
- Delay: 150ms between turns
- Smooth scroll to new content

### Summary Reveal
- Slide up from bottom
- Confetti/celebration animation (subtle)
- Winner badge bounces in

### Button Interactions
- Hover: Scale 1.02, shadow increase
- Click: Scale 0.98
- Ripple effect on material-style buttons

---

## Accessibility Requirements

### Keyboard Navigation
- Tab order follows visual flow
- Focus indicators on all interactive elements
- Enter/Space activates buttons
- Escape closes modals

### Screen Readers
- Proper ARIA labels on all inputs
- Live region announcements for:
  - Debate generation started
  - Debate completed
  - Errors
- Alt text for all icons

### Color Contrast
- Text: Minimum 4.5:1 ratio
- Interactive elements: Minimum 3:1 ratio
- Don't rely solely on color for information

---

## Error States

### Validation Errors
- Inline, below input
- Red text with icon
- Specific message (e.g., "Topic is required")

### API Errors
- Toast notification or modal
- Friendly message + option to retry
- Contact support link for persistent issues

### Empty States
- First-time user: Welcoming message + instructions
- No debate history: Prompt to create first debate
- Illustrations/graphics to soften empty feel

---

## Micro-Interactions

1. **Form auto-save:** Draft saved to localStorage
2. **Smart defaults:** Remember user's last settings
3. **Hover tooltips:** Explain advanced options
4. **Smooth scrolling:** Navigate between sections
5. **Copy feedback:** Visual confirmation on copy actions

---

## Figma Design Checklist

When creating designs in Figma:

- [ ] Create component library for reusable elements
- [ ] Define color variables matching specification
- [ ] Set up text styles for all typography scales
- [ ] Design all button states (default, hover, active, disabled)
- [ ] Create mobile, tablet, desktop variants
- [ ] Include loading states and animations
- [ ] Design error states for all inputs
- [ ] Add auto-layout for responsive components
- [ ] Export assets (icons, logos) at 1x, 2x, 3x
- [ ] Create interactive prototype for key flows
- [ ] Document component usage in Figma notes

---

## Design Assets Needed

### Icons
- Advocate icon (thumbs up or checkmark)
- Skeptic icon (thumbs down or X)
- Judge/trophy icon
- Copy icon
- Share icon
- Save/bookmark icon
- Loading spinner
- Success checkmark
- Error icon

### Illustrations (Optional)
- Empty state illustration
- Error state illustration
- Success/completion celebration graphic

---

## Branding Integration

This UI should align with QuillConnect's brand guidelines:

- Use QuillConnect logo in header
- Match existing color scheme (or complement it)
- Consistent typography with parent application
- Shared component library (if available)
- Maintain QuillConnect's tone of voice in copy

---

## User Flows

### Flow 1: First-Time User
1. Land on Debate Arena page
2. Read hero section copy
3. Fill in debate topic (with placeholder example)
4. Adjust settings (or use defaults)
5. Click "Generate Debate"
6. View loading state
7. Scroll through debate turns
8. Read summary and copy suggested line
9. Create new debate or exit

### Flow 2: Returning User
1. Land on page (may show history)
2. Quick-create with saved settings
3. Generate debate
4. View results
5. Regenerate summary with different audience

### Flow 3: Error Recovery
1. Fill form and submit
2. API error occurs
3. See error message with retry option
4. Click retry
5. Successfully generate debate

---

## Content Guidelines

### Tone of Voice
- **Helpful:** Guide users through the process
- **Confident:** Trust the AI's analysis
- **Encouraging:** Motivate exploration
- **Professional:** Suitable for business context

### Microcopy Examples
- **CTA Button:** "Generate Debate" (not "Submit")
- **Loading:** "AI is debating your scenario..." (not "Loading...")
- **Success:** "Debate complete! Here's what we found..." (not just results)
- **Error:** "Oops! Something went wrong. Let's try again." (friendly, actionable)

---

## Future Enhancements (Post-MVP)

- Dark mode toggle
- Debate history sidebar
- Export to PDF
- Social sharing with preview cards
- Compare debates side-by-side
- Real-time debate streaming (progressive reveal)
- User annotations/notes on debates
- Debate templates library

---

**Document Status:** Design Specification Complete
**Last Updated:** 2025-11-12
**Designer:** [To be assigned]
**Review Status:** Ready for Figma mockups
