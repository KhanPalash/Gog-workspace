# Google Workspace AI Controller - UI/UX Design Plan

## Design System Overview

### Visual Identity
- **Style:** Micro-interactions with Glassmorphism accents
- **Mood:** Professional, Modern, Trustworthy, Intelligent
- **Target:** Productivity-focused users who need AI-powered workspace automation

### Color Palette

#### Light Mode
| Role | Hex | Usage |
|------|-----|-------|
| Primary | `#1E3A5F` | Main brand color, primary buttons, active states |
| Secondary | `#2563EB` | Links, secondary actions, highlights |
| Accent/CTA | `#059669` | Success states, primary CTAs, confirmations |
| Background | `#F8FAFC` | Main background, cards |
| Foreground | `#0F172A` | Primary text, headings |
| Muted | `#F1F3F5` | Secondary backgrounds, disabled states |
| Border | `#E4E7EB` | Dividers, input borders |
| Destructive | `#DC2626` | Errors, delete actions |

#### Dark Mode
| Role | Hex | Usage |
|------|-----|-------|
| Primary | `#3B82F6` | Main brand color (lighter for dark) |
| Secondary | `#60A5FA` | Links, secondary actions |
| Accent/CTA | `#10B981` | Success states, CTAs |
| Background | `#0F172A` | Main background |
| Foreground | `#F8FAFC` | Primary text |
| Muted | `#1E293B` | Secondary backgrounds |
| Border | `#334155` | Dividers, borders |
| Destructive | `#EF4444` | Errors, delete actions |

### Typography
- **Font Family:** Plus Jakarta Sans (300, 400, 500, 600, 700)
- **Base Size:** 16px
- **Scale:** 12px, 14px, 16px, 18px, 20px, 24px, 32px, 48px
- **Line Height:** 1.5 (body), 1.2 (headings)

```css
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');
```

### Spacing System (8px base)
- `xs`: 4px
- `sm`: 8px
- `md`: 16px
- `lg`: 24px
- `xl`: 32px
- `2xl`: 48px
- `3xl`: 64px

### Border Radius
- `sm`: 4px (inputs, small buttons)
- `md`: 8px (cards, buttons)
- `lg`: 12px (modals, large cards)
- `xl`: 16px (hero sections)
- `full`: 9999px (pills, avatars)

### Shadows (Glassmorphism)
```css
/* Light Mode */
--shadow-sm: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
--shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
--shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
--shadow-glass: 0 8px 32px 0 rgba(31, 38, 135, 0.15);

/* Dark Mode */
--shadow-sm-dark: 0 1px 2px 0 rgba(0, 0, 0, 0.3);
--shadow-md-dark: 0 4px 6px -1px rgba(0, 0, 0, 0.4);
--shadow-lg-dark: 0 10px 15px -3px rgba(0, 0, 0, 0.5);
--shadow-glass-dark: 0 8px 32px 0 rgba(0, 0, 0, 0.4);
```

### Glassmorphism Effects
```css
.glass-card {
  background: rgba(255, 255, 255, 0.7);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.18);
}

.glass-card-dark {
  background: rgba(15, 23, 42, 0.7);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.1);
}
```

---

## Page Layouts

### 1. Homepage (`/`) - Split View Dashboard

#### Layout Structure
```
┌─────────────────────────────────────────────────────┐
│  Header (Fixed)                                     │
│  [Logo] [Settings] [Theme Toggle] [Google Account] │
├──────────────────┬──────────────────────────────────┤
│                  │                                  │
│   Chat Panel     │    Activity Log Panel           │
│   (50% width)    │    (50% width)                  │
│                  │                                  │
│  ┌────────────┐  │  ┌──────────────────────────┐  │
│  │            │  │  │ Tool Execution Timeline  │  │
│  │  Messages  │  │  │                          │  │
│  │            │  │  │ ▶ [AI Intent]            │  │
│  │            │  │  │ ▶ [API Request]          │  │
│  │            │  │  │ ▶ [Response]             │  │
│  │            │  │  │                          │  │
│  └────────────┘  │  └──────────────────────────┘  │
│                  │                                  │
│  ┌────────────┐  │                                  │
│  │ Input Box  │  │                                  │
│  └────────────┘  │                                  │
└──────────────────┴──────────────────────────────────┘
```

#### Components

**Header**
- Height: 64px
- Glass effect with blur
- Sticky position
- Contains: Logo, Settings icon, Theme toggle, Google account avatar

**Chat Panel (Left)**
- Width: 50% (responsive: 100% on mobile, stacked)
- Padding: 24px
- Components:
  - Message list (scrollable)
  - Input box (fixed bottom)
  - Send button with loading state
  - Typing indicator

**Activity Log Panel (Right)**
- Width: 50% (responsive: hidden on mobile, accessible via tab)
- Padding: 24px
- Real-time log stream
- Color-coded entries:
  - Blue: AI reasoning
  - Purple: Tool calls
  - Green: Success responses
  - Red: Errors
- Auto-scroll to latest
- Collapsible JSON viewers

#### Responsive Behavior
- **Desktop (≥1024px):** Side-by-side split view
- **Tablet (768px-1023px):** Side-by-side with narrower panels
- **Mobile (<768px):** Stacked layout with tab switcher (Chat | Activity)

---

### 2. Settings Page (`/settings`)

#### Layout Structure
```
┌─────────────────────────────────────────────────────┐
│  Header (Fixed)                                     │
├─────────────────────────────────────────────────────┤
│                                                     │
│  Settings Container (max-width: 800px, centered)   │
│                                                     │
│  ┌─────────────────────────────────────────────┐  │
│  │ AI Model Configuration                      │  │
│  │ ┌─────────────────────────────────────────┐ │  │
│  │ │ API Base URL                            │ │  │
│  │ │ [input]                                 │ │  │
│  │ │                                         │ │  │
│  │ │ Model Name                              │ │  │
│  │ │ [input]                                 │ │  │
│  │ │                                         │ │  │
│  │ │ API Key                                 │ │  │
│  │ │ [password input]                        │ │  │
│  │ └─────────────────────────────────────────┘ │  │
│  └─────────────────────────────────────────────┘  │
│                                                     │
│  ┌─────────────────────────────────────────────┐  │
│  │ Google Workspace Credentials                │  │
│  │ ┌─────────────────────────────────────────┐ │  │
│  │ │ Client ID                               │ │  │
│  │ │ [input]                                 │ │  │
│  │ │                                         │ │  │
│  │ │ Client Secret                           │ │  │
│  │ │ [password input]                        │ │  │
│  │ │                                         │ │  │
│  │ │ [Login with Google Button]              │ │  │
│  │ │ Status: ✓ Connected / ✗ Not Connected  │ │  │
│  │ └─────────────────────────────────────────┘ │  │
│  └─────────────────────────────────────────────┘  │
│                                                     │
│  [Save Settings Button]                            │
│                                                     │
└─────────────────────────────────────────────────────┘
```

#### Components

**Section Cards**
- Glass effect background
- 24px padding
- 16px border radius
- Subtle shadow

**Form Inputs**
- Height: 44px (touch-friendly)
- Border: 1px solid border color
- Focus: 2px ring in primary color
- Placeholder text: muted color
- Helper text below inputs

**Buttons**
- Primary: Solid primary color, white text
- Secondary: Outline with primary color
- Height: 44px
- Border radius: 8px
- Hover: Slight scale (1.02) + shadow increase
- Active: Scale (0.98)
- Loading: Spinner + disabled state

---

### 3. Authentication Flow (`/auth`)

#### OAuth Callback Page
- Centered loading spinner
- "Authenticating with Google..." message
- Automatic redirect after token exchange
- Error handling with retry button

---

## Component Library

### 1. Chat Message Component

```typescript
interface ChatMessageProps {
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: Date;
  status?: 'sending' | 'sent' | 'error';
}
```

**Visual Design:**
- User messages: Right-aligned, primary color background
- Assistant messages: Left-aligned, muted background
- System messages: Centered, italic, muted text
- Timestamp: Small text below message
- Avatar: 32px circle (user: initials, assistant: AI icon)
- Max width: 80% of container
- Padding: 12px 16px
- Border radius: 12px (with tail on appropriate side)
- Smooth entrance animation (fade + slide)

### 2. Activity Log Entry Component

```typescript
interface ActivityLogEntry {
  id: string;
  type: 'intent' | 'tool_call' | 'api_request' | 'api_response' | 'error';
  timestamp: Date;
  title: string;
  details?: object;
  status?: 'pending' | 'success' | 'error';
}
```

**Visual Design:**
- Icon prefix (color-coded by type)
- Timestamp (small, muted)
- Title (medium weight)
- Expandable details section (JSON viewer)
- Border-left: 3px solid (color by type)
- Padding: 12px
- Hover: Slight background color change
- Smooth expand/collapse animation

### 3. Input Box Component

**Features:**
- Multi-line textarea (auto-expand up to 5 lines)
- Send button (icon: paper plane)
- Character count (optional)
- Keyboard shortcut: Cmd/Ctrl + Enter to send
- Disabled state during processing
- Loading spinner in send button

**Visual Design:**
- Glass effect background
- Border: 1px solid border color
- Focus: Ring effect
- Padding: 12px 16px
- Border radius: 12px
- Send button: Circular, primary color, positioned bottom-right

### 4. Settings Input Component

**Features:**
- Label above input
- Helper text below
- Error state with message
- Password toggle for sensitive fields
- Copy button for API keys

**Visual Design:**
- Label: 14px, medium weight
- Input: 44px height, 12px padding
- Helper text: 12px, muted color
- Error text: 12px, destructive color
- Border: 1px solid (error state: destructive color)

### 5. Button Component

**Variants:**
- Primary: Solid background, white text
- Secondary: Outline, primary text
- Ghost: No border, primary text on hover
- Destructive: Red background, white text

**States:**
- Default
- Hover: Scale 1.02, shadow increase
- Active: Scale 0.98
- Disabled: Opacity 0.5, cursor not-allowed
- Loading: Spinner, disabled

**Sizes:**
- Small: 36px height, 12px padding
- Medium: 44px height, 16px padding
- Large: 52px height, 20px padding

---

## Animations & Micro-interactions

### Timing
- Fast: 150ms (hover, focus)
- Medium: 250ms (expand/collapse, modal)
- Slow: 400ms (page transitions)

### Easing
- `ease-out`: Entering elements
- `ease-in`: Exiting elements
- `ease-in-out`: State changes

### Key Animations

**Message Entrance**
```css
@keyframes messageSlideIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
```

**Activity Log Entry**
```css
@keyframes logEntryFadeIn {
  from {
    opacity: 0;
    transform: translateX(-10px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}
```

**Button Hover**
```css
.button:hover {
  transform: scale(1.02);
  box-shadow: var(--shadow-md);
  transition: all 150ms ease-out;
}
```

**Loading Spinner**
```css
@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}
```

---

## Accessibility Checklist

- [ ] Color contrast ≥4.5:1 for text
- [ ] Focus states visible (2px ring)
- [ ] Keyboard navigation support
- [ ] ARIA labels for icon-only buttons
- [ ] Alt text for images
- [ ] Form labels with `for` attribute
- [ ] Skip to main content link
- [ ] Reduced motion support (`prefers-reduced-motion`)
- [ ] Screen reader announcements for dynamic content
- [ ] Semantic HTML (header, main, nav, section)

---

## Performance Optimization

- [ ] Lazy load Activity Log entries (virtualized list)
- [ ] Debounce input (300ms)
- [ ] WebSocket for real-time updates (not polling)
- [ ] Code splitting by route
- [ ] Image optimization (WebP)
- [ ] Font preloading
- [ ] CSS-in-JS with critical CSS extraction
- [ ] Service worker for offline support

---

## Tech Stack Implementation

### Frontend (Next.js 14+)
- **Framework:** Next.js with App Router
- **Styling:** Tailwind CSS + CSS Modules for glassmorphism
- **UI Components:** Radix UI (headless) + custom styling
- **Icons:** Lucide React
- **State Management:** Zustand (lightweight)
- **Real-time:** WebSocket (Socket.io-client)
- **Forms:** React Hook Form + Zod validation
- **Animations:** Framer Motion

### Backend (Python FastAPI)
- **Framework:** FastAPI
- **WebSocket:** FastAPI WebSocket support
- **Database:** SQLite with SQLAlchemy
- **Google APIs:** google-api-python-client
- **AI Integration:** OpenAI SDK (compatible with any OpenAI-format API)

---

## File Structure

```
google-workspace/
├── client/
│   ├── src/
│   │   ├── app/
│   │   │   ├── page.tsx              # Homepage (split view)
│   │   │   ├── settings/
│   │   │   │   └── page.tsx          # Settings page
│   │   │   ├── auth/
│   │   │   │   └── callback/
│   │   │   │       └── page.tsx      # OAuth callback
│   │   │   ├── layout.tsx            # Root layout
│   │   │   └── globals.css           # Global styles
│   │   ├── components/
│   │   │   ├── chat/
│   │   │   │   ├── ChatPanel.tsx
│   │   │   │   ├── ChatMessage.tsx
│   │   │   │   └── ChatInput.tsx
│   │   │   ├── activity/
│   │   │   │   ├── ActivityPanel.tsx
│   │   │   │   └── ActivityLogEntry.tsx
│   │   │   ├── settings/
│   │   │   │   ├── AIConfigSection.tsx
│   │   │   │   └── GoogleAuthSection.tsx
│   │   │   ├── ui/
│   │   │   │   ├── Button.tsx
│   │   │   │   ├── Input.tsx
│   │   │   │   ├── Card.tsx
│   │   │   │   └── Spinner.tsx
│   │   │   └── Header.tsx
│   │   ├── lib/
│   │   │   ├── api.ts                # API client
│   │   │   ├── websocket.ts          # WebSocket client
│   │   │   └── store.ts              # Zustand store
│   │   └── styles/
│   │       └── glassmorphism.css     # Glass effects
│   ├── public/
│   │   └── logo.svg
│   ├── package.json
│   ├── tailwind.config.js
│   └── tsconfig.json
│
└── server/
    ├── api/
    │   ├── chat.py                   # Chat endpoints
    │   ├── settings.py               # Settings CRUD
    │   └── auth.py                   # OAuth flow
    ├── core/
    │   ├── ai_orchestrator.py        # AI tool calling
    │   └── config.py                 # App config
    ├── google_api/
    │   ├── gmail.py
    │   ├── drive.py
    │   └── calendar.py
    ├── db/
    │   ├── models.py                 # SQLAlchemy models
    │   └── database.py               # DB setup
    ├── main.py
    └── requirements.txt
```

---

## Next Steps

1. **Initialize Projects**
   - Create Next.js app with TypeScript
   - Set up FastAPI project structure
   - Configure Tailwind CSS with custom theme

2. **Build Core Components**
   - Header with theme toggle
   - Chat panel with message list
   - Activity log panel
   - Settings forms

3. **Implement Backend**
   - SQLite database setup
   - OAuth flow
   - AI orchestration layer
   - Google API wrappers

4. **Connect Frontend & Backend**
   - REST API integration
   - WebSocket for real-time logs
   - State management

5. **Polish & Test**
   - Responsive design testing
   - Dark mode verification
   - Accessibility audit
   - Performance optimization
