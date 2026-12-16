// Builds the sidebar, breadcrumbs, pager, copy buttons, and table filters for every page.
// Add a page by adding it to PAGES; the order here is the reading order.
const PROJECT = "tract-plotter";
const VERSION = "v0.1.0";
const REPO_URL = "https://github.com/PennLINC/tract-plotter";
const PAGES = [
  { caption: "Getting started" },
  { file: "index.html", title: "What is tract-plotter?" },
  { file: "getting-started.html", title: "Install and make your first figure" },
  { caption: "User guide" },
  { file: "atlases.html", title: "Atlases and tract names" },
  { file: "colors.html", title: "Colors and colormaps" },
  { file: "command-line.html", title: "Make figures with render-tracts" },
  { file: "own-tracts.html", title: "Use your own tract files" },
  { file: "python.html", title: "Write your own Python script" },
  { file: "examples.html", title: "Python examples (quickstart)" },
  { caption: "Reference" },
  { file: "reference.html", title: "Options and parameters" },
  { file: "help.html", title: "Troubleshooting and FAQ" },
  { file: "citing.html", title: "Citing and licenses" },
];

const pages = PAGES.filter((p) => p.file);
const currentFile = document.body.dataset.page || "index.html";
const currentIndex = pages.findIndex((p) => p.file === currentFile);

function slugify(text) {
  return text.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/(^-|-$)/g, "");
}

function addHeadingIds() {
  const used = new Set();
  document.querySelectorAll(".document h2, .document h3").forEach((h) => {
    if (!h.id) {
      let id = slugify(h.textContent);
      while (used.has(id)) id += "-x";
      h.id = id;
    }
    used.add(h.id);
    const link = document.createElement("a");
    link.className = "headerlink";
    link.href = "#" + h.id;
    link.textContent = "\u00b6";
    link.title = "Link to this section";
    h.appendChild(link);
  });
}

function buildSidebar() {
  const nav = document.getElementById("sidebar");
  if (!nav) return;
  let html = `<div class="side-head"><a href="index.html">${PROJECT}</a>` +
    `<span class="version">${VERSION}</span>` +
    `<form action="search.html" method="get" role="search">` +
    `<input type="search" name="q" placeholder="Search docs" aria-label="Search docs"></form></div>`;
  let open = false;
  PAGES.forEach((p) => {
    if (p.caption) {
      if (open) html += "</ul>";
      html += `<p class="caption">${p.caption}</p><ul>`;
      open = true;
      return;
    }
    const isCurrent = p.file === currentFile;
    html += `<li class="${isCurrent ? "current" : ""}"><a href="${p.file}">${p.title}</a>`;
    if (isCurrent) {
      const subs = [...document.querySelectorAll(".document h2")];
      if (subs.length) {
        html += "<ul>" + subs.map((h) =>
          `<li><a href="#${h.id}">${h.textContent.replace("\u00b6", "").trim()}</a></li>`).join("") + "</ul>";
      }
    }
    html += "</li>";
  });
  if (open) html += "</ul>";
  html += `<p class="caption">Links</p><ul><li><a href="${REPO_URL}">GitHub repository</a></li></ul>`;
  html += `<p class="side-foot">Figures are drawn by DSI Studio inside a Docker container.</p>`;
  nav.innerHTML = html;
  nav.querySelectorAll("a").forEach((a) => a.addEventListener("click", () => document.body.classList.remove("nav-open")));
}

function buildBreadcrumbs() {
  const el = document.getElementById("breadcrumbs");
  if (!el) return;
  const heading = document.querySelector(".document h1");
  const title = currentIndex >= 0 ? pages[currentIndex].title : heading ? heading.textContent : document.title;
  const home = currentFile === "index.html" ? "" : `<a href="index.html">Docs</a><span>&raquo;</span>`;
  el.innerHTML = `<div class="crumbs">${home}${title}</div>`;
}

function buildPager() {
  const el = document.getElementById("pager");
  if (!el || currentIndex < 0) return;
  const prev = pages[currentIndex - 1];
  const next = pages[currentIndex + 1];
  el.className = "pager";
  el.innerHTML =
    (prev ? `<a href="${prev.file}" rel="prev">&larr; ${prev.title}</a>` : "<span></span>") +
    (next ? `<a href="${next.file}" rel="next">${next.title} &rarr;</a>` : "<span></span>");
}

function addCopyButtons() {
  document.querySelectorAll(".highlight pre").forEach((pre) => {
    const wrap = document.createElement("div");
    wrap.className = "pre-wrap";
    pre.parentNode.insertBefore(wrap, pre);
    wrap.appendChild(pre);
    const button = document.createElement("button");
    button.className = "copybtn";
    button.type = "button";
    button.textContent = "Copy";
    button.addEventListener("click", async () => {
      const clone = pre.cloneNode(true);
      clone.querySelectorAll(".p").forEach((n) => n.remove());
      try {
        await navigator.clipboard.writeText(clone.textContent.replace(/\n$/, ""));
        button.textContent = "Copied";
      } catch (err) {
        button.textContent = "Select and copy";
      }
      setTimeout(() => { button.textContent = "Copy"; }, 1500);
    });
    wrap.appendChild(button);
  });
}

function addTableFilters() {
  document.querySelectorAll("input.table-filter").forEach((input) => {
    const table = document.getElementById(input.dataset.table);
    if (!table) return;
    input.addEventListener("input", () => {
      const q = input.value.trim().toLowerCase();
      table.querySelectorAll("tbody tr").forEach((row) => {
        row.style.display = !q || row.textContent.toLowerCase().includes(q) ? "" : "none";
      });
    });
  });
}

function addMenuToggle() {
  const button = document.getElementById("menu-toggle");
  if (button) button.addEventListener("click", () => document.body.classList.toggle("nav-open"));
}

async function runSearch() {
  const results = document.getElementById("search-results");
  if (!results) return;
  const q = (new URLSearchParams(location.search).get("q") || "").trim();
  const box = document.querySelector('.sidebar input[name="q"]');
  if (box) box.value = q;
  if (!q) { results.innerHTML = "<p>Type a word in the search box.</p>"; return; }
  const words = q.toLowerCase().split(/\s+/);
  const hits = [];
  for (const page of pages) {
    let doc;
    try {
      const text = await (await fetch(page.file)).text();
      doc = new DOMParser().parseFromString(text, "text/html");
    } catch (err) {
      results.innerHTML = "<p>Search needs the site to be served over http (GitHub Pages does this). Use the sidebar instead.</p>";
      return;
    }
    let section = { id: "", title: page.title };
    doc.querySelectorAll(".document h1, .document h2, .document h3, .document p, .document li, .document td, .document pre").forEach((node) => {
      if (/^H[123]$/.test(node.tagName)) {
        const id = node.tagName === "H1" ? "" : node.id || slugify(node.textContent);
        section = { id, title: node.textContent.trim() };
        return;
      }
      const text = node.textContent.replace(/\s+/g, " ").trim();
      const lower = text.toLowerCase();
      if (words.every((w) => lower.includes(w))) {
        const at = lower.indexOf(words[0]);
        const snippet = text.slice(Math.max(0, at - 70), at + 130);
        hits.push({ page, section, snippet });
      }
    });
  }
  const seen = new Set();
  const unique = hits.filter((h) => {
    const key = h.page.file + "#" + h.section.id;
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
  const escape = (s) => s.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
  results.innerHTML = `<p>${unique.length} result${unique.length === 1 ? "" : "s"} for <strong>${escape(q)}</strong>.</p>` +
    "<ul>" + unique.map((h) =>
      `<li><a href="${h.page.file}${h.section.id ? "#" + h.section.id : ""}">${escape(h.page.title)}` +
      `${h.section.title !== h.page.title ? " &raquo; " + escape(h.section.title) : ""}</a>` +
      `<br><span style="color:#777;font-size:0.88rem">&hellip;${escape(h.snippet)}&hellip;</span></li>`).join("") + "</ul>";
}

document.addEventListener("DOMContentLoaded", () => {
  addHeadingIds();
  buildSidebar();
  buildBreadcrumbs();
  buildPager();
  addCopyButtons();
  addTableFilters();
  addMenuToggle();
  runSearch();
});
