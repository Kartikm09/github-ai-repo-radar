const rows = window.RADAR_DATA.repositories;
const themeLabels = {
  "agent-engineering": "Agent engineering",
  "evaluation-security": "Evaluation and security",
  "low-code-automation": "Low-code automation",
  "legal-ai": "Legal AI",
};

const elements = {
  search: document.querySelector("#search"),
  theme: document.querySelector("#theme"),
  tier: document.querySelector("#tier"),
  license: document.querySelector("#license"),
  body: document.querySelector("#repo-rows"),
  visible: document.querySelector("#visible-count"),
  empty: document.querySelector("#empty-state"),
  dialog: document.querySelector("#details-dialog"),
  detailTitle: document.querySelector("#detail-title"),
  detailBody: document.querySelector("#detail-body"),
};

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function signals(row) {
  const values = [];
  if (row.latest_ci_conclusion === "success") values.push("latest CI success");
  else if (row.has_ci) values.push("CI history");
  if (row.has_tests) values.push("root tests");
  if (row.has_release) values.push("release");
  if (row.homepage_reachable) values.push("live page");
  return values;
}

function licenseMatches(row, value) {
  if (value === "all") return true;
  if (value === "review") return ["review_required", "copyleft_review_required"].includes(row.license_posture);
  return row.license_posture === value;
}

function filteredRows() {
  const needle = elements.search.value.trim().toLowerCase();
  return rows.filter((row) => {
    const haystack = [row.full_name, row.description, row.language, ...(row.topics || [])].join(" ").toLowerCase();
    return (!needle || haystack.includes(needle))
      && (elements.theme.value === "all" || row.portfolio_theme === elements.theme.value)
      && (elements.tier.value === "all" || row.verification_tier === elements.tier.value)
      && licenseMatches(row, elements.license.value);
  });
}

function showDetails(row) {
  elements.detailTitle.textContent = row.full_name;
  const strengths = row.strengths.map((item) => `<li>${escapeHtml(item)}</li>`).join("");
  const risks = row.risks.length ? row.risks.map((item) => `<li>${escapeHtml(item)}</li>`).join("") : "<li>No additional metadata risk flag recorded.</li>";
  elements.detailBody.innerHTML = `
    <p>${escapeHtml(row.description || "No repository description provided.")}</p>
    <dl>
      <dt>Evidence score</dt><dd>${row.evidence_score}/100</dd>
      <dt>Snapshot stars</dt><dd>${row.stars}</dd>
      <dt>Primary language</dt><dd>${escapeHtml(row.language || "Not reported")}</dd>
      <dt>License posture</dt><dd>${escapeHtml(row.license_posture.replaceAll("_", " "))}</dd>
      <dt>Last push</dt><dd>${escapeHtml(row.pushed_at)}</dd>
      <dt>Verification</dt><dd>${escapeHtml(row.verification_scope)}</dd>
    </dl>
    <h3>Observed strengths</h3><ul>${strengths}</ul>
    <h3>Review flags</h3><ul>${risks}</ul>
    <p><a href="${escapeHtml(row.url)}" target="_blank" rel="noreferrer">Open repository on GitHub</a></p>`;
  elements.dialog.showModal();
}

function render() {
  const filtered = filteredRows();
  elements.visible.textContent = filtered.length;
  elements.empty.hidden = filtered.length !== 0;
  elements.body.replaceChildren();
  for (const row of filtered) {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${row.rank}</td>
      <td><button class="details-button" type="button"><span class="repo-name">${escapeHtml(row.full_name)}</span><span class="description">${escapeHtml(row.description)}</span></button></td>
      <td><span class="tag">${escapeHtml(themeLabels[row.portfolio_theme] || row.portfolio_theme)}</span></td>
      <td>${row.stars}</td>
      <td><span class="score">${row.evidence_score}</span>/100</td>
      <td class="signals">${escapeHtml(signals(row).join(" · "))}</td>`;
    tr.querySelector("button").addEventListener("click", () => showDetails(row));
    elements.body.appendChild(tr);
  }
}

document.querySelector("#metric-count").textContent = rows.length;
document.querySelector("#metric-strong").textContent = rows.filter((row) => row.verification_tier === "strong_public_evidence").length;
document.querySelector("#metric-ci").textContent = rows.filter((row) => row.latest_ci_conclusion === "success").length;
document.querySelector("#metric-release").textContent = rows.filter((row) => row.has_release).length;

for (const control of [elements.search, elements.theme, elements.tier, elements.license]) {
  control.addEventListener(control.tagName === "INPUT" ? "input" : "change", render);
}
document.querySelector("#close-dialog").addEventListener("click", () => elements.dialog.close());
elements.dialog.addEventListener("click", (event) => {
  if (event.target === elements.dialog) elements.dialog.close();
});
render();
