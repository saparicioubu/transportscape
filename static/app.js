// TransportScape frontend: HBA/HBD selection (database) + molar ratio + temperature
// -> ideal-mixing density baseline, plus real measured density/viscosity comparison
// (with Arrhenius temperature extrapolation) for literature-known systems.

const state = { components: {} };

document.addEventListener("DOMContentLoaded", init);

async function init() {
  document.getElementById("hbaSelect").addEventListener("change", () => updateStatus("hba"));
  document.getElementById("hbdSelect").addEventListener("change", () => updateStatus("hbd"));
  document.getElementById("btnCompute").addEventListener("click", handleCompute);

  await loadComponents();
  updateStatus("hba");
  updateStatus("hbd");
}

async function loadComponents() {
  const res = await fetch("/api/components");
  const data = await res.json();
  for (const c of data.components) state.components[c.key] = c;

  for (const prefix of ["hba", "hbd"]) {
    const sel = document.getElementById(`${prefix}Select`);
    sel.innerHTML = "";
    for (const c of data.components) {
      const opt = document.createElement("option");
      opt.value = c.key;
      opt.textContent = `${c.name} (${c.typical_role})`;
      sel.appendChild(opt);
    }
  }
  document.getElementById("hbaSelect").value = "choline chloride";
  document.getElementById("hbdSelect").value = "urea";
}

function showError(msg) {
  const el = document.getElementById("errorBox");
  el.textContent = msg;
  el.classList.remove("hidden");
}
function clearError() {
  document.getElementById("errorBox").classList.add("hidden");
}

function updateStatus(prefix) {
  const key = document.getElementById(`${prefix}Select`).value;
  const c = state.components[key];
  if (!c) return;
  document.getElementById(`${prefix}Status`).innerHTML =
    `<b>${c.name}</b> -- pure density ${c.pure_density_g_cm3} g/cm3<br/><span class="hint">${c.source}</span>`;
}

async function handleCompute() {
  clearError();
  const hba_key = document.getElementById("hbaSelect").value;
  const hbd_key = document.getElementById("hbdSelect").value;
  const ratio1 = parseFloat(document.getElementById("ratio1").value);
  const ratio2 = parseFloat(document.getElementById("ratio2").value);
  const temperature_k = parseFloat(document.getElementById("temperatureK").value);

  if (!(ratio1 > 0) || !(ratio2 > 0)) {
    showError("Both ratio values must be positive numbers.");
    return;
  }
  if (!(temperature_k > 0)) {
    showError("Temperature must be a positive number in Kelvin.");
    return;
  }

  const btn = document.getElementById("btnCompute");
  btn.disabled = true;
  try {
    const res = await fetch("/api/transport/compute", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ hba_key, hbd_key, ratio1, ratio2, temperature_k }),
    });
    const data = await res.json();
    if (!res.ok) {
      showError(data.detail || "Computation failed.");
      return;
    }
    renderResults(data);
  } finally {
    btn.disabled = false;
  }
}

function renderResults(result) {
  document.getElementById("resultsEmpty").classList.add("hidden");
  document.getElementById("resultsSummary").classList.remove("hidden");

  const cells = [
    ["System", result.system_label],
    ["Ideal-mixing density (baseline)", `${result.ideal_density_g_cm3.toFixed(4)} g/cm3`],
  ];
  if (result.measured_density_g_cm3 != null) {
    cells.push(["Real measured density (298 K)", `${result.measured_density_g_cm3.toFixed(3)} g/cm3`]);
    cells.push(["Deviation from ideal mixing", `${result.density_deviation_percent.toFixed(2)}%`]);
  }
  if (result.viscosity_298k_cp != null) {
    cells.push(["Real measured viscosity (298.15 K)", `${result.viscosity_298k_cp.toFixed(1)} cP`]);
  }
  if (result.viscosity_at_t_cp != null) {
    const label = result.viscosity_extrapolated ? "Viscosity at requested T (Arrhenius)" : "Viscosity at requested T";
    cells.push([label, `${result.viscosity_at_t_cp.toFixed(1)} cP`]);
  }

  const summaryEl = document.getElementById("summaryTable");
  summaryEl.innerHTML = "";
  for (const [label, value] of cells) {
    const cell = document.createElement("div");
    cell.className = "summary-cell";
    cell.innerHTML = `<div class="label">${label}</div><div class="value">${value}</div>`;
    summaryEl.appendChild(cell);
  }

  const knownSection = document.getElementById("knownSection");
  const knownContent = document.getElementById("knownContent");
  if (result.known_system_comparison) {
    const k = result.known_system_comparison;
    knownContent.innerHTML = `
      <p class="hint">This composition matches a real literature-characterized system: <b>${k.hba} : ${k.hbd} (${k.ratio.join(":")})</b></p>
      <div class="summary-table">
        <div class="summary-cell"><div class="label">Measured density (298 K)</div><div class="value">${k.measured_density_298k_g_cm3} g/cm3</div></div>
        <div class="summary-cell"><div class="label">Measured viscosity (298.15 K)</div><div class="value">${k.measured_viscosity_298k_cp} cP</div></div>
        <div class="summary-cell"><div class="label">Viscosity Ea</div><div class="value">${k.viscosity_ea_kj_mol != null ? k.viscosity_ea_kj_mol + " kJ/mol" : "not available"}</div></div>
      </div>
      <p class="hint" style="margin-top:8px;">${k.source}</p>`;
    knownSection.classList.remove("hidden");
  } else {
    knownSection.classList.add("hidden");
  }

  const noteSection = document.getElementById("viscosityNoteSection");
  const noteContent = document.getElementById("viscosityNoteContent");
  const notes = [];
  if (result.viscosity_unavailable_reason) notes.push(result.viscosity_unavailable_reason);
  if (result.notes && result.notes.length) notes.push(...result.notes);
  if (notes.length) {
    noteContent.innerHTML = notes.map((n) => `<div class="warning">${n}</div>`).join("");
    noteSection.classList.remove("hidden");
  } else {
    noteSection.classList.add("hidden");
  }

  const plotsGrid = document.getElementById("plotsGrid");
  plotsGrid.innerHTML = "";
  const plotsSection = document.getElementById("plotsSection");
  if (result.plot_png_b64) {
    const fig = document.createElement("figure");
    fig.innerHTML = `<img src="data:image/png;base64,${result.plot_png_b64}" alt="Viscosity vs temperature" /><figcaption>${result.system_label}</figcaption>`;
    plotsGrid.appendChild(fig);
    plotsSection.classList.remove("hidden");
  } else {
    plotsSection.classList.add("hidden");
  }
}
