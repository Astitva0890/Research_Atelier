const $ = (selector) => document.querySelector(selector);
const chatLog = $('#chat-log');
const {normalizeReviewData, removeRepositorySection, reviewToMarkdown} = window.reviewMarkdown;
let revealObserver = null;
let revealDelayIndex = 0;
const observedRevealTargets = new WeakSet();
const CHAT_REQUEST_TIMEOUT_MS = 180000;
let chatRequestEpoch = 0;
const activeChatControllers = new Set();
let threadId = sessionStorage.getItem('research-thread') || crypto.randomUUID();
sessionStorage.setItem('research-thread', threadId);

function syncPrimaryNavigation() {
  const currentLocation = location.hash || '#atlas';
  document.querySelectorAll('.topbar nav a').forEach((link) => {
    if (link.getAttribute('href') === currentLocation) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  });
}

syncPrimaryNavigation();
window.addEventListener('hashchange', syncPrimaryNavigation);

const themeToggle = $('#theme-toggle');
const themeColorMeta = $('meta[name="theme-color"]');
const colorSchemePreference = window.matchMedia?.('(prefers-color-scheme: dark)');
let hasExplicitTheme = false;
try {
  const savedTheme = localStorage.getItem('research-theme');
  hasExplicitTheme = savedTheme === 'dark' || savedTheme === 'light';
} catch {
  // Theme switching still works for this page when storage is unavailable.
}

function setTheme(theme, persist = false) {
  const isDark = theme === 'dark';
  document.documentElement.dataset.theme = isDark ? 'dark' : 'light';
  themeToggle?.setAttribute('aria-checked', String(isDark));
  if (themeColorMeta) themeColorMeta.content = isDark ? '#171B2C' : '#F4F6FB';
  if (persist) {
    hasExplicitTheme = true;
    try {
      localStorage.setItem('research-theme', isDark ? 'dark' : 'light');
    } catch {
      // Keep the selected theme for this page even when persistence is blocked.
    }
  }
}

setTheme(document.documentElement.dataset.theme === 'dark' ? 'dark' : 'light');
themeToggle?.addEventListener('click', () => {
  setTheme(document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark', true);
});
colorSchemePreference?.addEventListener?.('change', (event) => {
  if (!hasExplicitTheme) setTheme(event.matches ? 'dark' : 'light');
});

function observeRevealTargets(root) {
  if (!revealObserver || !root) return;
  const targets = [];
  if (root.matches?.('[data-reveal]')) targets.push(root);
  targets.push(...root.querySelectorAll('[data-reveal]'));
  targets.forEach((target) => {
    if (observedRevealTargets.has(target)) return;
    observedRevealTargets.add(target);
    target.style.setProperty('--reveal-delay', `${(revealDelayIndex % 4) * 65}ms`);
    revealDelayIndex += 1;
    try {
      revealObserver.observe(target);
    } catch {
      target.classList.add('is-visible');
    }
  });
}

const CHAT_MARKDOWN_TAGS = new Set([
  'A', 'BLOCKQUOTE', 'BR', 'CODE', 'DEL', 'EM', 'H1', 'H2', 'H3', 'H4', 'H5', 'H6',
  'HR', 'I', 'LI', 'OL', 'P', 'PRE', 'S', 'STRONG', 'TABLE', 'TBODY', 'TD', 'TH',
  'THEAD', 'TR', 'UL'
]);
const CHAT_MARKDOWN_DROP_TAGS = new Set(['EMBED', 'FORM', 'IFRAME', 'MATH', 'OBJECT', 'SCRIPT', 'STYLE', 'SVG', 'TEMPLATE']);

function appendSanitizedMarkdownNode(parent, sourceNode) {
  if (sourceNode.nodeType === 3) {
    parent.append(document.createTextNode(sourceNode.nodeValue || ''));
    return;
  }
  if (sourceNode.nodeType !== 1) return;
  const tag = sourceNode.tagName.toUpperCase();
  if (CHAT_MARKDOWN_DROP_TAGS.has(tag)) return;
  if (!CHAT_MARKDOWN_TAGS.has(tag)) {
    [...sourceNode.childNodes].forEach((child) => appendSanitizedMarkdownNode(parent, child));
    return;
  }

  const safeNode = document.createElement(tag.toLowerCase());
  if (tag === 'A') {
    const href = safeExternalUrl(sourceNode.getAttribute('href'));
    if (href) {
      safeNode.setAttribute('href', href);
      safeNode.setAttribute('target', '_blank');
      safeNode.setAttribute('rel', 'noopener noreferrer');
    }
  }
  [...sourceNode.childNodes].forEach((child) => appendSanitizedMarkdownNode(safeNode, child));
  parent.append(safeNode);
}

function renderChatMarkdown(container, markdown) {
  try {
    const parseMarkdown = window.marked?.parse;
    if (typeof parseMarkdown !== 'function' || typeof DOMParser !== 'function') return false;
    const parsed = new DOMParser().parseFromString(parseMarkdown(markdown), 'text/html');
    const fragment = document.createDocumentFragment();
    [...parsed.body.childNodes].forEach((child) => appendSanitizedMarkdownNode(fragment, child));
    container.replaceChildren(fragment);
    return true;
  } catch {
    return false;
  }
}

function addMessage(text, role, meta = '') {
  const node = document.createElement('div');
  node.className = `message ${role}`;
  const content = document.createElement('div');
  content.className = 'message-content';
  if (!role.startsWith('assistant') || !renderChatMarkdown(content, text)) content.textContent = text;
  node.append(content);
  if (meta) {
    const detail = document.createElement('small');
    detail.className = 'message-meta';
    detail.textContent = meta;
    node.append(detail);
  }
  chatLog.append(node);
  chatLog.scrollTop = chatLog.scrollHeight;
  return node;
}

function addRetryNotice(text, retry, sources = []) {
  const node = document.createElement('div');
  node.className = 'message error';
  const content = document.createElement('div');
  content.className = 'message-content';
  content.textContent = text;
  const button = document.createElement('button');
  button.className = 'quiet-button';
  button.type = 'button';
  button.textContent = 'Retry';
  button.addEventListener('click', retry);
  node.append(content);
  const sourceList = document.createElement('ul');
  sourceList.className = 'message-sources';
  sources.forEach((source) => {
    const href = safeExternalUrl(source?.url);
    if (!href || typeof source?.title !== 'string') return;
    const item = document.createElement('li');
    const link = document.createElement('a');
    link.href = href;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    link.textContent = source.title;
    item.append(link);
    sourceList.append(item);
  });
  if (sourceList.children.length) {
    const label = document.createElement('strong');
    label.textContent = 'Sources';
    node.append(label, sourceList);
  }
  node.append(button);
  chatLog.append(node);
  chatLog.scrollTop = chatLog.scrollHeight;
}

async function ask(question, retrying = false) {
  if (chatLog.querySelector('.welcome-card')) chatLog.innerHTML = '';
  if (!retrying) addMessage(question, 'user');
  const loading = document.createElement('div');
  loading.className = 'typing';
  loading.textContent = 'Searching sources and synthesizing…';
  chatLog.append(loading);
  const requestEpoch = chatRequestEpoch;
  const controller = typeof AbortController === 'undefined' ? null : new AbortController();
  if (controller) activeChatControllers.add(controller);
  let timedOut = false;
  let rejectTimeout;
  const timeoutPromise = new Promise((_, reject) => { rejectTimeout = reject; });
  const timeoutId = setTimeout(() => {
    timedOut = true;
    controller?.abort();
    rejectTimeout(new Error('Chat request timed out'));
  }, CHAT_REQUEST_TIMEOUT_MS);
  try {
    const request = fetch('/ask', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({question, thread_id: threadId}),
      ...(controller ? {signal: controller.signal} : {})
    });
    const response = await Promise.race([request, timeoutPromise]);
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || `Request failed (${response.status})`);
    threadId = data.thread_id;
    sessionStorage.setItem('research-thread', threadId);
    if (data.complete === false) {
      addRetryNotice("We couldn't complete this response. Please try again.", (event) => {
        event.currentTarget.closest('.message')?.remove();
        ask(question, true);
      }, Array.isArray(data.sources) ? data.sources : []);
    } else if (typeof data.answer === 'string' && data.answer.trim()) {
      addMessage(data.answer, 'assistant');
    } else {
      addRetryNotice("We couldn't complete this response. Please try again.", (event) => {
        event.currentTarget.closest('.message')?.remove();
        ask(question, true);
      });
    }
  } catch (error) {
    if (requestEpoch === chatRequestEpoch) {
      const detail = timedOut
        ? "We couldn't complete this response. Please try again."
        : error?.name === 'AbortError'
          ? 'This request was cancelled.'
          : "We couldn't complete this response. Please try again.";
      addRetryNotice(detail, (event) => {
        event.currentTarget.closest('.message')?.remove();
        ask(question, true);
      });
    }
  } finally {
    clearTimeout(timeoutId);
    loading.remove();
    if (controller) activeChatControllers.delete(controller);
  }
}

$('#chat-form').addEventListener('submit', async (event) => {
  event.preventDefault();
  const input = $('#chat-input');
  const question = input.value.trim();
  if (!question) return;
  input.value = '';
  await ask(question);
});
$('#chat-input').addEventListener('keydown', (event) => {
  if (event.key === 'Enter' && !event.shiftKey) {
    event.preventDefault();
    $('#chat-form').requestSubmit();
  }
});
document.querySelectorAll('.prompt-chip').forEach((button) => button.addEventListener('click', () => {
  $('#chat-input').value = button.dataset.prompt;
  $('#chat-input').focus();
}));
$('#new-chat').addEventListener('click', () => {
  chatRequestEpoch += 1;
  activeChatControllers.forEach((controller) => controller.abort());
  activeChatControllers.clear();
  threadId = crypto.randomUUID();
  sessionStorage.setItem('research-thread', threadId);
  chatLog.innerHTML = '<div class="welcome-card"><div class="sparkle">✳</div><h3>What are you exploring?</h3><p>Ask a research question to get started. I can search the web, find academic papers, and look up GitHub projects.</p></div>';
});

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text) node.textContent = text;
  return node;
}

function displayField(value, fallback) {
  if (typeof value === 'string' && value.trim()) return value.trim();
  if (Array.isArray(value)) {
    const items = value.filter((item) => typeof item === 'string' && item.trim()).map((item) => item.trim());
    if (items.length) return items.join(', ');
  }
  return fallback;
}

function safeExternalUrl(value) {
  if (typeof value !== 'string' || !value.trim()) return '';
  try {
    const parsed = new URL(value, window.location.href);
    return parsed.protocol === 'https:' || parsed.protocol === 'http:' ? parsed.href : '';
  } catch {
    return '';
  }
}

function renderReviewMarkdown(container, review, papers) {
  const source = removeRepositorySection(review);
  if (!source) {
    container.textContent = 'No review text was included in the response. Retrieved paper records are shown above.';
    return;
  }

  const linkedReview = source.replace(/\[(P\d+)\]/g, (citation, id) => {
    const paper = papers.find((item) => item.citation_id === id);
    const url = safeExternalUrl(paper?.url);
    return url ? `[${id}](${url})` : citation;
  });

  try {
    const parseMarkdown = window.marked?.parse;
    const sanitizeHtml = window.DOMPurify?.sanitize;
    if (typeof parseMarkdown !== 'function' || typeof sanitizeHtml !== 'function') {
      container.textContent = linkedReview;
      return;
    }
    // Model output is inserted only after passing through the HTML sanitizer.
    container.innerHTML = sanitizeHtml(parseMarkdown(linkedReview));
  } catch {
    // Keep the report readable if a CDN renderer is unavailable or throws.
    container.textContent = linkedReview;
  }
}

function renderEvidenceIndex(papers) {
  const index = el('section', 'evidence-index');
  index.setAttribute('aria-label', 'Compact publication year index for retrieved papers');
  index.append(el('div', 'evidence-index-label', 'FIELD INDEX'));
  const years = el('div', 'evidence-years');
  const groups = new Map();
  papers.forEach((paper, position) => {
    const match = displayField(paper.published, '').match(/(?:19|20)\d{2}/);
    const year = match ? match[0] : 'Date unavailable';
    if (!groups.has(year)) groups.set(year, []);
    groups.get(year).push({paper, position});
  });
  const orderedYears = [...groups.keys()].sort((a, b) => {
    if (a === 'Date unavailable') return 1;
    if (b === 'Date unavailable') return -1;
    return Number(b) - Number(a);
  });
  orderedYears.forEach((year) => {
    const station = el('div', 'evidence-year');
    station.append(el('span', 'evidence-year-label', year));
    const references = el('div', 'evidence-year-papers');
    groups.get(year).forEach(({paper, position}) => {
      const citationId = displayField(paper.citation_id, `P${position + 1}`);
      const link = el('a', 'evidence-marker', citationId);
      link.href = `#evidence-paper-${position + 1}`;
      link.setAttribute('aria-label', `Go to paper ${citationId}: ${displayField(paper.title, 'Title not provided')}`);
      references.append(link);
    });
    station.append(references);
    years.append(station);
  });
  index.append(years);
  index.append(el('p', 'evidence-index-note', 'Year is publication metadata. Markers index the register; they do not indicate relationships between papers.'));
  return index;
}
function renderReview(data, markdown) {
  data = normalizeReviewData(data);
  const results = $('#review-results');
  results.innerHTML = '';
  results.hidden = false;
  const header = el('div', 'results-head');
  header.dataset.reveal = '';
  header.append(el('h3', '', `Review: ${data.topic}`));
  const download = el('button', 'download-button', '↓ Download Markdown');
  download.type = 'button';
  download.addEventListener('click', () => {
    const blob = new Blob([markdown], {type: 'text/markdown;charset=utf-8'});
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    const topicSlug = (data.topic || 'research').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 60);
    const downloadedAt = new Date().toISOString().replace(/[:.]/g, '-');
    link.download = `literature-review-${topicSlug || 'research'}-${downloadedAt}.md`;
    link.click();
    URL.revokeObjectURL(url);
  });
  header.append(download);
  results.append(header);
  observeRevealTargets(header);
  const papersTitle = el('h4', '', `Evidence register · ${data.papers.length} paper${data.papers.length === 1 ? '' : 's'}`);
  papersTitle.dataset.reveal = '';
  results.append(papersTitle);
  observeRevealTargets(papersTitle);
  if (data.papers.length) results.append(renderEvidenceIndex(data.papers));
  const grid = el('div', 'paper-grid');
  results.append(grid);
  observeRevealTargets(grid);
  data.papers.forEach((paper, index) => {
    const card = el('article', 'paper-card');
    card.id = `evidence-paper-${index + 1}`;
    card.tabIndex = -1;
    card.dataset.reveal = '';
    const citationId = displayField(paper.citation_id, `P${index + 1}`);
    const title = displayField(paper.title, 'Title not provided');
    const link = el('a', '', `[${citationId}] ${title}`);
    const sourceUrl = safeExternalUrl(paper.url);
    if (sourceUrl) {
      link.href = sourceUrl;
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
    }
    card.append(link);
    card.append(el('p', '', displayField(paper.abstract, 'No abstract available.')));
    card.append(el('small', '', `${displayField(paper.authors, 'Authors not listed')} · ${displayField(paper.published, 'Date not listed')}`));
    const categoryValues = Array.isArray(paper.categories)
      ? paper.categories.filter((category) => typeof category === 'string' && category.trim())
      : displayField(paper.categories, '').split(',').map((category) => category.trim()).filter(Boolean);
    if (categoryValues.length) {
      const categoryList = el('ul', 'paper-categories');
      categoryList.setAttribute('aria-label', 'arXiv categories');
      categoryValues.forEach((category) => categoryList.append(el('li', 'paper-category', category)));
      card.append(categoryList);
    } else {
      card.append(el('small', 'paper-category-fallback', 'Categories not listed'));
    }
    grid.append(card);
    observeRevealTargets(card);
  });
  if (!data.papers.length) grid.append(el('p', 'error-notes', 'No usable arXiv papers were found. Try a broader or reworded topic.'));
  if (data.review) {
    const structuredTitle = el('h4', '', 'Structured review');
    structuredTitle.dataset.reveal = '';
    results.append(structuredTitle);
    const reviewContent = el('div', 'review-markdown');
    reviewContent.dataset.reveal = '';
    renderReviewMarkdown(reviewContent, data.review, data.papers);
    results.append(reviewContent);
    observeRevealTargets(structuredTitle);
    observeRevealTargets(reviewContent);
  } else {
    const missingReview = el('div', 'review-markdown', 'No review text was returned. Retrieved paper records are shown above.');
    missingReview.dataset.reveal = '';
    results.append(el('h4', '', 'Structured review'));
    results.append(missingReview);
    observeRevealTargets(missingReview);
  }
  const repositoriesTitle = el('h4', '', `GitHub repositories matching this topic (${data.repositories.length})`);
  repositoriesTitle.dataset.reveal = '';
  results.append(repositoriesTitle);
  observeRevealTargets(repositoriesTitle);
  results.append(el('p', 'error-notes', 'Topic-search results; no direct relationship to a listed paper is established.'));
  const repoList = el('div', 'repo-list');
  repoList.dataset.reveal = '';
  data.repositories.forEach((repo) => {
    const row = document.createElement('div');
    const repoName = displayField(repo.name, 'Unnamed repository');
    const link = el('a', '', repoName);
    const repoUrl = safeExternalUrl(repo.url);
    if (repoUrl) {
      link.href = repoUrl;
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
      row.append(link);
    } else {
      row.append(document.createTextNode(repoName));
    }
    row.append(document.createTextNode(` — ${displayField(repo.description, 'No description')} · ${repo.stars ?? 'Stars unavailable'} stars`));
    repoList.append(row);
  });
  if (!data.repositories.length) repoList.textContent = 'No matching repositories were returned.';
  results.append(repoList);
  observeRevealTargets(repoList);
  const notices = Object.values(data.errors || {}).some(Boolean);
  if (notices) {
    const notice = el('p', 'error-notes', 'Some sources were unavailable.');
    notice.dataset.reveal = '';
    results.append(notice);
  }
  observeRevealTargets(results);
}

$('#review-form').addEventListener('submit', async (event) => {
  event.preventDefault();
  const topic = $('#topic-input').value.trim();
  const status = $('#review-status');
  const button = event.currentTarget.querySelector('button[type="submit"]');
  button.disabled = true;
  status.textContent = 'Searching arXiv and GitHub, then drafting the review…';
  try {
    const response = await fetch('/literature-review', {
      method: 'POST', cache: 'no-store',
      headers: {'Content-Type': 'application/json'}, body: JSON.stringify({topic})
    });
    const responseData = await response.json();
    if (!response.ok) throw new Error(responseData?.detail || `Request failed (${response.status})`);
    const data = normalizeReviewData(responseData);
    const markdownForResponse = reviewToMarkdown(data);
    renderReview(data, markdownForResponse);
    if (data.complete === false) {
      setReviewRetryStatus(status, "We couldn't complete the literature review. Retrieved sources are available below.");
    } else status.textContent = data.errors?.synthesis
      ? "We couldn't complete the literature review. Please try again."
      : data.papers.length
      ? `Review ready · ${data.papers.length} paper(s) retrieved.`
      : data.errors?.arxiv
        ? 'Could not retrieve usable arXiv papers. Retry later, or try a broader or reworded topic.'
        : 'No usable arXiv papers found. Try a broader or reworded topic.';
    $('#review-results').scrollIntoView({behavior: 'smooth', block: 'start'});
  } catch (error) {
    setReviewRetryStatus(status, "We couldn't complete the literature review. Please try again.");
  } finally {
    button.disabled = false;
  }
});

function setReviewRetryStatus(status, message) {
  status.replaceChildren(document.createTextNode(`${message} `));
  const button = document.createElement('button');
  button.className = 'quiet-button';
  button.type = 'button';
  button.textContent = 'Retry';
  button.addEventListener('click', () => $('#review-form').requestSubmit());
  status.append(button);
}

(() => {
  const targets = [...document.querySelectorAll('[data-reveal]')];
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!targets.length || reduceMotion || !('IntersectionObserver' in window)) return;

  try {
    revealObserver = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        entry.target.classList.toggle('is-visible', entry.isIntersecting);
      });
    }, {rootMargin: '-3% 0px -8% 0px', threshold: 0.08});
    observeRevealTargets(document);
    // Enable the hidden/revealed styles only after every initial target is observed.
    document.documentElement.classList.add('motion-ready');
    window.addEventListener('pagehide', () => {
      revealObserver?.disconnect();
      revealObserver = null;
      document.documentElement.classList.remove('motion-ready');
    }, {once: true});
  } catch {
    revealObserver = null;
    document.documentElement.classList.remove('motion-ready');
  }
})();
