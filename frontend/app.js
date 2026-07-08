// ---------- Animated starfield background ----------
(function starfield() {
  const canvas = document.getElementById("starfield");
  const ctx = canvas.getContext("2d");
  let stars = [];

  function resize() {
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
    const count = Math.floor((canvas.width * canvas.height) / 9000);
    stars = Array.from({ length: count }, () => ({
      x: Math.random() * canvas.width,
      y: Math.random() * canvas.height,
      r: Math.random() * 1.3 + 0.2,
      speed: Math.random() * 0.15 + 0.02,
      phase: Math.random() * Math.PI * 2,
    }));
  }

  function draw(t) {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    for (const s of stars) {
      const twinkle = 0.5 + 0.5 * Math.sin(t * 0.001 * s.speed * 10 + s.phase);
      ctx.globalAlpha = 0.2 + twinkle * 0.6;
      ctx.fillStyle = Math.random() < 0.002 ? "#22d3ee" : "#c9c6f5";
      ctx.beginPath();
      ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalAlpha = 1;
    requestAnimationFrame(draw);
  }

  window.addEventListener("resize", resize);
  resize();
  requestAnimationFrame(draw);
})();

const API_BASE = "http://localhost:8000/api";

const dropZone = document.getElementById("drop-zone");
const fileInput = document.getElementById("file-input");
const uploadStatus = document.getElementById("upload-status");
const uploadSpinner = document.getElementById("upload-spinner");
const uploadScreen = document.getElementById("upload-screen");
const appScreen = document.getElementById("app-screen");
const projectNameEl = document.getElementById("project-name");
const techStackEl = document.getElementById("tech-stack");
const fileTreeEl = document.getElementById("file-tree");
const overviewPanel = document.getElementById("overview-panel");
const overviewSummary = document.getElementById("overview-summary");
const filePanel = document.getElementById("file-panel");
const filePathEl = document.getElementById("file-path");
const filePurposeEl = document.getElementById("file-purpose");
const fileComplexityEl = document.getElementById("file-complexity");
const codeBlock = document.getElementById("code-block");
const explainColumn = document.getElementById("explain-column");
const newProjectBtn = document.getElementById("new-project-btn");
const historySection = document.getElementById("history-section");
const historyList = document.getElementById("history-list");

const quizBtn = document.getElementById("quiz-btn");
const graphBtn = document.getElementById("graph-btn");
const exportBtn = document.getElementById("export-btn");

const quizModal = document.getElementById("quiz-modal");
const quizClose = document.getElementById("quiz-close");
const quizProgressText = document.getElementById("quiz-progress-text");
const quizFileEl = document.getElementById("quiz-file");
const quizQuestionEl = document.getElementById("quiz-question");
const quizAnswerEl = document.getElementById("quiz-answer");
const quizReveal = document.getElementById("quiz-reveal");
const quizNext = document.getElementById("quiz-next");

const graphModal = document.getElementById("graph-modal");
const graphClose = document.getElementById("graph-close");
const graphContainer = document.getElementById("graph-container");

let currentProjectId = null;
let treeStagger = 0;
let quizQuestions = [];
let quizIndex = 0;

// ---------- Upload interactions ----------
dropZone.addEventListener("click", () => fileInput.click());
dropZone.addEventListener("dragover", (e) => { e.preventDefault(); dropZone.classList.add("dragover"); });
dropZone.addEventListener("dragleave", () => dropZone.classList.remove("dragover"));
dropZone.addEventListener("drop", (e) => {
  e.preventDefault();
  dropZone.classList.remove("dragover");
  if (e.dataTransfer.files.length) handleUpload(e.dataTransfer.files[0]);
});
fileInput.addEventListener("change", (e) => {
  if (e.target.files.length) handleUpload(e.target.files[0]);
});

newProjectBtn.addEventListener("click", () => {
  appScreen.classList.add("hidden");
  uploadScreen.classList.remove("hidden");
  uploadStatus.textContent = "";
  fileInput.value = "";
  loadHistory();
});

async function handleUpload(file) {
  if (!file.name.toLowerCase().endsWith(".zip")) {
    uploadStatus.textContent = "Please upload a .zip file.";
    return;
  }
  uploadStatus.textContent = "Uploading & analyzing your project… this reads every file, so give it a moment.";
  uploadSpinner.classList.remove("hidden");
  const formData = new FormData();
  formData.append("file", file);

  try {
    const res = await fetch(`${API_BASE}/upload`, { method: "POST", body: formData });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || "Upload failed.");
    }
    const data = await res.json();
    await openProject(data.project_id);
  } catch (e) {
    uploadStatus.textContent = "❌ " + e.message + " (Is the backend running at " + API_BASE + "?)";
  } finally {
    uploadSpinner.classList.add("hidden");
  }
}

// ---------- Project history ----------
async function loadHistory() {
  try {
    const res = await fetch(`${API_BASE}/projects`);
    if (!res.ok) return;
    const projects = await res.json();
    if (!projects.length) {
      historySection.classList.add("hidden");
      return;
    }
    historySection.classList.remove("hidden");
    historyList.innerHTML = "";
    projects.forEach((p, i) => {
      const item = document.createElement("div");
      item.className = "history-item";
      item.style.setProperty("--i", i);
      const when = p.created_at ? new Date(p.created_at).toLocaleString() : "";
      item.innerHTML = `
        <div>
          <div class="h-name">${escapeHtml(p.name)}</div>
          <div class="h-meta">${p.file_count} file(s) · ${escapeHtml(p.tech_stack.join(", "))}${when ? " · " + when : ""}</div>
        </div>
        <div class="h-meta">Reopen →</div>
      `;
      item.addEventListener("click", () => openProject(p.project_id));
      historyList.appendChild(item);
    });
  } catch (e) {
    // silently ignore — history is a nice-to-have
  }
}

// ---------- Opening a project (fresh upload OR from history) ----------
async function openProject(projectId) {
  currentProjectId = projectId;
  const res = await fetch(`${API_BASE}/projects/${projectId}/overview`);
  if (!res.ok) throw new Error("Could not load this project.");
  const data = await res.json();
  renderProject(data);
}

// ---------- Rendering ----------
function renderProject(data) {
  uploadScreen.classList.add("hidden");
  appScreen.classList.remove("hidden");
  overviewPanel.classList.remove("hidden");
  filePanel.classList.add("hidden");

  projectNameEl.textContent = data.name;
  techStackEl.innerHTML = data.tech_stack.map(t => `<span class="tech-pill">${escapeHtml(t)}</span>`).join("");
  overviewSummary.textContent = data.summary || `${data.files.length} file(s) analyzed. Click any file on the left to see it explained.`;

  renderTree(data.files);
}

function renderTree(files) {
  const root = {};
  for (const f of files) {
    const parts = f.path.split("/");
    let node = root;
    parts.forEach((part, idx) => {
      const isLeaf = idx === parts.length - 1;
      if (isLeaf) {
        node.__files = node.__files || [];
        node.__files.push(f);
      } else {
        node[part] = node[part] || {};
        node = node[part];
      }
    });
  }

  fileTreeEl.innerHTML = "";
  treeStagger = 0;
  renderTreeNode(root, fileTreeEl, 0);
}

function renderTreeNode(node, container, depth) {
  const folderNames = Object.keys(node).filter(k => k !== "__files").sort();
  for (const folder of folderNames) {
    const folderEl = document.createElement("div");
    folderEl.className = "tree-folder";
    folderEl.style.marginLeft = (depth * 12) + "px";
    folderEl.style.setProperty("--i", treeStagger++);
    folderEl.textContent = "📁 " + folder;
    container.appendChild(folderEl);
    renderTreeNode(node[folder], container, depth + 1);
  }
  const files = (node.__files || []).sort((a, b) => a.path.localeCompare(b.path));
  for (const f of files) {
    const icon = iconFor(f.language);
    const fileEl = document.createElement("a");
    fileEl.className = "tree-file";
    fileEl.style.marginLeft = (depth * 12) + "px";
    fileEl.style.setProperty("--i", treeStagger++);
    const dot = f.complexity && f.complexity !== "n/a"
      ? `<span class="tree-complexity ${f.complexity}" title="${f.complexity}"></span>` : "";
    fileEl.innerHTML = `${icon} ${escapeHtml(f.path.split("/").pop())} ${dot}`;
    fileEl.title = f.path;
    fileEl.addEventListener("click", () => selectFile(f.path, fileEl));
    container.appendChild(fileEl);
  }
}

function iconFor(lang) {
  const map = { python: "🐍", javascript: "📜", typescript: "📘", html: "🌐", css: "🎨", json: "🔧", dockerfile: "🐳", env: "🔐", sql: "🗄️", markdown: "📝" };
  return map[lang] || "📄";
}

async function selectFile(path, el) {
  document.querySelectorAll(".tree-file").forEach(n => n.classList.remove("active"));
  el.classList.add("active");

  overviewPanel.classList.add("hidden");
  filePanel.classList.remove("hidden");
  filePathEl.textContent = path;
  filePurposeEl.textContent = "Loading explanation…";
  fileComplexityEl.textContent = "";
  fileComplexityEl.className = "complexity-badge";
  codeBlock.innerHTML = "";
  explainColumn.innerHTML = "";
  for (let i = 0; i < 5; i++) {
    const skel = document.createElement("div");
    skel.className = "skeleton-card";
    explainColumn.appendChild(skel);
  }

  try {
    const res = await fetch(`${API_BASE}/projects/${currentProjectId}/file?path=${encodeURIComponent(path)}`);
    if (!res.ok) throw new Error("Could not load this file.");
    const data = await res.json();

    filePurposeEl.textContent = "Why this file exists: " + data.purpose;
    if (data.complexity && data.complexity !== "n/a") {
      fileComplexityEl.textContent = data.complexity + (data.complexity_reason ? " — " + data.complexity_reason : "");
      fileComplexityEl.className = "complexity-badge " + data.complexity;
    }

    renderCodeLines(data.content, data.language);

    explainColumn.innerHTML = "";
    data.explanations.forEach((e, i) => {
      const card = document.createElement("div");
      card.className = "explain-card";
      card.style.setProperty("--i", i);
      if (e.line) card.dataset.line = e.line;
      card.innerHTML = `
        ${e.line ? `<div class="ln">Line ${e.line}</div>` : ""}
        ${e.code ? `<code class="snippet">${escapeHtml(e.code)}</code>` : ""}
        <div class="text">${escapeHtml(e.explanation)}</div>
      `;
      card.addEventListener("click", () => flashCodeLine(e.line));
      explainColumn.appendChild(card);
    });
  } catch (e) {
    explainColumn.innerHTML = "";
    filePurposeEl.textContent = "❌ " + e.message;
  }
}

// Renders code as individually clickable lines, so clicking a line can flash
// the matching explanation card (and vice versa).
function renderCodeLines(content, language) {
  codeBlock.innerHTML = "";
  if (!content) {
    codeBlock.textContent = "(binary or empty file — no source to display)";
    return;
  }
  const lines = content.split("\n");
  const lang = window.hljs && hljs.getLanguage(language) ? language : null;

  lines.forEach((lineText, idx) => {
    const lineNo = idx + 1;
    const lineDiv = document.createElement("div");
    lineDiv.className = "code-line";
    lineDiv.dataset.line = lineNo;

    const numSpan = document.createElement("span");
    numSpan.className = "ln-num";
    numSpan.textContent = lineNo;

    const codeSpan = document.createElement("code");
    codeSpan.className = "hljs";
    try {
      codeSpan.innerHTML = lang ? hljs.highlight(lineText || " ", { language: lang, ignoreIllegals: true }).value : escapeHtml(lineText);
    } catch (err) {
      codeSpan.textContent = lineText;
    }

    lineDiv.appendChild(numSpan);
    lineDiv.appendChild(codeSpan);
    lineDiv.addEventListener("click", () => flashExplanation(lineNo));
    codeBlock.appendChild(lineDiv);
  });
}

function flashExplanation(lineNo) {
  document.querySelectorAll(".code-line").forEach(l => l.classList.remove("flash-code"));
  const lineEl = codeBlock.querySelector(`.code-line[data-line="${lineNo}"]`);
  if (lineEl) {
    lineEl.classList.add("flash-code");
    setTimeout(() => lineEl.classList.remove("flash-code"), 1000);
  }

  // find the explanation card for this exact line, or the closest one before it
  const cards = Array.from(explainColumn.querySelectorAll(".explain-card[data-line]"));
  let match = cards.find(c => parseInt(c.dataset.line, 10) === lineNo);
  if (!match) {
    const before = cards.filter(c => parseInt(c.dataset.line, 10) < lineNo);
    match = before[before.length - 1];
  }
  if (match) {
    match.scrollIntoView({ behavior: "smooth", block: "center" });
    match.classList.remove("flash-highlight");
    void match.offsetWidth; // restart animation
    match.classList.add("flash-highlight");
    setTimeout(() => match.classList.remove("flash-highlight"), 1000);
  }
}

function flashCodeLine(lineNo) {
  if (!lineNo) return;
  const lineEl = codeBlock.querySelector(`.code-line[data-line="${lineNo}"]`);
  if (lineEl) {
    lineEl.scrollIntoView({ behavior: "smooth", block: "center" });
    lineEl.classList.remove("flash-code");
    void lineEl.offsetWidth;
    lineEl.classList.add("flash-code");
    setTimeout(() => lineEl.classList.remove("flash-code"), 1000);
  }
}

// ---------- Quiz mode ----------
quizBtn.addEventListener("click", async () => {
  if (!currentProjectId) return;
  quizModal.classList.remove("hidden");
  quizQuestionEl.textContent = "Loading questions…";
  quizAnswerEl.classList.add("hidden");
  quizAnswerEl.textContent = "";
  try {
    const res = await fetch(`${API_BASE}/projects/${currentProjectId}/quiz`);
    const data = await res.json();
    quizQuestions = data.questions || [];
    quizIndex = 0;
    showQuizQuestion();
  } catch (e) {
    quizQuestionEl.textContent = "Couldn't load quiz questions.";
  }
});
quizClose.addEventListener("click", () => quizModal.classList.add("hidden"));
quizModal.addEventListener("click", (e) => { if (e.target === quizModal) quizModal.classList.add("hidden"); });

function showQuizQuestion() {
  if (!quizQuestions.length) {
    quizFileEl.textContent = "";
    quizQuestionEl.textContent = "No quiz questions could be generated for this project (it may only have binary/empty files).";
    quizAnswerEl.classList.add("hidden");
    quizProgressText.textContent = "";
    return;
  }
  const q = quizQuestions[quizIndex];
  quizFileEl.textContent = q.file;
  quizQuestionEl.textContent = q.question;
  quizAnswerEl.textContent = q.answer;
  quizAnswerEl.classList.add("hidden");
  quizProgressText.textContent = `Question ${quizIndex + 1} of ${quizQuestions.length}`;
}
quizReveal.addEventListener("click", () => quizAnswerEl.classList.remove("hidden"));
quizNext.addEventListener("click", () => {
  if (!quizQuestions.length) return;
  quizIndex = (quizIndex + 1) % quizQuestions.length;
  showQuizQuestion();
});

// ---------- Dependency graph ----------
graphBtn.addEventListener("click", async () => {
  if (!currentProjectId) return;
  graphModal.classList.remove("hidden");
  graphContainer.innerHTML = "<p style='color:var(--text-dim)'>Loading graph…</p>";
  try {
    const res = await fetch(`${API_BASE}/projects/${currentProjectId}/graph`);
    const data = await res.json();
    renderGraph(data);
  } catch (e) {
    graphContainer.innerHTML = "<p style='color:var(--text-dim)'>Couldn't load the dependency graph.</p>";
  }
});
graphClose.addEventListener("click", () => graphModal.classList.add("hidden"));
graphModal.addEventListener("click", (e) => { if (e.target === graphModal) graphModal.classList.add("hidden"); });

function renderGraph(data) {
  const { nodes, edges } = data;
  graphContainer.innerHTML = "";
  if (!nodes.length) {
    graphContainer.innerHTML = "<p style='color:var(--text-dim)'>No detectable import/reference relationships between files were found.</p>";
    return;
  }
  const w = graphContainer.clientWidth || 800;
  const h = graphContainer.clientHeight || 500;
  const cx = w / 2, cy = h / 2;
  const radius = Math.min(w, h) / 2 - 60;

  const positions = {};
  nodes.forEach((n, i) => {
    const angle = (i / nodes.length) * Math.PI * 2 - Math.PI / 2;
    positions[n] = { x: cx + radius * Math.cos(angle), y: cy + radius * Math.sin(angle) };
  });

  const svgNS = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(svgNS, "svg");
  svg.setAttribute("viewBox", `0 0 ${w} ${h}`);

  const edgeEls = edges.map(e => {
    const line = document.createElementNS(svgNS, "line");
    const a = positions[e.from], b = positions[e.to];
    line.setAttribute("x1", a.x); line.setAttribute("y1", a.y);
    line.setAttribute("x2", b.x); line.setAttribute("y2", b.y);
    line.classList.add("graph-edge");
    line.dataset.from = e.from; line.dataset.to = e.to;
    svg.appendChild(line);
    return line;
  });

  const nodeEls = {};
  nodes.forEach(n => {
    const p = positions[n];
    const g = document.createElementNS(svgNS, "g");
    g.classList.add("graph-node");
    g.dataset.node = n;

    const circle = document.createElementNS(svgNS, "circle");
    circle.setAttribute("cx", p.x); circle.setAttribute("cy", p.y); circle.setAttribute("r", 6);
    g.appendChild(circle);

    const label = document.createElementNS(svgNS, "text");
    label.setAttribute("x", p.x + (p.x > cx ? 10 : -10));
    label.setAttribute("y", p.y + 4);
    label.setAttribute("text-anchor", p.x > cx ? "start" : "end");
    label.textContent = n.split("/").pop();
    g.appendChild(label);

    g.addEventListener("mouseenter", () => highlightGraphNode(n, nodeEls, edgeEls));
    g.addEventListener("mouseleave", () => resetGraphHighlight(nodeEls, edgeEls));

    svg.appendChild(g);
    nodeEls[n] = g;
  });

  graphContainer.appendChild(svg);
}

function highlightGraphNode(n, nodeEls, edgeEls) {
  const connected = new Set([n]);
  edgeEls.forEach(e => {
    if (e.dataset.from === n) connected.add(e.dataset.to);
    if (e.dataset.to === n) connected.add(e.dataset.from);
  });
  Object.entries(nodeEls).forEach(([key, el]) => {
    el.classList.toggle("dim", !connected.has(key));
  });
  edgeEls.forEach(e => {
    const involved = e.dataset.from === n || e.dataset.to === n;
    e.classList.toggle("lit", involved);
    e.classList.toggle("dim", !involved);
  });
}
function resetGraphHighlight(nodeEls, edgeEls) {
  Object.values(nodeEls).forEach(el => el.classList.remove("dim"));
  edgeEls.forEach(e => { e.classList.remove("lit"); e.classList.remove("dim"); });
}

// ---------- Cheat sheet export ----------
exportBtn.addEventListener("click", () => {
  if (!currentProjectId) return;
  window.open(`${API_BASE}/projects/${currentProjectId}/export`, "_blank");
});

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}

// Load history on first page view
loadHistory();
