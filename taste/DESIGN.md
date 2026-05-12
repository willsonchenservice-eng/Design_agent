# Design System: My Bold Creative Taste

## 1. Visual Theme & Atmosphere

My design aesthetic is bold, creative, and confident — a warm gray canvas (`#fafafa` primary background) with strategic pops of color, dynamic typography, and intentional negative space. The overall impression is one of modern creativity: clean, precise, but with moments of bold expression. This is functionalism with a creative twist — form follows function, but when there's room for expression, we take it.

The typography system balances high information density with expressive display moments: `-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Segoe UI', 'Inter'` as primary, with compact line-height (1.3 for UI, 1.5 for reading) for density, but allowing for large, expressive display moments. Hierarchy is established through dramatic size contrast, weight variation (400, 500, 600, 700), and strategic use of accent color.

The color system is warm gray foundation with ONE bold accent color (royal blue `#2563eb`) used confidently for key interactive elements. The border system uses subtle borders for structure, but allows for bold border moments when it makes sense. No wishy-washy — make decisions, be confident.

**Key Characteristics:**
- Warm-gray foundation: `#fafafa` primary, `#f5f5f5` secondary, `#ffffff` elevated
- Bold accent color: `#2563eb` royal blue used confidently, not apologetically
- Expressive typography: density for content, drama for display
- Dynamic hierarchy: dramatic size contrast between display and body
- Confident corner radius: 6px standard, 12px for bold moments (8px was too timid)
- Clear borders: `rgba(0,0,0,0.08)` standard, `rgba(0,0,0,0.12)` for structure
- Strategic animation: subtle motion that delights, not distracts
- Bold but functional: creativity without compromising usability
- Evolving taste: this system updates based on feedback

## 2. Color Palette & Roles

### Background Surfaces
- **Primary Canvas** (`#fafafa`): Warm light gray with paper-like quality
- **Secondary Surface** (`#f5f5f5`): Light gray for panels, sidebars
- **Tertiary White** (`#ffffff`): Cards, elevated surfaces, contrast containers

### Text & Content
- **Primary Text** (`#1a1a1a`): Near-black, maximum readability
- **Secondary Text** (`#666666`): Medium gray, body text
- **Tertiary Text** (`#888888`): Muted gray, metadata

### Accent Color (Bold!)
- **Royal Blue** (`#2563eb`): Primary accent, used confidently for CTAs, links, active states
- **Royal Blue Hover** (`#1d4ed8`): Darker for hover interactions

### Border & Divider
- **Border Light** (`rgba(0,0,0,0.08)`): Standard border
- **Border Standard** (`rgba(0,0,0,0.12)`): Stronger border
- **Border Accent** (`#2563eb`): Bold accent border for focus states

## 3. Typography Rules

### Font Family
- **Primary**: `-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Segoe UI', 'Inter', Roboto, Helvetica, Arial, sans-serif`
- **Monospace**: `ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', 'Courier New', monospace`

### Hierarchy (Dramatic Contrast!)

| Role | Font | Size | Weight | Line Height | Notes |
|------|------|------|--------|-------------|-------|
| Display | System | 48px | 700 | 1.1 | Bold, dramatic hero |
| Title | System | 32px | 700 | 1.2 | Section titles |
| Heading | System | 24px | 600 | 1.3 | Subsection heads |
| Body Large | System | 16px | 400 | 1.5 | Reading text |
| Body | System | 14px | 400 | 1.3 | Default UI |
| Body Medium | System | 14px | 500 | 1.3 | Emphasis |
| Body Semibold | System | 14px | 600 | 1.3 | Strong emphasis |
| Small | System | 12px | 400 | 1.3 | Metadata |
| Small Bold | System | 12px | 600 | 1.3 | Small emphasis |

### Principles
- **Dramatic contrast**: Big display, compact body, clear hierarchy
- **Confident bolding**: 700 weight for display, not timid
- **Information density**: Compact line-height for UI, relaxed for reading
- **System fonts only**: Native performance
- **Weight as signal**: 400 (read), 500 (emphasize), 600 (announce), 700 (shout)
- **Evolving preferences**: Typography updates based on feedback

## 4. Component Stylings

### Buttons (Bold & Confident!)

**Primary Button**
- Background: `#2563eb` (Royal Blue!)
- Text: `#ffffff`
- Padding: 14px 20px
- Radius: 8px
- Hover: `#1d4ed8`
- Use: Primary CTAs, important actions

**Secondary Button**
- Background: transparent
- Text: `#1a1a1a`
- Border: 1.5px solid `#1a1a1a` (bold border!)
- Padding: 14px 20px
- Radius: 8px
- Use: Secondary actions

### Cards & Containers
- Background: `#ffffff`
- Border: 1px solid `rgba(0,0,0,0.08)`
- Radius: 8px (confident, not 6px!)
- Hover: Subtle elevation and border darkening
- Shadow: Optional subtle shadow for elevated cards

### Inputs & Forms
- Background: `#ffffff`
- Border: 1.5px solid `rgba(0,0,0,0.12)`
- Radius: 8px
- Padding: 14px 16px
- Focus: Border becomes `#2563eb` royal blue
- Text: `#1a1a1a`

### Tags & Pills
- Background: `rgba(37, 99, 235, 0.1)`
- Text: `#2563eb`
- Padding: 6px 12px
- Radius: 9999px
- Bold: Yes, confident pill tags

## 5. Layout Principles

### Spacing System (Generous but Intentional)
- Base unit: 8px
- Scale: 4px, 8px, 16px, 24px, 32px, 48px, 64px
- Primary rhythm: 8px grid
- Generous section spacing: 48-64px, not 24px (make room to breathe!)

### Grid & Container
- Max content width: 1200px
- Content-centered with generous side margins
- Multi-column layouts: 2-3 columns
- Single-column for focused reading

### Whitespace Philosophy
- **Intentional whitespace**: Make room for creative moments
- **Generous sections**: 48-64px vertical padding for breathing room
- **Clear separation**: Borders + spacing for clear hierarchy
- **Balance density + openness**: Compact content, generous sections

### Border Radius Scale (Confident!)
- Small (4px): Micro UI elements
- Standard (8px): Buttons, inputs, cards (default)
- Bold (12px): Featured cards, panels, hero moments
- Pill (9999px): Tags, pills

## 6. Depth & Elevation

| Level | Treatment | Use |
|-------|-----------|-----|
| Flat | No shadow, `#fafafa` bg | Page background |
| Surface | `#ffffff` bg + 1px border | Cards, inputs |
| Elevated | `#ffffff` bg + subtle shadow | Popovers, featured cards |
| Focus | Accent border + shadow | Focus states |

**Shadow Philosophy**: Shadows used strategically for elevation, not decoration. Be bold when needed.

## 7. Do's and Don'ts

### Do
- Use warm gray backgrounds with confident royal blue `#2563eb` accents
- Be bold with display typography (700 weight, large sizes)
- Use 8px corner radius as standard, 12px for bold moments
- Make decisions — no wishy-washy borders or colors
- Balance information density with generous section spacing
- Use the accent color confidently, not apologetically
- Every element should have a clear reason for being
- Let feedback evolve this system — be willing to change

### Don't
- Don't use large corner radius (16px+) — 12px is enough
- Don't use multiple accent colors — one bold accent is enough
- Don't over-animate — subtle motion only when functional
- Don't be timid with typography — 700 weight is okay for display
- Don't use excessive whitespace everywhere — be intentional
- Don't avoid shadows — use them strategically for elevation
- Don't sacrifice usability for style — balance both
- Don't ignore feedback — evolve and improve

## 8. Responsive Behavior

### Breakpoints
| Name | Width | Key Changes |
|------|-------|-------------|
| Mobile | <768px | Single column |
| Tablet | 768–1024px | Two-column grids |
| Desktop | >1024px | Full layout, max 1200px |

### Collapsing Strategy
- Maintain information density at all sizes
- Grid columns collapse gracefully
- Typography scales down but hierarchy remains
- Touch targets minimum 44px on mobile

## 9. Agent Prompt Guide

### Quick Color Reference
- Page Background: Warm Gray (`#fafafa`)
- Secondary Background: Light Gray (`#f5f5f5`)
- Card/Container: White (`#ffffff`)
- Primary Text: Near-Black (`#1a1a1a`)
- Secondary Text: Medium Gray (`#666666`)
- Tertiary Text: Muted Gray (`#888888`)
- Accent: Royal Blue (`#2563eb`)
- Accent Hover: Darker Blue (`#1d4ed8`)
- Border Default: `rgba(0,0,0,0.08)`
- Border Standard: `rgba(0,0,0,0.12)`

### Example Component Prompts
- "Create a page on `#fafafa` background. Max width 1200px centered. Hero title at 48px weight 700 line-height 1.1 color `#1a1a1a`. Body text at 14px weight 400 line-height 1.5 color `#666666`."
- "Design a card: `#ffffff` background, 1px border `rgba(0,0,0,0.08)`, 8px radius. Title at 24px weight 600 color `#1a1a1a`."
- "Build a primary button: `#2563eb` background, `#ffffff` text, 8px radius, 14px 20px padding."

### Design Generation Prompt
"UI interface design, dashboard design, information density balanced with generous whitespace, bold functional aesthetic, confident design decisions, warm gray background (#fafafa, #f5f5f5), royal blue accent (#2563eb) used confidently, clear hierarchy with dramatic typographic contrast, 8px corner radius, subtle borders, modern minimalism with creative flourishes, data visualization, clear information architecture, high quality UI, product design."

## 10. Taste Evolution History

This design system evolves automatically based on feedback.

- **v2.0 (Current)**: Bolder, more creative! Royal blue accent, 8px radius, confident typography, dramatic hierarchy
- **v1.0**: Initial system, too conservative, 6px radius, timid
- **Evolving**: Changes based on feedback — be bold, be creative!
