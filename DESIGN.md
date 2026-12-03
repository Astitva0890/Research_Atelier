---
name: ResearchOS Evidence Field Atlas
description: A source-first research workspace for exploring literature and evidence.
colors:
  ultramarine: "#304FD0"
  indigo: "#4A48D4"
  ink: "#16213C"
  slate: "#596783"
  paper: "#F4F6FB"
  white: "#FFFFFF"
  line: "#D9DFEB"
  signal: "#BB5C35"
typography:
  display:
    fontFamily: "Newsreader, Georgia, serif"
    fontSize: "clamp(46px, 5vw, 67px)"
    fontWeight: "500"
    lineHeight: "0.99"
    letterSpacing: "-0.045em"
  title:
    fontFamily: "Newsreader, Georgia, serif"
    fontSize: "26px"
    fontWeight: "500"
  body:
    fontFamily: "IBM Plex Sans, Arial, sans-serif"
    fontSize: "14px"
    fontWeight: "400"
    lineHeight: "1.65"
  label:
    fontFamily: "IBM Plex Mono, monospace"
    fontSize: "12px"
    fontWeight: "500"
rounded:
  sm: "2px"
  md: "3px"
spacing:
  xs: "5px"
  sm: "9px"
  md: "16px"
  lg: "24px"
  xl: "32px"
components:
  button-primary:
    background: "{colors.ultramarine}"
    color: "{colors.white}"
    rounded: "{rounded.md}"
  evidence-card:
    background: "{colors.white}"
    color: "{colors.ink}"
    rounded: "{rounded.sm}"
  evidence-marker:
    background: "{colors.white}"
    color: "{colors.ultramarine}"
    rounded: "{rounded.sm}"
---

# Design System: ResearchOS Evidence Field Atlas

## Overview

**Creative North Star: "Evidence Field Atlas"**

ResearchOS gives an unfamiliar research topic a readable point of entry. The Atlas is a working index, not a map of implied relationships: the year strip points to a small register of actual returned papers, and each record keeps its source metadata close to its abstract. A medium constellation illustration gives the workspace a recognizable signature while declaring itself illustrative.

The interface takes its visual cues from research journals, annotated bibliographies, and the precise labeling of scientific figures. Cool paper surfaces hold the reading; ultramarine marks navigation, actions, and index references. Newsreader gives topic-scale headings a literary register, IBM Plex Sans carries the interface and evidence, and IBM Plex Mono marks compact coordinates and labels. Controls retain conventional browser behavior and familiar forms.

**Key Characteristics:**
- A compact index that points to records without inventing paper relationships.
- Ultramarine navigation and evidence markers over cool, high-contrast reading surfaces.
- A medium, clearly illustrative constellation beside the topic-entry form.
- One traceable evidence card per returned paper, with categories kept as metadata.

## Colors

The palette pairs a committed blue identity with cool, low-chroma paper and slate neutrals; a restrained rust signal marks errors or caution.

### Primary
- **Atlas Ultramarine** (#304FD0): Topic actions, active navigation, evidence-register emphasis, and paper-index markers.
- **Field Indigo** (#4A48D4): A secondary blue-violet accent within illustrative details; it does not encode research relationships.

### Secondary
- **Caution Rust** (#BB5C35): Error and caution states, always paired with explicit text.

### Neutral
- **Atlas Ink** (#16213C): Main headings and high-priority text.
- **Slate Annotation** (#596783): Supporting text and record detail.
- **Cool Paper** (#F4F6FB): Page background and quiet index surfaces.
- **Reading White** (#FFFFFF): Paper cards, form fields, and chat surfaces.
- **Rule Line** (#D9DFEB): Structural borders and separators.

**The Evidence Color Rule.** Ultramarine means navigation or an available action. It never means that two papers cite, overlap, or share a method.

## Typography

Newsreader supplies the display voice for topic and review headings. IBM Plex Sans is the reading and interface face. IBM Plex Mono is reserved for short coordinates, years, and taxonomy labels. Keep evidence prose comfortably readable and let metadata remain subordinate without shrinking functional labels below 11px.

**The Record Voice Rule.** Paper titles and abstracts read as literature; controls and metadata read as a precise research instrument.

## Layout

The first workspace pairs topic entry on the left with the medium constellation illustration on the right. The evidence and source scope note follows immediately. Chat and Literature Review remain separate, named destinations in primary navigation. Review output places the compact year index directly above a single-column evidence register, followed by the structured synthesis and topic-search repositories.

The register is primary. One or two returned papers still produce a finished, occupied year index; shared publication years group multiple paper markers in one station. Missing dates are grouped under “Date unavailable.” Multiple arXiv categories wrap as tags on their one paper card. No empty years or unreturned records are drawn. On small screens, the topic form and illustration stack, navigation remains available in a second row, and the results index and paper register become a simple readable list.

**The One Record Rule.** Each returned paper appears once in the register. Index markers point to that record; they do not connect records to one another.

## Elevation & Depth

The interface is mostly flat. Thin rules, a restrained top accent, and modest card separation establish structure. Reserve shadows for the topic-entry surface and the illustrative cards; avoid floating panels, blur, glass effects, and ornamental gradients. Dark mode uses the same surfaces and hierarchy with indigo-night grounds and accessible light text.

## Shapes

Forms and records use crisp, lightly softened corners (2–3px). Borders are explicit and functional. Avoid pill-heavy UI except where a compact category tag needs its familiar label shape; avoid oversized rounded dashboard tiles.

## Components

- **Primary action:** Ultramarine fill, white label, compact rectangular shape, visible keyboard focus.
- **Topic field:** Clearly labeled, generous multiline input with a strong focus outline and a persistent submit control.
- **Primary navigation:** Text links for Atlas, Chat, and Literature Review, with an explicit active destination and mobile horizontal access.
- **Evidence card:** One card per paper, with citation ID, source link, abstract, authors/date, and wrapping arXiv category labels.
- **Field index:** Occupied publication-year groups with labeled paper-ID links into the evidence register. No edges between papers.
- **Illustrative constellation:** Retained at medium size beside topic entry. The visible and accessible labels state that it is not live research data or a paper-relationship diagram.
- **Chat:** Familiar message history, question composer, send control, prompt examples, and retry states.
- **Structured review:** Readable Markdown, traceable source links, topic-search repositories, partial-source notices, and Markdown download.

## Do's and Don'ts

### Do
- Keep the paper register the clearest way to inspect returned evidence.
- Label arXiv categories, publication dates, source records, and topic-search repositories as the distinct data they are.
- Keep the Atlas useful with one returned paper, overlapping publication years, absent dates, and multiple categories.
- Keep Chat and Literature Review directly reachable with familiar links and controls.
- Preserve light and dark themes, keyboard focus, safe source links, retry behavior, and Markdown download.

### Don't
- Draw citation edges, topic-overlap links, or shared-method links unless the backend supplies that typed evidence.
- Make the illustration look like a live visualization or an actual paper graph.
- Duplicate papers to represent multiple categories or years.
- Replace the register with an empty map, a dashboard grid, or a decorative graph.
- Add glass panels, excessive gradients, or motion that competes with evidence reading.
