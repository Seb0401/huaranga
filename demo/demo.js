(() => {
  "use strict";

  const data = window.huarangaData;
  const genome = window.genomeDemoData;
  const byId = (id) => document.getElementById(id);

  const complete = data?.candidates?.length === 6 && data.null?.scores.length &&
    genome?.candidates?.length === 6;
  const sameCorpus = complete && data.corpusSha256 && data.corpusSha256 === genome.corpusSha256;
  const haveComparisons = sameCorpus && genome.cross && [...data.candidates, ...genome.candidates]
    .every(({ qu }) => Object.hasOwn(genome.cross, qu));
  if (!haveComparisons) {
    byId("data-error").hidden = false;
    return;
  }

  const integer = new Intl.NumberFormat("es-CO");
  const percentage = new Intl.NumberFormat("es-CO", { style: "percent", maximumFractionDigits: 2 });
  const scoreFormat = new Intl.NumberFormat("es-CO", { minimumFractionDigits: 6, maximumFractionDigits: 6 });
  const pFormat = new Intl.NumberFormat("es-CO", { maximumFractionDigits: 4 });
  const transition = { R: "Repite", C: "Cambia" };
  const dimensionNames = {
    proporciones: "Proporciones",
    perfil_ordinal: "Perfil ordinal",
    grupos: "Grupos",
    repetición: "Repetición",
    color: "Color",
  };
  const methods = {
    plan: { label: "Firma del plan", candidates: data.candidates },
    genome: { label: "Genome Engine · Alejo", candidates: genome.candidates },
  };
  const [fifth, sixth] = data.candidates.slice(4);
  const windowSize = fifth.cords.length;

  function element(tag, text, className) {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (className) node.className = className;
    return node;
  }

  function definitions(container, items) {
    container.replaceChildren(...items.map(([label, value]) => {
      const wrapper = element("div");
      wrapper.append(element("dt", label), element("dd", value));
      return wrapper;
    }));
  }

  function initTabs() {
    const tabs = [...document.querySelectorAll("[role=tab]")];
    const readHash = () => {
      const index = tabs.findIndex((tab) => tab.id === "tab-" + location.hash.slice(1));
      return Math.max(0, index);
    };

    function activate(index, focus = false) {
      tabs.forEach((tab, i) => {
        const active = i === index;
        tab.setAttribute("aria-selected", String(active));
        tab.tabIndex = active ? 0 : -1;
        byId(tab.getAttribute("aria-controls")).hidden = !active;
      });
      if (focus) tabs[index].focus();
    }

    tabs.forEach((tab, index) => {
      const show = (i, focus = false) => {
        activate(i, focus);
        location.hash = tabs[i].id.replace("tab-", "");
      };
      tab.addEventListener("click", () => show(index));
      tab.addEventListener("keydown", (event) => {
        const destinations = {
          ArrowLeft: (index + tabs.length - 1) % tabs.length,
          ArrowRight: (index + 1) % tabs.length,
          Home: 0,
          End: tabs.length - 1,
        };
        if (Object.hasOwn(destinations, event.key)) {
          event.preventDefault();
          show(destinations[event.key], true);
        }
      });
    });
    addEventListener("hashchange", () => activate(readHash()));
    activate(readHash());
  }

  function tone(section) {
    if (!section) return "omitted";
    return section.startsWith("E") ? "state" : "local";
  }

  function cordBoard(host, candidate, scale, onSelect, compact = false) {
    const board = element("div", undefined, "cord-board");
    const segments = element("div", undefined, "segments");
    const count = candidate.cords.length;
    board.style.setProperty("--cord-count", count);
    const bands = [];
    candidate.cords.forEach(({ section }, index) => {
      const name = section || "—";
      if (bands.at(-1)?.name === name) bands.at(-1).end = index + 1;
      else bands.push({ name, start: index + 1, end: index + 1 });
    });
    for (const { name, start, end } of bands) {
      const band = element("span", name, "segment " + tone(name === "—" ? null : name));
      band.style.gridColumn = `${start} / ${end + 1}`;
      segments.append(band);
    }
    segments.setAttribute("aria-hidden", "true");

    const cords = element("div", undefined, "cords");
    cords.setAttribute("role", "group");
    cords.setAttribute("aria-label", "Cuerdas de " + candidate.qu);
    const buttons = candidate.cords.map((cord, index) => {
      const button = element("button", undefined, "cord-button");
      button.type = "button";
      button.dataset.cut = String(cord.cut);
      button.setAttribute("aria-label", `Posición ${cord.position}, ordinal ${cord.ordinal}`);
      const line = element("span", undefined, "cord-line " + tone(cord.section));
      const height = cord.share === null ? (compact ? 23 : 32) : Math.max(3, (compact ? 70 : 102) * cord.share / scale);
      line.style.setProperty("--length", `${height}px`);
      line.setAttribute("aria-hidden", "true");
      const number = element("span", String(cord.position), "cord-label");
      number.setAttribute("aria-hidden", "true");
      button.append(line, number);
      button.addEventListener("click", () => onSelect(index));
      button.addEventListener("keydown", (event) => {
        const destinations = {
          ArrowLeft: Math.max(0, index - 1),
          ArrowRight: Math.min(count - 1, index + 1),
          Home: 0,
          End: count - 1,
        };
        if (Object.hasOwn(destinations, event.key)) {
          event.preventDefault();
          const target = destinations[event.key];
          onSelect(target);
          buttons[target].focus();
        }
      });
      cords.append(button);
      return button;
    });

    board.append(segments, cords);
    host.replaceChildren(board);
    return (selected, reveal = false) => {
      buttons.forEach((button, index) => {
        button.setAttribute("aria-pressed", String(index === selected));
        button.tabIndex = index === selected ? 0 : -1;
      });
      if (reveal) {
        const bounds = host.getBoundingClientRect();
        const item = buttons[selected].getBoundingClientRect();
        if (item.left < bounds.left) host.scrollLeft += item.left - bounds.left - 3;
        if (item.right > bounds.right) host.scrollLeft += item.right - bounds.right + 3;
      }
    };
  }

  function renderCord(container, candidate, index) {
    const cord = candidate.cords[index];
    const id = element("p", cord.id, "cord-id");
    const facts = element("dl", undefined, "inspect-grid");
    definitions(facts, [
      ["Ordinal registrado", integer.format(cord.ordinal)],
      ["Sección del modelo", cord.section || "Fuera de la suma"],
      ["Aporte", cord.share === null ? "—" : percentage.format(cord.share)],
      ["Subsidiarias directas", integer.format(cord.children)],
    ]);
    let context = "El par con la siguiente cuerda queda fuera del análisis cromático.";
    if (candidate.dimensions) context = "Genome Engine evalúa el color por grupo.";
    if (cord.transition) {
      context = "Color hacia la siguiente cuerda · " + transition[cord.transition] + " en la ficha.";
      if (cord.modelTransition) {
        context += " En Huánuco " + transition[cord.modelTransition].toLowerCase() + ".";
      }
    }
    if (index === candidate.cords.length - 1) context = "Aquí termina la ventana evaluada.";
    const cut = cord.cut ? " Hay un corte de grupo después de esta cuerda." : "";
    container.replaceChildren(id, facts, element("p", context + cut, "muted cord-context"));
  }

  function geometryScale(candidates) {
    return Math.max(...candidates.flatMap((hit) => hit.cords.map((cord) => cord.share || 0)));
  }

  function ordinalRange(candidate) {
    return `${candidate.cords[0].ordinal}–${candidate.cords.at(-1).ordinal}`;
  }

  function rankButton(candidate) {
    const button = element("button");
    button.type = "button";
    const position = element("span", String(candidate.rank).padStart(2, "0"), "rank-position");
    const title = element("span", candidate.qu, "rank-title");
    title.append(element("small", candidate.kh, "rank-kh"));
    button.append(position, title, element("span", scoreFormat.format(candidate.score), "rank-score"));
    return button;
  }

  function initExplorer() {
    const list = byId("ranking-list");
    const board = byId("explore-board");
    const previous = byId("cord-prev");
    const next = byId("cord-next");
    const selector = byId("explore-method");
    let selected = 0;
    let current;
    let updateBoard;

    function selectCord(index) {
      selected = index;
      const count = current.cords.length;
      updateBoard(index, true);
      byId("cord-position").textContent = `${index + 1} de ${count}`;
      previous.disabled = index === 0;
      next.disabled = index === count - 1;
      renderCord(byId("explore-detail"), current, index);
    }

    function selectMethod(method, wantedRank = 1) {
      const candidates = methods[method].candidates;
      const scale = geometryScale(candidates);
      selector.value = method;
      const buttons = candidates.map(rankButton);

      function show(candidate) {
        current = candidate;
        buttons.forEach((button, i) => button.setAttribute("aria-pressed", String(i + 1 === current.rank)));
        byId("record-rank").textContent = `Puesto ${current.rank} · ${methods[method].label}`;
        byId("record-title").textContent = current.qu;
        byId("record-meta").textContent =
          `${current.kh} · ordinales ${ordinalRange(current)} · ${current.windows} ventanas evaluadas`;
        definitions(byId("record-scores"), [
          ["Puntaje", scoreFormat.format(current.score)],
          [method === "plan" ? "Valores" : "Proporciones", percentage.format(current.numeric)],
          ["Color", percentage.format(current.chromatic)],
        ]);
        const link = byId("record-link");
        if (method === "plan") {
          link.href = "../results/fichas.md#" + current.qu.toLowerCase();
          link.textContent = "Ver ficha completa ↗";
        } else {
          link.href = "../docs/genome/uso-del-corpus.md#las-cinco-piezas";
          link.textContent = "Ver análisis de Genome Engine ↗";
        }
        updateBoard = cordBoard(board, current, scale, selectCord);
        board.scrollLeft = 0;
        selectCord(0);
      }

      list.replaceChildren(...buttons.map((button, index) => {
        button.addEventListener("click", () => show(candidates[index]));
        const item = element("li");
        item.append(button);
        return item;
      }));
      show(candidates[wantedRank - 1]);
    }
    previous.addEventListener("click", () => selectCord(Math.max(0, selected - 1)));
    next.addEventListener("click", () => selectCord(Math.min(current.cords.length - 1, selected + 1)));
    selector.addEventListener("change", () => selectMethod(selector.value));
    selectMethod("plan");
    return (method, rank) => {
      selectMethod(method, rank);
      const tab = byId("tab-explorar");
      tab.click();
      tab.focus({ preventScroll: true });
    };
  }

  function crossReading(method, candidate) {
    const { plan, genome: grouped } = genome.cross[candidate.qu];
    if (method === "plan") {
      if (!grouped) return "Genome Engine no encontró un alineamiento válido de seis grupos registrados en esta pieza.";
      if (grouped.representative !== candidate.qu) {
        return `Genome Engine sí pudo evaluarla. Su familia quedó representada por ${grouped.representative}.`;
      }
      return `Genome Engine sí pudo evaluarla. Quedó ${grouped.rawRank}.ª entre fichas y ${grouped.familyRank}.ª tras elegir una pieza por familia.`;
    }
    if (plan.rank) {
      return `La firma del plan también pudo evaluarla. Su mejor ventana abarca los ordinales ${plan.ordinals.join("–")} y quedó en el puesto ${plan.rank}.`;
    }
    if (plan.status === "menos_de_26_colgantes") {
      return `La firma del plan exige 26 colgantes por ventana. La ficha más larga de esta pieza tiene ${plan.maxCords}.`;
    }
    if (plan.status === "faltan_valores_disponibles") {
      return `La firma del plan encontró ${plan.consecutive} ventanas de 26 ordinales, todas con al menos un valor puntuable ausente o inválido.`;
    }
    if (plan.status === "faltan_colores_completos") {
      return "Las ventanas con valores completos quedan fuera de la firma del plan por su cobertura cromática.";
    }
    return "La pieza queda fuera de la firma del plan al aplicar el requisito de 26 ordinales únicos y consecutivos.";
  }

  function initRankings(openExplorer) {
    const planTop = new Set(data.candidates.slice(0, 5).map((candidate) => candidate.qu));
    const overlap = genome.candidates.slice(0, 5).filter((candidate) => planTop.has(candidate.qu)).length;
    byId("top-overlap").textContent = `${overlap} de 5`;
    byId("eligibility-summary").textContent =
      `La firma del plan evalúa ${data.evaluated} quipus. Genome Engine evalúa ${genome.eligibleRecords} fichas y retiene ${genome.families} familias. Comparten ${genome.sharedEligible} quipus evaluables.`;
    byId("plan-weights").textContent =
      `${percentage.format(data.weight)} proporciones de los seis componentes y ${percentage.format(1 - data.weight)} repeticiones y cambios de color.`;
    byId("genome-weights").textContent = Object.entries(genome.weights)
      .map(([key, weight]) => `${percentage.format(weight)} ${dimensionNames[key].toLowerCase()}`).join(" · ");
    const grouped = genome.beforeFamilies
      .map((row, index) => ({ ...row, rank: index + 1 }))
      .filter((row) => row.qu !== row.representative);
    if (grouped.length) {
      const groupedByLeader = new Map();
      for (const row of grouped) {
        const entries = groupedByLeader.get(row.representative) || [];
        entries.push(row);
        groupedByLeader.set(row.representative, entries);
      }
      const examples = [...groupedByLeader.entries()].map(([leader, rows]) => {
        const entries = rows.map((row) => `${row.qu} (${row.rank}.º)`).join(" y ");
        return `Antes de agrupar, ${entries} estaban en el top 5. ${leader} representa a su familia.`;
      });
      byId("family-example").textContent = examples.join(" ");
    }
    byId("family-example").hidden = !grouped.length;

    const entries = [];
    for (const [key, method] of Object.entries(methods)) {
      const card = element("article", undefined, "surface ranking method-ranking");
      const list = element("ol");
      card.append(element("h3", method.label), list);
      method.candidates.slice(0, 5).forEach((candidate) => {
        const button = rankButton(candidate);
        const item = element("li");
        item.append(button);
        list.append(item);
        const entry = { key, candidate, button };
        entries.push(entry);
        button.addEventListener("click", () => select(entry));
      });
      byId("method-rankings").append(card);
    }
    let active;

    function select(entry) {
      active = entry;
      entries.forEach(({ button }) => button.setAttribute("aria-pressed", String(button === active.button)));
      const { key, candidate } = entry;
      byId("cross-origin").textContent = `Puesto ${candidate.rank} · ${methods[key].label}`;
      byId("cross-title").textContent = `${candidate.qu} en ambos métodos`;
      byId("cross-window").textContent = `${candidate.kh} · ordinales ${ordinalRange(candidate)} en este método`;
      byId("cross-reading").textContent = crossReading(key, candidate);
    }
    byId("cross-open").addEventListener("click", () => openExplorer(active.key, active.candidate.rank));
    select(entries[5]);
  }

  function initGenomeCut(openExplorer) {
    const [left, right] = genome.candidates.slice(4);
    byId("genome-cut-people").textContent = `${left.qu} (${left.kh}) y ${right.qu} (${right.kh})`;
    byId("genome-score-delta").textContent = scoreFormat.format(left.score - right.score);

    const table = byId("genome-cut-table");
    const header = element("tr");
    ["Dimensión", "Peso", left.qu, right.qu, "Diferencia ponderada"].forEach((label) => {
      const cell = element("th", label);
      cell.scope = "col";
      header.append(cell);
    });
    table.tHead.append(header);
    const contributions = Object.entries(genome.weights).map(([key, weight]) => {
      const difference = weight * (left.dimensions[key] - right.dimensions[key]);
      const row = element("tr");
      const heading = element("th", dimensionNames[key]);
      heading.scope = "row";
      row.append(heading,
        element("td", percentage.format(weight)),
        element("td", percentage.format(left.dimensions[key])),
        element("td", percentage.format(right.dimensions[key])),
        element("td", (difference >= 0 ? "+" : "") + scoreFormat.format(difference)));
      table.tBodies[0].append(row);
      return { key, difference };
    });
    const largest = [...contributions].sort((a, b) => b.difference - a.difference)[0];
    byId("genome-cut-summary").textContent =
      `${left.qu} obtiene su mayor ventaja en ${dimensionNames[largest.key].toLowerCase()} (${scoreFormat.format(largest.difference)}).`;

    byId("genome-cut-fifth").addEventListener("click", () => openExplorer("genome", 5));
    byId("genome-cut-sixth").addEventListener("click", () => openExplorer("genome", 6));
    const selector = byId("cut-method");
    selector.addEventListener("change", () => {
      const useGenome = selector.value === "genome";
      byId("plan-cut").hidden = useGenome;
      byId("genome-cut").hidden = !useGenome;
    });
  }

  function initComparison() {
    const pair = [fifth, sixth];
    const scale = geometryScale(pair);
    const weights = [data.weight, 1 - data.weight];
    const deltas = [
      weights[0] * (fifth.numeric - sixth.numeric),
      weights[1] * (fifth.chromatic - sixth.chromatic),
    ];
    byId("compare-summary").textContent = `${fifth.qu} avanza por ajuste numérico. ${sixth.qu} recupera mejor el patrón cromático.`;
    byId("score-delta").textContent = scoreFormat.format(fifth.score - sixth.score);

    ["Valores", "Color"].forEach((label, i) => {
      const block = element("div", undefined, "contribution" + (deltas[i] < 0 ? " negative" : ""));
      const difference = (deltas[i] >= 0 ? "+" : "") + scoreFormat.format(deltas[i]);
      block.append(element("span", `${label} · peso ${percentage.format(weights[i])}`), element("strong", difference));
      byId("contributions").append(block);
    });

    const picker = byId("compare-position");
    for (let i = 0; i < windowSize; i++) {
      const option = element("option", String(i + 1));
      option.value = String(i + 1);
      picker.append(option);
    }

    const cards = pair.map((candidate) => {
      const card = element("article", undefined, "pair-card");
      const lead = element("p", `Puesto ${candidate.rank} · ${candidate.kh}`, "muted");
      const name = element("strong", candidate.qu);
      const score = element("p", `Puntaje ${scoreFormat.format(candidate.score)}`, "muted");
      const board = element("div", undefined, "board-scroll");
      const details = element("div");
      card.append(lead, name, score, board, details);
      byId("compare-cards").append(card);
      return { details, update: cordBoard(board, candidate, scale, selectPosition, true) };
    });

    function selectPosition(index) {
      picker.value = String(index + 1);
      cards.forEach(({ details, update }, i) => {
        update(index, true);
        renderCord(details, pair[i], index);
      });
    }

    const table = byId("share-table");
    const head = element("tr");
    ["Posiciones", "Huánuco", fifth.qu, sixth.qu].forEach((label) => {
      const cell = element("th", label);
      cell.scope = "col";
      head.append(cell);
    });
    table.tHead.append(head);
    data.sections.forEach((section, i) => {
      const row = element("tr");
      const range = section.start === section.end ? section.start : `${section.start}–${section.end}`;
      const label = element("th", `${section.name} · ${range}`);
      label.scope = "row";
      row.append(label);
      for (const share of [section.reference, fifth.shares[i], sixth.shares[i]]) {
        const cell = element("td");
        const value = element("span", undefined, "share-value");
        const bar = element("i");
        bar.setAttribute("aria-hidden", "true");
        bar.style.setProperty("--share", share);
        value.append(bar, element("span", percentage.format(share)));
        cell.append(value);
        row.append(cell);
      }
      table.tBodies[0].append(row);
    });
    const list = (cuts) => cuts.length ? cuts.join(", ") : "—";
    byId("compare-cuts").textContent =
      `Cortes coincidentes con Huánuco · ${fifth.qu} tras ${list(fifth.modelCuts)} y ${sixth.qu} tras ${list(sixth.modelCuts)}. Los cortes se revisan fuera del puntaje.`;
    picker.addEventListener("change", () => selectPosition(Number(picker.value) - 1));
    selectPosition(0);
  }

  function initPermutations() {
    const { scores, tolerance } = data.null;
    const observed = fifth.score;
    const meets = (value) => value >= observed - tolerance;
    const atLeast = scores.filter(meets).length;
    const p = (1 + atLeast) / (1 + scores.length);
    const steps = 24;
    const start = Math.floor(Math.min(observed, ...scores) * 1000) / 1000;
    const stop = Math.max(start + 0.001, Math.ceil(Math.max(observed, ...scores) * 1000) / 1000);
    const position = (score) => `${100 * (score - start) / (stop - start)}%`;
    const bins = Array.from({ length: steps }, () => []);
    scores.forEach((score, index) => {
      const bin = Math.min(steps - 1, Math.floor(steps * (score - start) / (stop - start)));
      bins[bin].push(index);
    });

    const maxCount = Math.max(...bins.map((bin) => bin.length));
    const ceiling = Math.ceil(maxCount / 20) * 20;
    const chartBars = byId("chart-bars");
    chartBars.style.setProperty("--bins", steps);
    bins.forEach((bin, index) => {
      const tail = bin.filter((replica) => meets(scores[replica])).length;
      const button = element("button", undefined, "histogram-bin");
      button.type = "button";
      button.disabled = bin.length === 0;
      if (bin.length) {
        const from = start + (stop - start) * index / steps;
        const to = start + (stop - start) * (index + 1) / steps;
        button.title = `${pFormat.format(from)}–${pFormat.format(to)} · ${bin.length} réplicas`;
        button.setAttribute("aria-label", button.title);
        button.style.setProperty("--height", `${100 * bin.length / ceiling}%`);
        const parts = [["bin-lower", bin.length - tail], ["bin-tail", tail]];
        for (const [className, count] of parts) {
          const part = element("span", undefined, className);
          part.style.height = `${100 * count / bin.length}%`;
          button.append(part);
        }
        button.addEventListener("click", () => selectReplica(bin[0]));
      }
      chartBars.append(button);
    });
    byId("chart-scale").replaceChildren(...[ceiling, ceiling / 2, 0].map((value) => element("span", integer.format(value))));
    const ticks = [start, (start + stop) / 2, stop];
    byId("chart-axis").replaceChildren(...ticks.map((tick) => element("span", pFormat.format(tick))));
    byId("observed-marker").style.left = position(observed);
    definitions(byId("perm-stats"), [
      ["Quinto puesto observado", scoreFormat.format(observed)],
      ["Réplicas que igualan o superan", `${integer.format(atLeast)} de ${integer.format(scores.length)}`],
      ["Valor p global", pFormat.format(p)],
    ]);
    byId("p-formula").textContent =
      `(1 + ${integer.format(atLeast)}) / (1 + ${integer.format(scores.length)}) = ${pFormat.format(p)}`;
    byId("perm-interpretation").textContent =
      `El ${percentage.format(atLeast / scores.length)} de las réplicas alcanzó el corte observado. El contraste deja el ranking como evidencia exploratoria.`;

    const slider = byId("replica-slider");
    const quick = byId("replica-tail");
    const firstTail = scores.findIndex(meets);
    slider.max = String(scores.length);
    quick.disabled = firstTail < 0;
    slider.addEventListener("input", () => selectReplica(Number(slider.value) - 1));
    quick.addEventListener("click", () => selectReplica(firstTail));

    function selectReplica(index) {
      const value = scores[index];
      const disposition = meets(value) ? "Iguala o supera el observado." : "Queda por debajo del observado.";
      slider.value = String(index + 1);
      slider.setAttribute("aria-valuetext", `Réplica ${index + 1} de ${scores.length}`);
      byId("replica-number").textContent = `${integer.format(index + 1)} / ${integer.format(scores.length)}`;
      byId("replica-reading").textContent = `Quinto puntaje ${scoreFormat.format(value)}. ${disposition}`;
      byId("replica-marker").style.left = position(value);
    }
    selectReplica(0);
  }

  byId("total-quipus").textContent = integer.format(data.evaluated);
  byId("total-windows").textContent = integer.format(data.windows);
  byId("total-permutations").textContent = integer.format(data.null.scores.length);
  initTabs();
  const openExplorer = initExplorer();
  initRankings(openExplorer);
  initComparison();
  initGenomeCut(openExplorer);
  byId("local-test-reading").textContent =
    "Genome Engine mezcla valores por ficha y conserva colores, grupos y faltantes. " +
    `Tras ${integer.format(genome.permutations)} permutaciones por ficha y la corrección de Benjamini–Yekutieli, ` +
    `${genome.significant} de ${genome.eligibleRecords} alineamientos quedan bajo el umbral de 0,05.`;
  initPermutations();
  byId("workspace").hidden = false;
})();
