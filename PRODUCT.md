# ResearchOS Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Primary users are university students, postgraduate students, and early-career researchers. They arrive with an unfamiliar topic and need to discover relevant academic papers, understand a field, compare studies, and build a structured, evidence-backed view of the literature. Secondary users are engineers and developers exploring technical research, implementations, and emerging AI/ML technologies.

## Product Purpose

ResearchOS helps people move from an unfamiliar research topic to an organized understanding of the existing literature. Success means finding relevant sources, seeing what the available evidence says and how studies relate, and continuing with source-grounded follow-up questions.

## Positioning

ResearchOS brings academic paper discovery, web research, GitHub implementations, conversational follow-up, and structured literature synthesis into one research workflow. Source traceability and clear limits on the evidence are part of the product's value.

## Operating Context

Users typically begin with a topic they do not yet understand, inspect a small set of retrieved papers and their abstracts, follow citations or source links, and refine their questions. The browser application offers research chat and a literature-review flow. The review currently retrieves and ranks up to five arXiv records using topic overlap in titles and abstracts, includes related GitHub topic-search results, and can be downloaded as Markdown. Conversation context is retained per browser session.

## Capabilities and Constraints

- The FastAPI `/ask` endpoint serves a LangGraph ReAct agent using Groq-hosted language models and web search, arXiv, and GitHub tools.
- The `/literature-review` endpoint returns retrieved paper records, a structured synthesis, related repositories, status/error information, and citation IDs tied to returned records.
- Literature synthesis is based on retrieved abstracts and metadata, not full-text analysis. The sample is small and search-dependent; candidate gaps and comparisons must be presented with that limit. GitHub results are topic matches unless a direct paper-to-repository relationship is established.
- If synthesis fails validation, retrieved evidence can still be returned without inventing cross-paper comparisons or gaps. The UI also provides retry and Markdown download behavior.
- Preserve existing endpoints, request/response behavior, chat, review generation, source links, paper and repository results, session memory, theme switching, and retry flows during visual work.
- The browser UI is static HTML/CSS/JavaScript served by FastAPI. Streamlit remains a fallback frontend. The backend architecture is Python, FastAPI, LangGraph, and Groq.

## Brand Commitments

The product name is ResearchOS. It should read as a serious, recognizable research product. Prioritize clarity, research credibility, source traceability, information density, and efficient exploration over decorative visuals or generic AI SaaS styling.

## Evidence on Hand

The existing application retrieves real arXiv records and GitHub repository metadata, can search the web through DuckDuckGo, and returns source URLs and citation IDs. The frontend can show chat answers, paper records, a structured review, related repositories, and downloadable Markdown. Do not invent sample studies or imply that illustrative content is live evidence.

## Product Principles

- Keep evidence traceable to the retrieved source.
- Separate reported abstract evidence from model-generated interpretation.
- Make the size and limits of the retrieved sample clear.
- Help users move efficiently from discovery to comparison and follow-up.
