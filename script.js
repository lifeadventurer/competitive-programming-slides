const $ = (selector) => document.querySelector(selector);
const form = $("form");
const search = $("#search");
const params = new URLSearchParams(location.search);
search.value = params.get("q") || "";
const labels = {
  intro_cp: "Introduction",
  basic_ds: "Basic data structures",
  adv_ds: "Advanced data structures",
  adv_greedy: "Advanced greedy",
  ordered_ds: "Ordered structures",
  basic_graph: "Graph basics",
  dsu: "DSU",
  dag: "DAG",
  mst: "MST",
  lca: "LCA",
  hld: "HLD",
};
const nameOf = (key) =>
  labels[key] || key[0].toUpperCase() + key.slice(1).replaceAll("_", " ");
function element(tag, text) {
  const node = document.createElement(tag);
  node.textContent = text;
  return node;
}
function link(text, href) {
  const a = element("a", text);
  a.href = href;
  a.target = "_blank";
  a.rel = "noopener";
  return a;
}
function start(catalog) {
  const rows = Object.entries(catalog).flatMap(([topic, levels]) =>
    Object.entries(levels).flatMap(([difficulty, problems]) =>
      problems.map((p) => ({
        ...p,
        topic,
        difficulty,
        slides: p.in_slides ? "In slides" : "Additional practice",
      })),
    ),
  );
  const urls = new Set(rows.map((p) => p.url));
  const storageKey = "practice.solved";
  const hideSolved = $("#hide-solved");
  const hideKey = "practice.hideSolved";

  function readPreference() {
    try {
      hideSolved.checked = localStorage.getItem(hideKey) === "true";
    } catch {
      // Keep the in-memory selection when browser storage is blocked.
    }
  }

  function savePreference() {
    try {
      if (hideSolved.checked) localStorage.setItem(hideKey, "true");
      else localStorage.removeItem(hideKey);
    } catch {
      $("#storage-warning").textContent ||=
        "Your filter preference may not persist after reload.";
    }
  }
  readPreference();
  hideSolved.disabled = false;
  hideSolved.onchange = savePreference;

  let solved = new Set();
  let sessionOnly = false;

  function useSessionOnly() {
    sessionOnly = true;
    $("#storage-warning").textContent =
      "Progress is available in this tab until you reload.";
  }

  function readProgress() {
    if (sessionOnly) return;
    try {
      const saved = JSON.parse(localStorage.getItem(storageKey) || "[]");
      // Other tabs may have loaded a different version of the catalog.
      solved = new Set(saved.filter((url) => typeof url === "string"));
    } catch {
      useSessionOnly();
    }
  }

  function updateSolved(url, checked) {
    function save() {
      readProgress();
      if (checked) solved.add(url);
      else solved.delete(url);
      if (!sessionOnly) {
        try {
          localStorage.setItem(storageKey, JSON.stringify([...solved]));
        } catch {
          useSessionOnly();
        }
      }
      progress();
    }
    // Serialize read-modify-write operations across tabs.
    if (navigator.locks) navigator.locks.request(storageKey, save).catch(save);
    else save();
  }

  window.addEventListener("storage", (event) => {
    if (event.key === hideKey || event.key === null) {
      readPreference();
      render();
    }
    if (event.key === storageKey || event.key === null) {
      readProgress();
      progress();
    }
  });
  readProgress();

  const fields = ["difficulty", "platform", "slides", "topic"];
  for (const field of fields) {
    const group = element("details", "");
    group.open = innerWidth > 760;
    group.append(element("summary", nameOf(field)));
    const values = [...new Set(rows.map((p) => p[field]))];
    if (field === "platform") values.sort();
    for (const value of values) {
      const label = element("label", "");
      const box = document.createElement("input");
      box.type = "checkbox";
      box.name = field;
      box.value = value;
      box.checked = params.getAll(field).includes(value);
      label.append(box, nameOf(value));
      group.append(label);
    }
    form.append(group);
  }

  let matches;
  let searchTimer;
  function progress() {
    if (!matches || hideSolved.checked) {
      render();
    } else {
      for (const box of document.querySelectorAll("#results input")) {
        box.checked = solved.has(box.value);
      }
    }
    const count = [...urls].filter((url) => solved.has(url)).length;
    $("#progress").textContent = count + " / " + urls.size + " solved";
  }
  function render() {
    clearTimeout(searchTimer);
    searchTimer = null;
    const filters = new URLSearchParams(new FormData(form));
    const q = search.value.trim().toLowerCase();
    if (q) filters.set("q", search.value);
    history.replaceState(
      null,
      "",
      location.pathname + (filters.size ? "?" + filters : ""),
    );
    const active = fields.filter((f) => filters.has(f));
    matches = new Map();
    for (const p of rows) {
      if (hideSolved.checked && solved.has(p.url)) continue;
      if (!active.every((f) => filters.getAll(f).includes(p[f]))) continue;
      if (
        ![p.title, p.focus, nameOf(p.topic)].join(" ").toLowerCase().includes(q)
      )
        continue;
      if (!matches.has(p.url)) matches.set(p.url, []);
      matches.get(p.url).push(p);
    }
    $("#count").textContent = matches.size
      ? matches.size + (matches.size === 1 ? " problem" : " problems")
      : "No matches. Try clearing a filter.";
    $("#random").disabled = $("#copy").disabled = !matches.size;
    const list = document.createDocumentFragment();
    for (const [url, group] of matches) {
      const p = group[0];
      const row = element("article", "");
      const box = document.createElement("input");
      box.type = "checkbox";
      box.checked = solved.has(url);
      box.setAttribute("aria-label", "Solved " + p.title);
      box.value = url;
      box.onchange = () => updateSolved(url, box.checked);
      const body = element("div", "");
      body.className = "problem";
      const title = element("strong", "");
      title.append(link(p.title + " ↗", url));
      body.append(title);
      for (const item of group) {
        const topic = element("div", "");
        topic.className = "topic";
        const meta = element("div", "");
        meta.className = "topic-meta";
        const badge = element("em", nameOf(item.difficulty));
        meta.append(
          badge,
          " ",
          link(
            nameOf(item.topic) + " PDF ↗",
            item.topic + "/" + item.topic + ".pdf",
          ),
        );
        topic.append(
          element("small", item.platform + " · " + item.focus),
          meta,
        );
        body.append(topic);
      }
      row.append(box, body);
      list.append(row);
    }
    $("#results").replaceChildren(list);
  }
  let messageTimer;
  async function copy(text, message) {
    try {
      await navigator.clipboard.writeText(text);
      $("#message").textContent = message;
      clearTimeout(messageTimer);
      messageTimer = setTimeout(() => ($("#message").textContent = ""), 2500);
    } catch {
      $("#links").value = text;
      $("#manual-copy").showModal();
      $("#links").select();
    }
  }
  $("#manual-copy button").onclick = () => $("#manual-copy").close();
  function currentLinks() {
    if (searchTimer) render();
    return [...matches.keys()];
  }
  $("#share").onclick = () => {
    if (searchTimer) render();
    copy(location.href, "Filter URL copied");
  };
  $("#copy").onclick = () => {
    const links = currentLinks();
    if (links.length) copy(links.join("\n"), "Problem links copied");
  };
  $("#random").onclick = () => {
    const links = currentLinks();
    if (!links.length) return;
    window.open(
      links[Math.floor(Math.random() * links.length)],
      "_blank",
      "noopener",
    );
  };
  form.onchange = render;
  search.oninput = () => {
    clearTimeout(searchTimer);
    if (!matches.size) render();
    else searchTimer = setTimeout(render, 150);
  };
  form.onreset = () => {
    search.value = "";
    hideSolved.checked = false;
    savePreference();
    clearTimeout(searchTimer);
    searchTimer = setTimeout(render);
  };
  progress();
  $("#share").disabled = false;
  $('button[type="reset"]').disabled = false;
}
fetch("practice.json")
  .then((response) => {
    if (!response.ok) throw new Error("Catalog HTTP status " + response.status);
    return response.json();
  })
  .then(start)
  .catch((error) => {
    console.error(error);
    $("#count").textContent = "Could not load the catalog. Refresh to retry.";
  });
