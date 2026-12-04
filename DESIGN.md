---
name: ResearchOS Starfield Archive
description: A source-first research workspace opening across a restrained midnight sky and a fan of illustrative academic papers.
colors:
  ultramarine: "#304FD0"
  indigo: "#4A48D4"
  ink: "#16213C"
  slate: "#596783"
  midnight: "#050A18"
  nebula: "#473B96"
  paper: "#F4F6FB"
  white: "#FFFFFF"
  line: "#D9DFEB"
  signal: "#BB5C35"
typography:
  display:
    fontFamily: "Newsreader, Georgia, serif"
    fontSize: "clamp(48px, 6.2vw, 82px)"
    fontWeight: 500
    lineHeight: 0.98
    letterSpacing: "-0.035em"
  title:
    fontFamily: "Newsreader, Georgia, serif"
    fontSize: "26px"
    fontWeight: 500
  body:
    fontFamily: "IBM Plex Sans, Arial, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.65
  label:
    fontFamily: "IBM Plex Mono, monospace"
    fontSize: "12px"
    fontWeight: 500
rounded:
  sm: "2px"
  md: "4px"
spacing:
  xs: "8px"
  sm: "12px"
  md: "16px"
  lg: "24px"
  xl: "40px"
  section: "64px"
components:
  button-primary:
    backgroundColor: "{colors.ultramarine}"
    textColor: "{colors.white}"
    rounded: "{rounded.md}"
    padding: "11px 14px"
  chat-surface:
    backgroundColor: "{colors.white}"
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
    padding: "20px 24px"
  evidence-card:
    backgroundColor: "{colors.white}"
    textColor: "{colors.ink}"
    rounded: "{rounded.sm}"
---

# Design System: ResearchOS Starfield Archive

## Overview

**Creative North Star: "The Research Archive Opens"**

ResearchOS opens on five illustrative research papers fanning across a quiet midnight starfield. The pages spread wide behind the headline and working chat, like an editorial archive being dealt open. Each is marked as a specimen, not a retrieved source or citation. The same starfield continues behind the Atlas and Literature Review; cool-paper panels keep evidence readable.

The landing scene settles into the Evidence Field Atlas without changing the shared backdrop. Newsreader gives research headings an editorial voice; IBM Plex Sans and IBM Plex Mono keep the interface and metadata precise. Chat, the Atlas, and Literature Review remain recognizable working tools.

**Key Characteristics:**
- A staggered Three.js fan of exactly five oversized academic paper specimens, with varied page layouts and a static poster fallback.
- A sparse, fixed starfield with faint blue-violet nebula continues across the full site.
- A high-contrast working chat surface in the foreground, never obscured by the scene.
- The fan has a brief sequential entrance, responds gently to the pointer, and recedes as the page enters the Atlas.
- One traceable record per returned paper and no unsupported paper relationships.

## Colors

Midnight navy is the shared background. Sparse icy stars and faint indigo haze stay behind the content. Off-white paper and ink typography carry the documents; ultramarine remains a functional accent and never represents an inferred research relationship.

### Primary
- **Atlas Ultramarine** (#304FD0): Primary actions, active navigation, and evidence-index references.
- **Field Indigo** (#4A48D4): Restrained nebula tint and selected interface states.

### Secondary
- **Caution Rust** (#BB5C35): Error and caution states, always paired with explicit text.

### Neutral
- **Atlas Ink** (#16213C): Main headings and high-priority text.
- **Slate Annotation** (#596783): Supporting copy and record metadata.
- **Midnight** (#050A18): Shared background across landing, Atlas, and Literature Review.
- **Cool Paper** (#F4F6FB): Reading surfaces, fields, and evidence panels in light theme.
- **Reading White** (#FFFFFF): Chat surface, fields, and evidence cards.
- **Rule Line** (#D9DFEB): Functional separators and borders.
- **Paper Ivory** (#FBF9F3): Warm, matte document stock in the illustrative landing scene.

**The Evidence Color Rule.** Ultramarine signals navigation or an available action. It never means that papers cite, overlap, or share a method.

## Typography

**Display Font:** Newsreader (with Georgia, serif fallback)

**Body Font:** IBM Plex Sans (with Arial, sans-serif fallback)

**Label/Mono Font:** IBM Plex Mono (with monospace fallback)

Newsreader gives the hero and report titles an editorial character without making evidence prose ornamental. Interface text stays direct and readable; mono is reserved for short identifiers, years, and compact labels.

### Hierarchy
- **Display** (500, 48–82px, 0.98 line-height): Landing headline.
- **Title** (500, 26–48px): Atlas, report, and section headings.
- **Body** (400, 13–15px, 1.65 line-height): Interface text and evidence prose.
- **Label** (500–600, 11–12px): Short identifiers, years, and field labels.

**The Record Voice Rule.** Paper titles and abstracts read as literature; controls and metadata read as a precise research instrument.

## Layout

The page opens with minimal sticky navigation and a compact paper stack. Exactly five cards emerge in sequence and spread into a broad, lightly overlapping arc behind the headline and prominent chat surface. The fan remains decorative. Native scrolling lets it recede as the Atlas enters; the page does not pin visitors through a long sequence. A fixed starfield ties every section together.

The Atlas uses a readable single-column register. Its occupied publication-year index points to one card per returned record. Chat and Literature Review remain directly reachable. On small screens, the scene simplifies, the chat and composer lead, navigation stays horizontally accessible, and the year index becomes a compact list.

**The One Record Rule.** Each returned paper appears once in the register. Index markers point to that record; they do not connect records to one another.

## Elevation & Depth

The Three.js cards supply modest depth through paper thickness, slight perspective, and natural overlap. Specimen layouts carry a clear not-a-source label. Interface panels remain opaque and readable. The sequential entrance runs once; restrained drift and pointer response continue only while the hero is visible. Pause on hidden tabs and use the static fanned poster when WebGL is unavailable or motion is reduced.

## Shapes

Use crisp, lightly softened 2–4px corners for controls, chat, and records. Borders are functional and fully drawn. Paper corners, subtle grain, document rules, figures, equations, and two-column layouts give the fan an editorial archive character; the Atlas retains an orderly register and explicit dividers.

## Components

- **Primary navigation:** Direct links to Atlas, Chat, and Literature Review, with a clear active destination and mobile horizontal access.
- **Research chat:** Large opaque working surface over the starfield and papers; familiar history, question composer, suggested prompts, send action, and retry states.
- **Illustrative paper fan:** A compact opening stack becomes exactly five oversized, varied academic specimen pages. Each is labeled as illustrative and not a source. No citations or live research results are fabricated. Hover lifts one card; the pointer never captures controls or selection.
- **Topic field:** Clearly labeled multiline topic input with a persistent submit action and explicit source scope.
- **Evidence card:** One paper per card with citation ID, source link, abstract, authors/date, and wrapping arXiv category labels.
- **Field index:** Occupied publication-year groups with labeled links into the register. No edges between papers.
- **Structured review:** Readable Markdown, traceable citations, topic-search repositories, partial-source notices, and Markdown download.

## Do's and Don'ts

### Do
- Keep the chat interface in the foreground and fully usable while the fan is visible.
- Begin with a compact stack, play a clear but brief staggered fan entrance, and keep later motion restrained.
- Use a static stack for first paint and a static fanned poster for reduced motion or WebGL failure; cap the pixel ratio and pause rendering offscreen.
- Keep every decorative document visibly labeled as illustrative, never as retrieved evidence.
- Label arXiv categories, publication dates, source records, and topic-search repositories distinctly.
- Keep the Atlas useful with one returned paper, overlapping publication years, absent dates, and multiple categories.
- Preserve light and dark themes, keyboard focus, safe source links, retries, session memory, and Markdown download.

### Don't
- Create a live-looking result visualization, fabricated citations, or implied paper-to-paper relationships.
- Let the fan cover text, controls, selection, or evidence.
- Use a heavy pre-rendered scroll film, high-amplitude idle motion, glass panels, excessive gradients, or decorative animation without a research-archive purpose.
- Replace the paper register with an empty map, dashboard grid, or decorative graph.
