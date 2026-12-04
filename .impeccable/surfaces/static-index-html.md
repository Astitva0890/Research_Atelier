---
version: 1
slug: "static-index-html"
primary_target: "static/index.html"
related_targets: []
---

# ResearchOS Atlas surface

## Scope
Primary surface: the static browser UI rooted at `static/index.html`. The opening landing surface is Persuade; the Evidence Field Atlas, Chat, and Literature Review are Operate surfaces. This is the sole application interface; preserve all existing browser capabilities and backend contracts. Do not change backend code, API routes, or request/response shapes. The landing scene uses Three.js r169 as a browser module and keeps a static fallback.

## Audience and job
University students, postgraduate students, and early-career researchers move from an unfamiliar topic to an organized view of retrieved literature. Engineers and developers are a secondary audience. Users need to inspect actual paper records, read source evidence, and reach the generated review and chat.

## Product truth and constraints
Literature review returns up to five arXiv records with title, authors, publication date, categories, abstract, URL, and citation ID. The review uses abstracts and metadata and is a small search-dependent sample. GitHub records are topic-search results. Current responses provide no paper-to-paper citation edges, per-paper topic-overlap scores, or structured shared-method relations. Preserve chat, memory, retries, safe links, review Markdown download, theme switching, and repository results.

## Direction contract
THESIS: Five oversized academic paper specimens open in a wide sequential fan against a restrained midnight starfield. The working chat remains the primary foreground element. Documents are explicitly decorative, not retrieved records or evidence visualizations.

OWN-WORLD: A transparent Three.js scene layers exactly five oversized paper specimens over a fixed midnight starfield with sparse icy stars and faint blue-violet haze. Varied journal headers, titles, author lines, abstracts, columns, diagrams, and figures are generated locally; every page is marked as a specimen and not a source. Cards overlap moderately in a broad symmetric fan, with the center slightly larger and forward. A one-at-a-time staggered entrance settles into restrained drift and pointer response. The static SVG stack is first paint; a transparent fanned SVG appears for reduced motion or WebGL failure. Disable dramatic cast shadows, bright sky planes, heavy scroll films, glass effects, and decorative motion without purpose.

STORY: Ask a research question in the prominent chat, continue with the source links, or enter a topic in the Atlas to retrieve a small paper sample, inspect each record's metadata and abstract, and read its abstract-grounded review or topic-search repositories.

FIRST VIEWPORT: Minimal navigation sits over the continuous starfield. Five large document cards fan behind the headline and prominent opaque chat with history, composer, suggested prompts, and send control. The Atlas and Literature Review retain cool-paper reading panels over the same backdrop. On mobile, keep the chat usable, scale the five-card fan to fit, cap pixel ratio, and render the register and year index as a readable list.

FORM: The Research Archive Opens, selected visual direction. Chat and literature-review requests continue to use the existing `/ask` and `/literature-review` API contracts.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
