import { navigate } from "astro:transitions/client";
import type { Art, Region } from "../data/world-map";
type View = { k: number; x: number; y: number };
type MapData = {
  baseMap: { preview: string; src: string; grid: number[] };
  regions: Region[];
};
let dispose: (() => void) | undefined;
let mountedRoot: HTMLElement | undefined;

/** One controller per Astro page; remove global listeners and observers on navigation. */
function mount() {
  const root = document.querySelector<HTMLElement>("[data-world-map]");
  if (root && root === mountedRoot) return;
  dispose?.();
  if (!root) return;
  mountedRoot = root;
  const controller = new AbortController();
  const { signal } = controller;
  const q = <T extends HTMLElement = HTMLElement>(s: string) =>
    root.querySelector<T>(s)!;
  const data: MapData = JSON.parse(q("[data-map-data]").textContent!);
  const regions = data.regions;
  const labelSizes = new Map<HTMLElement, { w: number; h: number }>();
  const byId = new Map(regions.map((r) => [r.id, r]));
  const stage = q("[data-map-stage]");
  const painting = q("[data-painting]");
  const panel = q("[data-panel]");
  const content = q("[data-panel-content]");
  const lightbox = q<HTMLDialogElement>("[data-lightbox]");
  const pins = [...root.querySelectorAll<HTMLButtonElement>("[data-pin]")];
  // Keep static fragment targets; once mounted, the controller owns region URLs.
  for (const pin of pins) pin.id = "wm-pin-" + pin.dataset.pin;
  const lists = [
    ...root.querySelectorAll<HTMLButtonElement>("[data-map-list]"),
  ];
  const [MW, MH] = data.baseMap.grid;
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const labels = {
    built: "Built",
    partial: "Partial",
    horizon: "Horizon only",
    unbuilt: "Unbuilt",
    idea: "Idea",
  };
  const kinds = { concept: "Concept art", "in-game": "In-game" };
  let view: View = { k: 1, x: 0, y: 0 };
  let selected: Region | undefined;
  let tab = "all";
  let animation = 0;
  let fullRequested = false;
  let overviewMode: boolean | undefined;
  let lastTrigger: HTMLElement | undefined;
  let lightTrigger: HTMLElement | undefined;
  let lightIndex = 0;
  let lightRegion: Region | undefined;
  const pointers = new Map<number, { x: number; y: number }>();
  let moved = false;
  let gestureOrigin = { x: 0, y: 0 };
  let suppressClickUntil = 0;
  let prior: { x: number; y: number; distance: number } | undefined;
  const minK = () => Math.min(stage.clientWidth / MW, stage.clientHeight / MH);
  const narrow = () => matchMedia("(max-width: 719px)").matches;
  const available = () => ({
    w: stage.clientWidth - (selected && !narrow() ? 385 : 0),
    h: stage.clientHeight * (selected && narrow() ? 0.44 : 1),
  });
  function clamp(v: View): View {
    const k = Math.max(minK(), Math.min(v.k, minK() * 8));
    const { w, h } = available();
    return {
      k,
      x:
        MW * k <= w ? (w - MW * k) / 2 : Math.min(0, Math.max(w - MW * k, v.x)),
      y:
        MH * k <= h ? (h - MH * k) / 2 : Math.min(0, Math.max(h - MH * k, v.y)),
    };
  }
  // Keep the approved pin positions while moving crowded labels into clear space.
  function placeLabels() {
    type Box = { x: number; y: number; w: number; h: number };
    const { w, h } = available();
    const visible = pins.filter((p) => !p.hidden);
    const points = visible.map((p) => {
      const dot = p.querySelector<HTMLElement>(".wm-dot")!;
      // Rotated diamonds are wider than circles; reserve their outline as well.
      const shape =
        dot.offsetWidth * (p.classList.contains("wm-unbuilt") ? Math.SQRT2 : 1);
      const radius =
        shape / 2 +
        (p.classList.contains("wm-basis-canon")
          ? 2
          : p.classList.contains("wm-unbuilt")
            ? 6
            : 4);
      return {
        x: parseFloat(p.style.left),
        y: parseFloat(p.style.top),
        radius,
      };
    });
    const occupied: Box[] = ["[data-zoom-label]", ".wm-controls"].map(
      (selector) => {
        const node = q(selector);
        return {
          x: node.offsetLeft - 4,
          y: node.offsetTop - 4,
          w: node.offsetWidth + 8,
          h: node.offsetHeight + 8,
        };
      },
    );
    const overlaps = (a: Box, b: Box) =>
      a.x < b.x + b.w + 4 &&
      a.x + a.w + 4 > b.x &&
      a.y < b.y + b.h + 3 &&
      a.y + a.h + 3 > b.y;
    visible.sort(
      (a, b) =>
        Number(b.dataset.pin === selected?.id) -
          Number(a.dataset.pin === selected?.id) ||
        (overviewMode
          ? Number(b.dataset.pin === "havenwood") -
              Number(a.dataset.pin === "havenwood") ||
            (byId.get(b.dataset.pin!)!.mobileLabel?.length ?? 0) -
              (byId.get(a.dataset.pin!)!.mobileLabel?.length ?? 0)
          : 0),
    );
    for (const pin of visible) {
      const label = pin.querySelector<HTMLElement>(".wm-pin-label")!;
      const leader = pin.querySelector<HTMLElement>(".wm-label-leader")!;
      const x = parseFloat(pin.style.left),
        y = parseFloat(pin.style.top);
      leader.style.width = "0";
      label.style.visibility =
        x < 8 || y < 8 || x > w - 8 || y > h - 8 ? "hidden" : "";
      let size = labelSizes.get(label);
      if (!size) {
        size = { w: label.offsetWidth, h: label.offsetHeight };
        if (size.w && size.h) labelSizes.set(label, size);
      }
      const lw = size.w,
        lh = size.h;
      if (!lw || !lh || label.style.visibility === "hidden") continue;
      const preferred = byId.get(pin.dataset.pin!)!.label;
      const directions = [
        preferred,
        ...["l", "r", "t", "b"].filter((d) => d !== preferred),
      ];
      let chosen: Box | undefined;
      for (const gap of overviewMode
        ? [10, 14, 18, 25, 32, 42]
        : [10, 14, 18, 25, 42, 62, 85]) {
        for (const direction of directions) {
          for (const slide of overviewMode
            ? [0, -12, 12, -24, 24, -36, 36, -44, 44]
            : [0, -22, 22, -44, 44]) {
            const b = {
              x:
                x +
                (direction === "l"
                  ? -gap - lw
                  : direction === "r"
                    ? gap
                    : -lw / 2 + slide),
              y:
                y +
                (direction === "t"
                  ? -gap - lh
                  : direction === "b"
                    ? gap
                    : -lh / 2 + slide),
              w: lw,
              h: lh,
            };
            if (
              b.x < (overviewMode ? 1 : 5) ||
              b.y < (overviewMode ? 1 : 5) ||
              b.x + lw > w - (overviewMode ? 1 : 5) ||
              b.y + lh > h - (overviewMode ? 1 : 5) ||
              occupied.some((o) => overlaps(b, o)) ||
              points.some((p) =>
                overlaps(b, {
                  x: p.x - p.radius,
                  y: p.y - p.radius,
                  w: p.radius * 2,
                  h: p.radius * 2,
                }),
              )
            )
              continue;
            chosen = b;
            break;
          }
          if (chosen) break;
        }
        if (chosen) break;
      }
      if (!chosen) {
        label.style.visibility = "hidden";
        continue;
      }
      occupied.push(chosen);
      label.style.cssText += `;left:${(narrow() ? 44 : 40) / 2 + chosen.x - x}px;top:${(narrow() ? 44 : 40) / 2 + chosen.y - y}px;right:auto;bottom:auto;transform:none`;
      const dx = chosen.x + lw / 2 - x,
        dy = chosen.y + lh / 2 - y;
      leader.style.width = Math.hypot(dx, dy) + "px";
      leader.style.transform = `rotate(${Math.atan2(dy, dx)}rad)`;
    }
  }
  function draw() {
    painting.style.transform = `translate(${view.x}px,${view.y}px) scale(${view.k})`;
    const zoom = view.k / minK();
    q("[data-zoom-label]").textContent = zoom.toFixed(1) + "×";
    stage.dataset.zoom = zoom.toFixed(3);
    stage.classList.toggle("is-deep", zoom > 3.2);
    stage.classList.toggle("is-zoomed", zoom > 1.2);
    const overview = narrow() && !selected && zoom <= 1.2;
    stage.classList.toggle("is-mobile-overview", overview);
    if (overview !== overviewMode) {
      overviewMode = overview;
      labelSizes.clear();
      for (const pin of pins) {
        const r = byId.get(pin.dataset.pin!)!;
        const spokenName =
          overview && r.mobileLabel && r.mobileLabel !== r.name
            ? r.mobileLabel + ", " + r.name
            : r.name;
        pin.setAttribute(
          "aria-label",
          `${spokenName}, ${labels[r.status]}, ${r.basis === "canon" ? "canon" : r.basis + ", not canon"}`,
        );
        pin.querySelector(".wm-pin-label")!.textContent =
          (overview && r.mobileLabel ? r.mobileLabel : r.name) +
          (r.basis !== "canon" ? " *" : "");
      }
    }
    for (const pin of pins) {
      const r = byId.get(pin.dataset.pin!)!;
      pin.style.left = r.map.x * view.k + view.x + "px";
      pin.style.top = r.map.y * view.k + view.y + "px";
      pin.hidden = Boolean(r.parent && zoom <= r.showFromZoom);
      pin.setAttribute("aria-pressed", String(selected?.id === r.id));
    }
    placeLabels();
    if (zoom > 1.3 && !fullRequested) {
      fullRequested = true;
      const full = q<HTMLImageElement>("[data-full-map]");
      full.addEventListener(
        "load",
        () => {
          full.hidden = false;
        },
        { once: true, signal },
      );
      full.src = data.baseMap.src;
    }
  }
  function setView(next: View, glide = false) {
    cancelAnimationFrame(animation);
    const target = clamp(next);
    if (!glide || reduced.matches) {
      view = target;
      draw();
      return;
    }
    const from = { ...view };
    const start = performance.now();
    function frame(now: number) {
      const t = Math.min(1, (now - start) / 280);
      const ease = 1 - (1 - t) ** 3;
      view = {
        k: from.k + (target.k - from.k) * ease,
        x: from.x + (target.x - from.x) * ease,
        y: from.y + (target.y - from.y) * ease,
      };
      draw();
      if (t < 1) animation = requestAnimationFrame(frame);
    }
    animation = requestAnimationFrame(frame);
  }
  function fly(r: Region, mult?: number) {
    const k = mult
      ? minK() * mult
      : Math.max(view.k, minK() * (r.parent ? 6 : narrow() ? 5 : 2.4));
    const { w, h } = available();
    setView({ k, x: w / 2 - r.map.x * k, y: h / 2 - r.map.y * k }, true);
  }
  function fit() {
    setView({ k: minK(), x: 0, y: 0 });
  }
  function zoom(
    factor: number,
    cx = available().w / 2,
    cy = available().h / 2,
  ) {
    const k = Math.max(minK(), Math.min(view.k * factor, minK() * 8));
    setView({
      k,
      x: cx - ((cx - view.x) * k) / view.k,
      y: cy - ((cy - view.y) * k) / view.k,
    });
  }
  function el<K extends keyof HTMLElementTagNameMap>(
    tag: K,
    text?: string,
    cls?: string,
  ) {
    const node = document.createElement(tag);
    if (text) node.textContent = text;
    if (cls) node.className = cls;
    return node;
  }
  function button(text: string, action: () => void, cls = "wm-chip") {
    const b = el("button", text, cls);
    b.type = "button";
    b.addEventListener("click", action);
    return b;
  }
  function tag(kind: Art["kind"]) {
    const t = el("span", kinds[kind], "wm-art-tag");
    t.dataset.kind = kind;
    return t;
  }
  function artButton(art: Art, r: Region) {
    const b = button(
      "",
      () => openLight(r, r.art.indexOf(art), b),
      "wm-art-button",
    );
    b.setAttribute("aria-label", "Expand " + art.caption);
    const img = el("img");
    img.loading = "lazy";
    img.src = art.thumbnail;
    img.width = art.width;
    img.height = art.height;
    img.alt = art.caption;
    img.loading = "lazy";
    img.decoding = "async";
    const caption = el("span", undefined, "wm-art-caption");
    caption.append(
      tag(art.kind),
      el("span", art.caption, "wm-art-description"),
    );
    b.append(img, caption);
    return b;
  }
  function empty(text: string) {
    return el("p", text, "wm-empty");
  }
  function renderPanel() {
    if (!selected) return;
    const r = selected;
    content.replaceChildren();
    q("[data-region-title]").textContent = r.name;
    q("[data-region-location]").textContent = r.continent + " · " + r.act;
    const badges = el("div", undefined, "wm-badges");
    badges.append(
      el("span", labels[r.status], "wm-badge"),
      el(
        "span",
        r.basis === "canon"
          ? "Canon"
          : r.basis === "idea"
            ? "Idea, not canon"
            : "Proposal, not canon",
        "wm-badge wm-badge-" + r.basis,
      ),
    );
    content.append(badges, el("p", r.weather.join(" · "), "wm-weather"));
    const concepts = r.art.filter((a) => a.kind === "concept"),
      game = r.art.filter((a) => a.kind === "in-game");
    const tabs = el("div", undefined, "wm-art-tabs");
    tabs.setAttribute("role", "tablist");
    tabs.setAttribute("aria-label", "Art type");
    for (const [key, name, count] of [
      ["all", "All", r.art.length],
      ["concept", "Concept art", concepts.length],
      ["in-game", "In-game", game.length],
    ] as const) {
      const b = button(`${name} (${count})`, () => {
        tab = key;
        renderPanel();
        content
          .querySelector<HTMLButtonElement>(`[data-art-tab="${key}"]`)
          ?.focus();
      });
      b.dataset.artTab = key;
      b.id = "wm-tab-" + key;
      b.setAttribute("role", "tab");
      b.setAttribute("aria-selected", String(tab === key));
      b.setAttribute("aria-controls", "wm-gallery");
      b.tabIndex = tab === key ? 0 : -1;
      tabs.append(b);
    }
    tabs.addEventListener("keydown", (e) => {
      const keys = ["all", "concept", "in-game"];
      const current = keys.indexOf(tab);
      let next: number;
      if (e.key === "ArrowRight") next = (current + 1) % 3;
      else if (e.key === "ArrowLeft") next = (current + 2) % 3;
      else if (e.key === "Home") next = 0;
      else if (e.key === "End") next = 2;
      else return;
      e.preventDefault();
      tab = keys[next];
      renderPanel();
      content
        .querySelector<HTMLButtonElement>(`[data-art-tab="${tab}"]`)
        ?.focus();
    });
    content.append(tabs);
    const gallery = el("div", undefined, "wm-gallery");
    gallery.id = "wm-gallery";
    gallery.setAttribute("role", "tabpanel");
    gallery.setAttribute("aria-labelledby", "wm-tab-" + tab);
    if (r.captureNote && game.length)
      gallery.append(empty(r.captureNote));
    if (r.status === "horizon")
      gallery.append(
        empty("In-game: horizon only, no playable area built yet."),
      );
    else if (!game.length)
      gallery.append(
        empty(
          r.status === "unbuilt" || r.status === "idea"
            ? "In-game: not built yet."
            : "In-game: built, but no capture added yet.",
        ),
      );
    if ((tab === "all" || tab === "concept") && r.conceptNote)
      gallery.append(empty(r.conceptNote));
    let pictures = tab === "all" ? r.art : r.art.filter((a) => a.kind === tab);
    if (tab === "all" && concepts.length && game.length) {
      gallery.append(
        el("p", "Concept vs. in-game", "wm-comparison-heading"),
        artButton(concepts[0], r),
        artButton(game[0], r),
      );
      pictures = pictures.filter((a) => a !== concepts[0] && a !== game[0]);
      if (pictures.length)
        gallery.append(el("p", "More art", "wm-comparison-heading"));
    }
    if (
      (tab === "all" || tab === "concept") &&
      !concepts.length &&
      !r.conceptNote
    )
      gallery.append(empty("Concept art: none found."));
    for (const art of pictures) gallery.append(artButton(art, r));
    content.append(gallery, el("p", r.blurb));
    if (r.note) content.append(el("p", r.note, "wm-note"));
    if (game.length)
      content.append(
        el(
          "p",
          "In-game captures record internal checkpoints. They do not establish final painting match or Nic’s play acceptance.",
          "wm-note",
        ),
      );
    if (r.id === "osnis") {
      const zones = el("div", undefined, "wm-zones");
      zones.append(
        el("p", "The six Osnis zones · visible beyond 3.2×", "wm-zones-label"),
      );
      for (const zone of regions.filter((z) => z.parent === r.id))
        zones.append(
          button(zone.name, () => select(zone, q("[data-close-panel]"))),
        );
      content.append(zones);
    }
    const actions = el("div", undefined, "wm-panel-actions");
    actions.append(
      button("Zoom to " + r.name, () =>
        fly(r, r.parent ? 6 : r.id === "osnis" ? 5 : 3.2),
      ),
    );
    if (r.parent)
      actions.append(
        button("Back to Osnis", () =>
          select(byId.get(r.parent!)!, q("[data-close-panel]")),
        ),
      );
    const link = el("a", "Link to this place");
    link.href = "#map-" + r.id;
    actions.append(link);
    content.append(actions);
  }
  function select(r: Region, trigger?: HTMLElement, updateHistory = true) {
    selected = r;
    tab = "all";
    lastTrigger = trigger ?? pins.find((p) => p.dataset.pin === r.id);
    stage.classList.add("has-selection");
    panel.hidden = false;
    panel.scrollTop = 0;
    renderPanel();
    for (const b of lists)
      b.setAttribute("aria-pressed", String(b.dataset.mapList === r.id));
    if (updateHistory && location.hash !== "#map-" + r.id)
      void navigate("#map-" + r.id);
    fly(r);
    q<HTMLButtonElement>("[data-close-panel]").focus({ preventScroll: true });
    if (narrow())
      stage.scrollIntoView({
        block: "nearest",
        behavior: reduced.matches ? "instant" : "smooth",
      });
  }
  function closePanel(updateHistory = true) {
    if (!selected) return;
    let pin = pins.find((p) => p.dataset.pin === selected!.id);
    if (pin?.hidden && selected.parent)
      pin = pins.find((p) => p.dataset.pin === selected!.parent);
    selected = undefined;
    panel.hidden = true;
    stage.classList.remove("has-selection");
    for (const b of lists) b.setAttribute("aria-pressed", "false");
    if (updateHistory && location.hash.startsWith("#map-"))
      history.replaceState(
        history.state,
        "",
        location.pathname + location.search,
      );
    setView(view);
    (lastTrigger?.isConnected &&
    !lastTrigger.hidden &&
    lastTrigger.getClientRects().length &&
    !panel.contains(lastTrigger)
      ? lastTrigger
      : (pin ?? stage)
    )?.focus({ preventScroll: true });
  }
  function renderLight() {
    const r = lightRegion!;
    const art = r.art[lightIndex];
    q("[data-lightbox-title]").textContent = r.name;
    const img = q<HTMLImageElement>("[data-lightbox-image]");
    img.style.visibility = "hidden";
    img.onload = () => {
      img.style.visibility = "visible";
    };
    img.src = art.src;
    if (img.complete && img.naturalWidth) img.style.visibility = "visible";
    img.alt = art.caption;
    img.width = art.width;
    img.height = art.height;
    q("[data-lightbox-kind]").textContent = kinds[art.kind];
    q("[data-lightbox-kind]").dataset.kind = art.kind;
    q("[data-lightbox-caption]").textContent = art.caption;
    q("[data-lightbox-count]").textContent =
      `${lightIndex + 1} of ${r.art.length}`;
    const choices = q("[data-lightbox-kinds]");
    const focusedKind = choices.contains(document.activeElement)
      ? (document.activeElement as HTMLElement).dataset.jumpKind
      : undefined;
    choices.replaceChildren();
    for (const kind of ["concept", "in-game"] as const) {
      const index = r.art.findIndex((a) => a.kind === kind);
      if (index < 0) continue;
      const b = button(kinds[kind], () => {
        lightIndex = index;
        renderLight();
      });
      b.dataset.jumpKind = kind;
      b.setAttribute("aria-pressed", String(art.kind === kind));
      choices.append(b);
      if (focusedKind === kind) b.focus({ preventScroll: true });
    }
  }
  function openLight(r: Region, index: number, trigger: HTMLElement) {
    lightRegion = r;
    lightIndex = index;
    lightTrigger = trigger;
    renderLight();
    lightbox.showModal();
    q<HTMLButtonElement>("[data-close-lightbox]").focus();
  }
  function closeLight() {
    lightbox.close();
    lightRegion = undefined;
    const image = q<HTMLImageElement>("[data-lightbox-image]");
    image.onload = null;
    image.removeAttribute("src");
    lightTrigger?.focus({ preventScroll: true });
  }
  function nextImage(delta: number) {
    if (lightRegion) {
      lightIndex =
        (lightIndex + delta + lightRegion.art.length) % lightRegion.art.length;
      renderLight();
    }
  }
  q("[data-close-lightbox]").addEventListener("click", closeLight, { signal });
  q("[data-prev]").addEventListener("click", () => nextImage(-1), { signal });
  q("[data-next]").addEventListener("click", () => nextImage(1), { signal });
  lightbox.addEventListener(
    "cancel",
    (e) => {
      e.preventDefault();
      closeLight();
    },
    { signal },
  );
  lightbox.addEventListener(
    "click",
    (e) => {
      if (e.target === lightbox) closeLight();
    },
    { signal },
  );
  lightbox.addEventListener(
    "keydown",
    (e) => {
      if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
        e.preventDefault();
        nextImage(e.key === "ArrowRight" ? 1 : -1);
      }
    },
    { signal },
  );
  for (const pin of pins)
    pin.addEventListener(
      "click",
      () => {
        if (performance.now() > suppressClickUntil)
          select(byId.get(pin.dataset.pin!)!, pin);
      },
      { signal },
    );
  // The nearest pin owns a small map hit area. Dense neighbours cannot cover
  // another pin's centre with an invisible 40px button box.
  stage.addEventListener(
    "click",
    (e) => {
      if (
        performance.now() < suppressClickUntil ||
        (e.target as HTMLElement).closest("button,[data-panel]")
      )
        return;
      const rect = stage.getBoundingClientRect();
      const x = e.clientX - rect.left,
        y = e.clientY - rect.top;
      const nearest = pins
        .filter(
          (p) =>
            !p.hidden &&
            !(stage.classList.contains("is-deep") && p.dataset.pin === "osnis"),
        )
        .map((p) => ({
          p,
          d: Math.hypot(
            parseFloat(p.style.left) - x,
            parseFloat(p.style.top) - y,
          ),
        }))
        .sort((a, b) => a.d - b.d)[0];
      if (nearest?.d <= 22)
        select(byId.get(nearest.p.dataset.pin!)!, nearest.p);
    },
    { signal },
  );
  for (const pin of pins)
    pin.addEventListener(
      "focus",
      () => {
        const { w, h } = available();
        const x = parseFloat(pin.style.left),
          y = parseFloat(pin.style.top);
        if (x < 24 || y < 24 || x > w - 24 || y > h - 24)
          fly(byId.get(pin.dataset.pin!)!);
      },
      { signal },
    );
  for (const b of lists)
    b.addEventListener(
      "click",
      () => {
        select(byId.get(b.dataset.mapList!)!, b);
        stage.scrollIntoView({
          block: "center",
          behavior: reduced.matches ? "instant" : "smooth",
        });
      },
      { signal },
    );
  q("[data-close-panel]").addEventListener("click", () => closePanel(), {
    signal,
  });
  q("[data-zoom-in]").addEventListener("click", () => zoom(1.4), { signal });
  q("[data-zoom-out]").addEventListener("click", () => zoom(1 / 1.4), {
    signal,
  });
  q("[data-fit]").addEventListener(
    "click",
    () => {
      closePanel();
      fit();
    },
    { signal },
  );
  stage.addEventListener(
    "wheel",
    (e) => {
      if ((e.target as HTMLElement).closest("[data-panel]")) return;
      e.preventDefault();
      const rect = stage.getBoundingClientRect();
      zoom(
        e.deltaY < 0 ? 1.12 : 1 / 1.12,
        e.clientX - rect.left,
        e.clientY - rect.top,
      );
    },
    { passive: false, signal },
  );
  // Pointer capture keeps a drag/pinch alive when a finger crosses a label or leaves the map.
  function geometry() {
    const values = [...pointers.values()];
    return values.length === 1
      ? { ...values[0], distance: 0 }
      : {
          x: (values[0].x + values[1].x) / 2,
          y: (values[0].y + values[1].y) / 2,
          distance: Math.hypot(
            values[0].x - values[1].x,
            values[0].y - values[1].y,
          ),
        };
  }
  stage.addEventListener(
    "pointerdown",
    (e) => {
      const target = e.target as HTMLElement;
      if (e.button !== 0 || target.closest("[data-panel],.wm-controls")) return;
      const marker = target.closest<HTMLElement>("[data-pin]");
      cancelAnimationFrame(animation);
      try {
        (marker ?? stage).setPointerCapture(e.pointerId);
      } catch {
        /* A cancelled touch may already have ended. */
      }
      pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      prior = geometry();
      if (pointers.size === 1) {
        moved = false;
        gestureOrigin = { x: e.clientX, y: e.clientY };
      } else moved = true;
      suppressClickUntil = 0;
      stage.classList.add("is-dragging");
      stage.focus({ preventScroll: true });
    },
    { signal },
  );
  stage.addEventListener(
    "pointermove",
    (e) => {
      if (!pointers.has(e.pointerId)) return;
      pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      const current = geometry();
      if (!prior) {
        prior = current;
        return;
      }
      const dx = current.x - prior.x,
        dy = current.y - prior.y;
      if (
        Math.hypot(current.x - gestureOrigin.x, current.y - gestureOrigin.y) >
          6 ||
        pointers.size > 1
      )
        moved = true;
      if (!moved) return;
      if (pointers.size > 1 && prior.distance > 0) {
        const rect = stage.getBoundingClientRect();
        const k = Math.max(
          minK(),
          Math.min((view.k * current.distance) / prior.distance, minK() * 8),
        );
        const cx = prior.x - rect.left,
          cy = prior.y - rect.top;
        setView({
          k,
          x: cx - ((cx - view.x) * k) / view.k + dx,
          y: cy - ((cy - view.y) * k) / view.k + dy,
        });
        prior = current;
        return;
      }
      setView({ ...view, x: view.x + dx, y: view.y + dy });
      prior = current;
    },
    { signal },
  );
  const up = (e: PointerEvent) => {
    if (!pointers.has(e.pointerId)) return;
    pointers.delete(e.pointerId);
    prior = pointers.size ? geometry() : undefined;
    if (!pointers.size) {
      stage.classList.remove("is-dragging");
      suppressClickUntil = moved ? performance.now() + 400 : 0;
    }
  };
  stage.addEventListener("pointerup", up, { signal });
  stage.addEventListener("pointercancel", up, { signal });
  stage.addEventListener("lostpointercapture", up, { signal });
  stage.addEventListener(
    "keydown",
    (e) => {
      if ((e.target as HTMLElement).closest("[data-panel]")) return;
      const step = 60;
      if (["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown"].includes(e.key)) {
        e.preventDefault();
        setView({
          ...view,
          x:
            view.x +
            (e.key === "ArrowLeft" ? step : e.key === "ArrowRight" ? -step : 0),
          y:
            view.y +
            (e.key === "ArrowUp" ? step : e.key === "ArrowDown" ? -step : 0),
        });
      } else if (e.key === "+" || e.key === "=") {
        e.preventDefault();
        zoom(1.25);
      } else if (e.key === "-") {
        e.preventDefault();
        zoom(0.8);
      }
    },
    { signal },
  );
  document.addEventListener(
    "keydown",
    (e) => {
      if (
        e.key === "Escape" &&
        !lightbox.open &&
        selected &&
        root!.contains(document.activeElement)
      ) {
        e.preventDefault();
        closePanel();
      }
    },
    { signal },
  );
  function fromHash() {
    const id = location.hash.replace(/^#map-/, "");
    const r = byId.get(id);
    if (r && location.hash.startsWith("#map-")) {
      if (selected?.id === r.id) return;
      select(r, undefined, false);
      stage.scrollIntoView({ block: "center" });
    } else if (selected) closePanel(false);
  }
  window.addEventListener("hashchange", fromHash, { signal });
  window.addEventListener("popstate", fromHash, { signal });
  let lastW = stage.clientWidth,
    lastH = stage.clientHeight;
  const resize = new ResizeObserver(() => {
    if (stage.clientWidth === lastW && stage.clientHeight === lastH) return;
    lastW = stage.clientWidth;
    lastH = stage.clientHeight;
    labelSizes.clear();
    if (selected) fly(selected);
    else fit();
  });
  resize.observe(stage);
  document.fonts.ready.then(() => {
    if (!signal.aborted) {
      labelSizes.clear();
      draw();
    }
  });
  fit();
  fromHash();
  root.dataset.ready = "true";
  dispose = () => {
    mountedRoot = undefined;
    controller.abort();
    pointers.clear();
    stage.classList.remove("is-dragging");
    resize.disconnect();
    cancelAnimationFrame(animation);
    if (lightbox.open) lightbox.close();
  };
}
export function initWorldMap() {
  document.addEventListener("astro:page-load", mount);
  document.addEventListener("astro:before-swap", () => dispose?.());
  mount();
}
