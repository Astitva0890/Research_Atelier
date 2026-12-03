---
version: 1
slug: "static-index-html"
primary_target: "static/index.html"
related_targets: []
---

# ResearchOS Atlas surface

## Scope
Primary surface: the static browser UI rooted at `static/index.html` (Operate mode). Retain the Streamlit fallback and all existing browser capabilities. Do not change backend code, API routes, request/response shapes, or dependencies.

## Audience and job
University students, postgraduate students, and early-career researchers move from an unfamiliar topic to an organized view of retrieved literature. Engineers and developers are a secondary audience. Users need to inspect actual paper records, read source evidence, and reach the generated review and chat.

## Product truth and constraints
Literature review returns up to five arXiv records with title, authors, publication date, categories, abstract, URL, and citation ID. The review uses abstracts and metadata and is a small search-dependent sample. GitHub records are topic-search results. Current responses provide no paper-to-paper citation edges, per-paper topic-overlap scores, or structured shared-method relations. Preserve chat, memory, retries, safe links, review Markdown download, theme switching, and repository results.

## Direction contract
THESIS: ResearchOS is a compact Evidence Field Atlas. The publication-year index points into a unique paper register; it is not a large or empty graph, and no paper relationship is drawn without typed evidence.

OWN-WORLD: A committed cobalt/ultramarine shell frames cool, high-contrast reading surfaces. A medium constellation illustration sits beside topic entry and is labeled as an illustrative workflow, not live data or paper relationships. Distinctive atlas coordinates organize only real returned records; strong typography and crisp evidence cards carry the reading work. Avoid generic dashboard scaffolding, gradients, glass effects, and decorative motion.

STORY: Enter a topic, see the small retrieved sample, open each paper's actual metadata and abstract, then move to its abstract-grounded structured review or related topic-search repositories. Chat remains one clear navigation step away.

FIRST VIEWPORT: Standard top navigation exposes Atlas, Chat, and Literature Review. The Atlas entry pairs the topic form and its source/scope note with the medium constellation illustration. After submission, focus the results: occupied publication-year stations index paper IDs, and a single ranked card per returned record is the primary information surface. The review and repositories remain separately navigable. On mobile, the register leads and the index becomes a compact year list.

FORM: Evidence Field Atlas, user-selected direction and top grounded candidate; seed:62342fc740dfd8a0.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
