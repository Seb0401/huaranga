(() => {
  "use strict";

  const data = window.huarangaData;
  const byId = (id) => document.getElementById(id);

  if (!data || data.candidates?.length !== 6 || !data.null?.scores.length) {
    byId("data-error").hidden = false;
    return;
  }

  const integer = new Intl.NumberFormat("es-CO");
  const percentage = new Intl.NumberFormat("es-CO", { style: "percent", maximumFractionDigits: 2 });
  const scoreFormat = new Intl.NumberFormat("es-CO", { minimumFractionDigits: 6, maximumFractionDigits: 6 });
  const pFormat = new Intl.NumberFormat("es-CO", { maximumFractionDigits: 4 });
  const transition = { R: "Repite", C: "Cambia" };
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
    const bands = [...data.sections, { name: "—", start: 22, end: 24 }]
      .sort((left, right) => left.start - right.start);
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
          ArrowRight: Math.min(windowSize - 1, index + 1),
          Home: 0,
          End: windowSize - 1,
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

  function renderCord(container, cord) {
    const id = element("p", cord.id, "cord-id");
    const facts = element("dl", undefined, "inspect-grid");
    definitions(facts, [
      ["Ordinal registrado", integer.format(cord.ordinal)],
      ["Sección del modelo", cord.section || "Fuera de la suma"],
      ["Aporte", cord.share === null ? "—" : percentage.format(cord.share)],
      ["Subsidiarias directas", integer.format(cord.children)],
    ]);
    const comparison = cord.transition
      ? `Color hacia la siguiente cuerda · ${transition[cord.transition]} en la ficha / ${transition[cord.modelTransition].toLowerCase()} en Huánuco.`
      : "El par con la siguiente cuerda queda fuera del análisis cromático.";
    const cut = cord.cut ? " Hay un corte de grupo después de esta cuerda." : "";
    const context = cord.position === windowSize ? "Aquí termina la ventana evaluada." : comparison;
    container.replaceChildren(id, facts, element("p", context + cut, "muted cord-context"));
  }

  function initExplorer() {
    const candidates = data.candidates.slice(0, 5);
    const scale = Math.max(...candidates.flatMap((hit) => hit.cords.map((cord) => cord.share || 0)));
    const buttons = [];
    const board = byId("explore-board");
    const previous = byId("cord-prev");
    const next = byId("cord-next");
    let selected = 0;
    let current = candidates[0];
    let updateBoard;

    function selectCord(index) {
      selected = index;
      const cord = current.cords[index];
      updateBoard(index, true);
      byId("cord-position").textContent = `${cord.position} de ${windowSize}`;
      previous.disabled = index === 0;
      next.disabled = index === windowSize - 1;
      renderCord(byId("explore-detail"), cord);
    }

    function selectCandidate(index) {
      current = candidates[index];
      buttons.forEach((button, i) => button.setAttribute("aria-pressed", String(i === index)));
      byId("record-rank").textContent = `Puesto ${current.rank} de 5`;
      byId("record-title").textContent = current.qu;
      const first = current.cords[0].ordinal;
      const last = current.cords.at(-1).ordinal;
      byId("record-meta").textContent = `${current.kh} · ordinales ${first}–${last} · ${current.windows} ventanas evaluadas`;
      definitions(byId("record-scores"), [
        ["Puntaje", scoreFormat.format(current.score)],
        ["Valores", percentage.format(current.numeric)],
        ["Color", percentage.format(current.chromatic)],
      ]);
      byId("record-link").href = "../results/fichas.md#" + current.qu.toLowerCase();
      updateBoard = cordBoard(board, current, scale, selectCord);
      board.scrollLeft = 0;
      selectCord(0);
    }

    candidates.forEach((candidate, index) => {
      const button = element("button");
      button.type = "button";
      const position = element("span", String(candidate.rank).padStart(2, "0"), "rank-position");
      const title = element("span", candidate.qu, "rank-title");
      title.append(element("small", candidate.kh, "rank-kh"));
      button.append(position, title, element("span", scoreFormat.format(candidate.score), "rank-score"));
      button.addEventListener("click", () => selectCandidate(index));
      const item = element("li");
      item.append(button);
      byId("ranking-list").append(item);
      buttons.push(button);
    });
    previous.addEventListener("click", () => selectCord(Math.max(0, selected - 1)));
    next.addEventListener("click", () => selectCord(Math.min(windowSize - 1, selected + 1)));
    selectCandidate(0);
  }

  function initComparison() {
    const pair = [fifth, sixth];
    const scale = Math.max(...pair.flatMap((hit) => hit.cords.map((cord) => cord.share || 0)));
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
        renderCord(details, pair[i].cords[index]);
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
  initExplorer();
  initComparison();
  initPermutations();
  byId("workspace").hidden = false;
})();
