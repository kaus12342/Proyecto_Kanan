/* Kanán — lógica de interfaz sin dependencias.
   Prioriza que todo funcione offline: búsqueda local, checklists en
   localStorage, descarga explícita de páginas y feedback táctil. */

(() => {
  "use strict";

  const cfg = self.KANAN_CONFIG || {
    version: "kanan-v1",
    shellCache: "kanan-shell-v1",
    pagesCache: "kanan-pages-v1",
  };

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));

  const state = {
    swRegistration: null,
    deferredPrompt: null,
    demoMode: false,
    cachePercent: 0,
    cacheCached: 0,
    cacheTotal: 0,
    downloading: false,
    searchIndex: null,
    searchLoading: null,
    reloadOnControllerChange: false,
  };

  /* ---------- utilidades ---------- */

  function safeParse(value, fallback) {
    try {
      return JSON.parse(value);
    } catch (error) {
      return fallback;
    }
  }

  function readLS(key, fallback) {
    try {
      const value = localStorage.getItem(key);
      return value ? safeParse(value, fallback) : fallback;
    } catch (error) {
      return fallback;
    }
  }

  function writeLS(key, value) {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch (error) {
      /* almacenamiento lleno o bloqueado */
    }
  }

  function vibrate(pattern) {
    if (navigator.vibrate) {
      try {
        navigator.vibrate(pattern);
      } catch (error) {
        /* algunos navegadores lo bloquean */
      }
    }
  }

  let toastTimer = 0;

  function toast(message, duration = 2800) {
    const element = $("#toast");
    if (!element) return;
    element.textContent = message;
    element.classList.add("is-visible");
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(() => {
      element.classList.remove("is-visible");
    }, duration);
  }

  function debounce(fn, wait) {
    let timer = 0;
    return (...args) => {
      window.clearTimeout(timer);
      timer = window.setTimeout(() => fn(...args), wait);
    };
  }

  function formatDate(value) {
    if (!value) return "Nunca";
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return "—";
    try {
      return date.toLocaleString("es-MX", {
        day: "2-digit",
        month: "short",
        hour: "2-digit",
        minute: "2-digit",
      });
    } catch (error) {
      return date.toLocaleString();
    }
  }

  function safePath(url) {
    return typeof url === "string" && url.startsWith("/") ? url : "#";
  }

  /* ---------- estado de red y caché ---------- */

  function updateNetworkUI() {
    const pill = $("#networkPill");
    const label = $("#networkPillText");
    if (!pill || !label) return;

    pill.classList.remove("pill--green", "pill--amber", "pill--red");

    if (state.demoMode) {
      pill.classList.add("pill--amber");
      label.textContent = "MODO DEMO";
    } else if (!navigator.onLine) {
      pill.classList.add("pill--green");
      label.textContent = "SIN RED";
    } else if (state.cachePercent >= 100) {
      pill.classList.add("pill--green");
      label.textContent = "OFFLINE LISTO";
    } else if (state.cachePercent > 0) {
      pill.classList.add("pill--amber");
      label.textContent = "RESPALDO PARCIAL";
    } else {
      pill.classList.add("pill--amber");
      label.textContent = "SIN RESPALDO";
    }
  }

  async function getManifest(force = false) {
    if (!force && state.cacheManifest) return state.cacheManifest;

    try {
      const response = await fetch("/api/offline-manifest/", {
        headers: { Accept: "application/json" },
        cache: "no-store",
      });
      if (!response.ok) throw new Error("manifest");
      const data = await response.json();
      state.cacheManifest = data;
      writeLS("kanan:manifest", data);
      return data;
    } catch (error) {
      const stored = readLS("kanan:manifest", null);
      if (stored && Array.isArray(stored.urls)) {
        state.cacheManifest = stored;
        return stored;
      }
      throw error;
    }
  }

  async function getCachedSet(urls) {
    const found = new Set();
    if (!("caches" in self)) return found;

    await Promise.all(
      urls.map(async (url) => {
        try {
          const hit = await caches.match(url);
          if (hit) found.add(url);
        } catch (error) {
          /* ignora entradas inválidas */
        }
      })
    );
    return found;
  }

  function updateCacheUI(cachedSet, urls, manifest) {
    const total = urls.length || 1;
    const cached = cachedSet.size;
    const percent = Math.round((cached / total) * 100);
    state.cachePercent = percent;
    state.cacheCached = cached;
    state.cacheTotal = urls.length;

    const percentEl = $("#cachePercent");
    if (percentEl) percentEl.textContent = `${percent} %`;

    const statusText = $("#cacheStatusText");
    if (statusText) {
      if (state.demoMode) {
        statusText.textContent = `Demo sin conexión · ${cached} de ${urls.length} guardadas`;
      } else if (!navigator.onLine) {
        statusText.textContent = `Sin red · ${cached} de ${urls.length} guardadas`;
      } else if (percent === 100) {
        statusText.textContent = "Base de datos local completa";
      } else {
        statusText.textContent = `${cached} de ${urls.length} páginas guardadas`;
      }
    }

    const homeBar = $("#homeCacheBar");
    if (homeBar) homeBar.style.width = `${percent}%`;

    const homeDetail = $("#homeCacheDetail");
    if (homeDetail) {
      homeDetail.textContent = `${cached} de ${urls.length} páginas guardadas en este dispositivo`;
    }

    const homePill = $("#homeCachePill");
    const homePillText = $("#homeCachePillText");
    if (homePill && homePillText) {
      homePill.classList.toggle("is-partial", percent > 0 && percent < 100);
      if (state.demoMode) {
        homePillText.textContent = "Modo demo";
      } else if (!navigator.onLine) {
        homePillText.textContent = "Sin red";
      } else if (percent === 100) {
        homePillText.textContent = "Listo offline";
      } else if (percent > 0) {
        homePillText.textContent = "Respaldo parcial";
      } else {
        homePillText.textContent = "Sin respaldo";
      }
    }

    const offlinePercent = $("#offlinePercent");
    if (offlinePercent) offlinePercent.textContent = `${percent} %`;

    const ring = $("#cacheRingFg");
    if (ring) ring.style.strokeDashoffset = String(100 - percent);

    const statusPill = $("#offlineStatusPill");
    const statusLabel = $("#offlineStatusText");
    if (statusPill && statusLabel) {
      statusPill.classList.remove("is-ready", "is-partial");
      if (percent === 100) {
        statusPill.classList.add("is-ready");
        statusLabel.textContent = "Todo listo sin conexión";
      } else if (percent > 0) {
        statusPill.classList.add("is-partial");
        statusLabel.textContent = "Respaldo parcial";
      } else {
        statusLabel.textContent = "Sin respaldo todavía";
      }
    }

    const summary = $("#offlineSummary");
    if (summary) {
      if (percent === 100) {
        summary.textContent = `Las ${urls.length} páginas del kit están guardadas. Puedes cerrar la app y abrirla sin señal.`;
      } else if (percent > 0) {
        summary.textContent = `${cached} de ${urls.length} páginas guardadas. Descarga el resto para tener todo el kit sin conexión.`;
      } else {
        summary.textContent = "Pulsa “Descargar contenido” para guardar las guías, el directorio y los refugios en este dispositivo.";
      }
    }

    const downloadLabel = $("#downloadAllLabel");
    if (downloadLabel) {
      downloadLabel.textContent = percent === 100 ? "Actualizar contenido" : "Descargar contenido";
    }

    const cachedCount = $("#cachedCount");
    if (cachedCount) cachedCount.textContent = `${cached}/${urls.length}`;

    $$("[data-cache-url]").forEach((item) => {
      const isCached = cachedSet.has(item.dataset.cacheUrl);
      item.classList.toggle("is-cached", isCached);
    });

    const versionEl = $("#cacheVersion");
    if (versionEl) {
      const stamp = manifest && manifest.generated_at ? formatDate(manifest.generated_at) : "";
      versionEl.textContent = stamp ? `${cfg.version} · ${stamp}` : cfg.version;
    }

    updateNetworkUI();
  }

  async function updateCacheStatus() {
    if (!("caches" in self)) {
      const percentEl = $("#cachePercent");
      if (percentEl) percentEl.textContent = "N/D";
      return;
    }

    try {
      const manifest = await getManifest();
      const urls = Array.isArray(manifest.urls)
        ? manifest.urls
        : (manifest.items || []).map((item) => item.url);
      if (!urls.length) return;
      const cachedSet = await getCachedSet(urls);
      updateCacheUI(cachedSet, urls, manifest);
    } catch (error) {
      const statusText = $("#cacheStatusText");
      if (statusText) statusText.textContent = "Respaldo local no disponible";
    }
  }

  async function cacheUrlsDirect(urls, force, onProgress) {
    const cache = await caches.open(cfg.pagesCache);
    let done = 0;
    let okCount = 0;

    for (const url of urls) {
      let ok = false;
      try {
        if (!force) {
          const existing = await cache.match(url);
          if (existing) ok = true;
        }
        if (!ok) {
          const response = await fetch(url, {
            cache: force ? "reload" : "default",
            credentials: "same-origin",
          });
          if (response && response.ok) {
            await cache.put(url, response.clone());
            ok = true;
          }
        }
      } catch (error) {
        ok = false;
      }

      done += 1;
      if (ok) okCount += 1;
      if (onProgress) onProgress(done, urls.length, url, ok);
    }

    return okCount;
  }

  function setDownloadProgress(done, total, url, ok) {
    const bar = $("#downloadProgressBar");
    const text = $("#downloadProgressText");
    const progress = $("#downloadProgress");
    if (progress) progress.hidden = false;
    if (bar) bar.style.width = `${Math.round((done / Math.max(total, 1)) * 100)}%`;
    if (text) {
      text.textContent =
        done < total
          ? `Guardando ${done} de ${total}…`
          : ok === false
            ? `Guardado con incidencias (${done}/${total}).`
            : `Contenido guardado (${total} páginas).`;
    }
  }

  function resetDownloadUI() {
    state.downloading = false;
    const button = $("#downloadAllBtn");
    if (button) button.disabled = false;
    window.setTimeout(() => {
      const progress = $("#downloadProgress");
      if (progress) progress.hidden = true;
    }, 1600);
  }

  async function downloadAll(options = {}) {
    const force = Boolean(options.force);
    const silent = Boolean(options.silent);

    if (state.downloading) {
      if (!silent) toast("La descarga ya está en curso.");
      return false;
    }
    if (!navigator.onLine) {
      if (!silent) toast("Sin conexión. Conéctate para descargar o actualizar.");
      return false;
    }
    if (!("caches" in self)) {
      if (!silent) toast("Este navegador no permite guardar contenido offline.");
      return false;
    }

    state.downloading = true;
    const button = $("#downloadAllBtn");
    if (button) button.disabled = true;

    try {
      const manifest = await getManifest(force);
      const urls = Array.isArray(manifest.urls)
        ? manifest.urls
        : (manifest.items || []).map((item) => item.url);
      if (!urls.length) throw new Error("sin contenido");

      const progress = $("#downloadProgress");
      if (progress && !silent) progress.hidden = false;
      if (!silent) setDownloadProgress(0, urls.length);

      const okCount = await cacheUrlsDirect(urls, force, (done, total, url, ok) => {
        if (!silent) setDownloadProgress(done, total, url, ok);
      });

      writeLS("kanan:lastSync", new Date().toISOString());
      await updateCacheStatus();

      if (!silent) {
        if (okCount === urls.length) {
          toast("Contenido listo para usar sin conexión.");
        } else {
          toast(`Se guardaron ${okCount} de ${urls.length} páginas. Revisa tu conexión.`, 4200);
        }
      }

      resetDownloadUI();
      return okCount === urls.length;
    } catch (error) {
      if (!silent) toast("No se pudo descargar el contenido. Revisa tu conexión.");
      resetDownloadUI();
      return false;
    }
  }

  /* ---------- SOS con pulsación sostenida ---------- */

  function openCallDialog(phone, number) {
    const dialog = $("#callDialog");
    if (!dialog) {
      if (window.confirm(`¿Llamar al ${number}?`)) window.location.href = `tel:${phone}`;
      return;
    }

    const numberEl = $("#dialogNumber");
    const link = $("#dialogCall");
    if (numberEl) numberEl.textContent = number;
    if (link) link.href = `tel:${phone}`;

    if (typeof dialog.showModal === "function") {
      if (!dialog.open) dialog.showModal();
    } else if (window.confirm(`¿Llamar al ${number}?`)) {
      window.location.href = `tel:${phone}`;
    }
  }

  function initDialog() {
    const dialog = $("#callDialog");
    if (!dialog) return;

    $$("[data-close-dialog]").forEach((button) => {
      button.addEventListener("click", () => {
        if (typeof dialog.close === "function") dialog.close();
      });
    });

    dialog.addEventListener("click", (event) => {
      if (event.target === dialog && typeof dialog.close === "function") dialog.close();
    });
  }

  function initSos() {
    const sos = $("#sosButton");
    if (!sos) return;

    const phone = (sos.dataset.phone || "911").replace(/[^\d+]/g, "");
    const number = sos.dataset.number || "911";
    const bar = $(".sos__progress i", sos);
    const HOLD_MS = 2000;

    let holding = false;
    let completed = false;
    let startedAt = 0;
    let frame = 0;
    let fallback = 0;

    const setProgress = (value) => {
      if (bar) bar.style.width = `${Math.round(value * 100)}%`;
    };

    const stop = () => {
      holding = false;
      window.cancelAnimationFrame(frame);
      window.clearTimeout(fallback);
      sos.classList.remove("is-holding");
      setProgress(0);
    };

    const complete = () => {
      if (!holding) return;
      holding = false;
      completed = true;
      window.cancelAnimationFrame(frame);
      window.clearTimeout(fallback);
      sos.classList.remove("is-holding");
      setProgress(1);
      sos.classList.add("is-complete");
      vibrate([100, 50, 100]);
      window.location.href = `tel:${phone}`;
      window.setTimeout(() => {
        sos.classList.remove("is-complete");
        setProgress(0);
      }, 1600);
    };

    const tick = () => {
      if (!holding) return;
      const progress = Math.min(1, (performance.now() - startedAt) / HOLD_MS);
      setProgress(progress);
      if (progress >= 1) {
        complete();
      } else {
        frame = window.requestAnimationFrame(tick);
      }
    };

    const start = (event) => {
      if (holding) return;
      if (event && event.type === "pointerdown" && event.button !== 0) return;
      completed = false;
      holding = true;
      startedAt = performance.now();
      sos.classList.add("is-holding");
      vibrate(20);
      tick();
      fallback = window.setTimeout(complete, HOLD_MS + 80);
    };

    const cancel = () => {
      if (holding) stop();
    };

    sos.addEventListener("pointerdown", start);
    sos.addEventListener("pointerup", cancel);
    sos.addEventListener("pointercancel", cancel);
    sos.addEventListener("pointerleave", cancel);
    sos.addEventListener("contextmenu", (event) => event.preventDefault());

    sos.addEventListener("keydown", (event) => {
      if ((event.key === " " || event.key === "Enter") && !event.repeat) {
        event.preventDefault();
        start(event);
      }
    });

    sos.addEventListener("keyup", (event) => {
      if (event.key === " " || event.key === "Enter") {
        event.preventDefault();
        cancel();
      }
    });

    sos.addEventListener("click", (event) => {
      event.preventDefault();
      if (completed) {
        completed = false;
        return;
      }
      openCallDialog(phone, number);
    });

    const dialog = $("#callDialog");
    if (dialog) {
      dialog.addEventListener("close", () => {
        completed = false;
        setProgress(0);
      });
    }
  }

  function initTelLinks() {
    $$('a[href^="tel:"]').forEach((link) => {
      link.addEventListener("click", () => vibrate([40, 30, 40]));
    });
  }

  /* ---------- buscador del inicio ---------- */

  async function loadSearchIndex() {
    if (state.searchIndex) return state.searchIndex;
    if (state.searchLoading) return state.searchLoading;

    state.searchLoading = (async () => {
      try {
        const response = await fetch("/api/search-index/", {
          headers: { Accept: "application/json" },
        });
        if (!response.ok) throw new Error("search");
        const data = await response.json();
        state.searchIndex = Array.isArray(data.guides) ? data.guides : [];
        writeLS("kanan:searchIndex", { at: Date.now(), guides: state.searchIndex });
        return state.searchIndex;
      } catch (error) {
        const stored = readLS("kanan:searchIndex", null);
        if (stored && Array.isArray(stored.guides)) {
          state.searchIndex = stored.guides;
          return state.searchIndex;
        }
        state.searchIndex = [];
        return state.searchIndex;
      } finally {
        state.searchLoading = null;
      }
    })();

    return state.searchLoading;
  }

  function initHomeSearch() {
    const input = $("#homeSearch");
    const results = $("#homeResults");
    const clear = $("#homeSearchClear");
    if (!input || !results) return;

    const hide = () => {
      results.hidden = true;
    };

    const render = (items, query) => {
      results.textContent = "";
      if (!items.length) {
        const empty = document.createElement("div");
        empty.className = "live-result__empty";
        empty.textContent = `Sin resultados para “${query}”. Prueba con alacrán, RCP o inundación.`;
        results.appendChild(empty);
      } else {
        items.forEach((guide) => {
          const link = document.createElement("a");
          link.className = `live-result accent-${guide.accent || "slate"}`;
          link.href = safePath(guide.url);

          const icon = document.createElement("span");
          icon.className = "live-result__icon";
          icon.textContent = (guide.category || "•").charAt(0);

          const copy = document.createElement("span");
          copy.className = "live-result__copy";
          const title = document.createElement("strong");
          title.textContent = guide.title || "Guía";
          const meta = document.createElement("span");
          meta.textContent = `${guide.category || "Guía"} · ${guide.risk_label || ""}`;
          copy.appendChild(title);
          copy.appendChild(meta);

          link.appendChild(icon);
          link.appendChild(copy);
          results.appendChild(link);
        });
      }
      results.hidden = false;
    };

    const search = async () => {
      const query = input.value.trim();
      if (clear) clear.hidden = !query;
      if (!query) {
        hide();
        return;
      }

      const index = await loadSearchIndex();
      const tokens = query.toLowerCase().split(/\s+/).filter(Boolean);
      const matches = index
        .filter((guide) => {
          const haystack = (
            guide.search ||
            `${guide.title} ${guide.subtitle} ${guide.summary} ${guide.keywords} ${guide.category}`
          ).toLowerCase();
          return tokens.every((token) => haystack.includes(token));
        })
        .slice(0, 6);

      render(matches, query);
    };

    const debouncedSearch = debounce(search, 90);

    input.addEventListener("input", debouncedSearch);
    input.addEventListener("focus", () => {
      if (input.value.trim()) search();
    });

    input.addEventListener("keydown", (event) => {
      if (event.key === "Escape") hide();
    });

    if (clear) {
      clear.addEventListener("click", () => {
        input.value = "";
        clear.hidden = true;
        hide();
        input.focus();
      });
    }

    document.addEventListener("click", (event) => {
      if (!results.contains(event.target) && event.target !== input && event.target !== clear) {
        hide();
      }
    });
  }

  /* ---------- filtros de guías y contactos ---------- */

  function updateUrlParams(params) {
    const query = new URLSearchParams(window.location.search);
    Object.keys(params).forEach((key) => {
      if (params[key]) query.set(key, params[key]);
      else query.delete(key);
    });
    const search = query.toString();
    const next = `${window.location.pathname}${search ? `?${search}` : ""}`;
    try {
      window.history.replaceState(null, "", next);
    } catch (error) {
      /* historia no disponible */
    }
  }

  function initGuideFilters() {
    const input = $("#guideSearch");
    const grid = $("#guideGrid");
    if (!input || !grid) return;

    const cards = $$("[data-guide]", grid);
    const empty = $("#guideEmpty");
    const count = $("#guideCount");
    const clear = $("#guideSearchClear");
    const form = $("#guideSearchForm");
    const chips = $$(".chips--filters .chip[data-filter]");
    const activeChip = $(".chips--filters .chip--active");

    const params = new URLSearchParams(window.location.search);
    const urlQuery = params.get("q") || "";
    const urlCategory = params.get("categoria") || "";

    let category = activeChip ? activeChip.dataset.filter || "" : "";
    if (urlCategory) category = urlCategory;
    if (urlQuery && !input.value) input.value = urlQuery;

    const apply = () => {
      const tokens = input.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
      let visible = 0;

      cards.forEach((card) => {
        const text = (card.dataset.search || "").toLowerCase();
        const cardCategory = card.dataset.category || "";
        const matchText = tokens.every((token) => text.includes(token));
        const matchCategory = !category || cardCategory === category;
        const show = matchText && matchCategory;
        card.hidden = !show;
        if (show) visible += 1;
      });

      if (empty) empty.hidden = visible > 0;
      if (count) {
        count.textContent = `${visible} guía${visible === 1 ? "" : "s"} encontrada${visible === 1 ? "" : "s"}`;
      }
      if (clear) clear.hidden = !input.value;
    };

    chips.forEach((chip) => {
      if (chip.dataset.filter === category) chip.classList.add("chip--active");
      else chip.classList.remove("chip--active");

      chip.addEventListener("click", (event) => {
        event.preventDefault();
        category = chip.dataset.filter || "";
        chips.forEach((item) => item.classList.toggle("chip--active", item === chip));
        updateUrlParams({ categoria: category, q: input.value.trim() });
        apply();
      });
    });

    input.addEventListener("input", () => {
      apply();
      updateUrlParams({ q: input.value.trim(), categoria: category });
    });

    if (clear) {
      clear.addEventListener("click", () => {
        input.value = "";
        apply();
        updateUrlParams({ q: "", categoria: category });
        input.focus();
      });
    }

    if (form) {
      form.addEventListener("submit", (event) => {
        event.preventDefault();
        updateUrlParams({ q: input.value.trim(), categoria: category });
        apply();
        input.blur();
      });
    }

    apply();
  }

  function initContactFilter() {
    const input = $("#contactSearch");
    const list = $("#contactList");
    if (!input || !list) return;

    const cards = $$("[data-contact]", list);
    const empty = $("#contactEmpty");
    const count = $("#contactCount");
    const clear = $("#contactSearchClear");

    const apply = () => {
      const tokens = input.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
      let visible = 0;

      cards.forEach((card) => {
        const text = (card.dataset.search || "").toLowerCase();
        const show = tokens.every((token) => text.includes(token));
        card.hidden = !show;
        if (show) visible += 1;
      });

      if (empty) empty.hidden = visible > 0;
      if (count) count.textContent = `${visible} contacto${visible === 1 ? "" : "s"}`;
      if (clear) clear.hidden = !input.value;
    };

    input.addEventListener("input", apply);

    if (clear) {
      clear.addEventListener("click", () => {
        input.value = "";
        apply();
        input.focus();
      });
    }

    apply();
  }

  /* ---------- checklists de pasos ---------- */

  function initChecklists() {
    const progress = $("#guideProgress");
    if (!progress) return;

    const slug = progress.dataset.guide;
    const total = Number(progress.dataset.total) || 0;
    const inputs = $$("input[data-step-id]");
    const bar = $("#progressBar");
    const text = $("#progressText");
    const reset = $("#resetChecklist");

    if (!slug || !total || !inputs.length) return;

    const key = `kanan:checklist:${slug}`;
    const stored = readLS(key, []);
    const checked = new Set(Array.isArray(stored) ? stored.map(String) : []);

    inputs.forEach((input) => {
      input.checked = checked.has(String(input.dataset.stepId));
    });

    const refresh = () => {
      const count = inputs.filter((input) => input.checked).length;
      if (text) text.textContent = `${count} de ${total} pasos`;
      if (bar) bar.style.width = `${Math.round((count / total) * 100)}%`;
      if (reset) reset.hidden = count === 0;
      return count;
    };

    inputs.forEach((input) => {
      input.addEventListener("change", () => {
        const id = String(input.dataset.stepId);
        if (input.checked) checked.add(id);
        else checked.delete(id);
        writeLS(key, Array.from(checked));
        vibrate(30);
        const count = refresh();
        if (count === total) {
          toast("Guía completada. Si la persona empeora, llama al 911.", 3600);
        }
      });
    });

    if (reset) {
      reset.addEventListener("click", () => {
        if (!window.confirm("¿Borrar los pasos marcados de esta guía?")) return;
        checked.clear();
        writeLS(key, []);
        inputs.forEach((input) => {
          input.checked = false;
        });
        refresh();
        vibrate(40);
      });
    }

    refresh();
  }

  /* ---------- fases de contingencias ---------- */

  function initPhaseTabs() {
    const tabs = $$("[data-phase-tab]");
    if (!tabs.length) return;

    const groups = $$("[data-phase]");
    const params = new URLSearchParams(window.location.search);
    const requested = params.get("fase");
    const current = tabs.find((tab) => tab.classList.contains("phase-tab--active"));
    const initial = requested && tabs.some((tab) => tab.dataset.phaseTab === requested)
      ? requested
      : current
        ? current.dataset.phaseTab
        : tabs[0].dataset.phaseTab;

    const activate = (slug, updateUrl) => {
      tabs.forEach((tab) => {
        const active = tab.dataset.phaseTab === slug;
        tab.classList.toggle("phase-tab--active", active);
        if (active) tab.setAttribute("aria-current", "true");
        else tab.removeAttribute("aria-current");
      });

      groups.forEach((group) => {
        if (group.dataset.phase) group.hidden = group.dataset.phase !== slug;
      });

      if (updateUrl) updateUrlParams({ fase: slug });
    };

    tabs.forEach((tab) => {
      tab.addEventListener("click", (event) => {
        event.preventDefault();
        activate(tab.dataset.phaseTab, true);
        vibrate(20);
      });
    });

    activate(initial, false);
  }

  /* ---------- service worker ---------- */

  function setSwStatus(text, good) {
    const element = $("#swStatus");
    if (!element) return;
    element.textContent = text;
    element.classList.toggle("is-good", good === true);
    element.classList.toggle("is-bad", good === false);
  }

  async function initServiceWorker() {
    if (!("serviceWorker" in navigator)) {
      setSwStatus("No compatible", false);
      return;
    }

    if (!window.isSecureContext) {
      setSwStatus("Requiere HTTPS o localhost", false);
      return;
    }

    setSwStatus("Registrando…");

    try {
      const registration = await navigator.serviceWorker.register("/sw.js", { scope: "/" });
      state.swRegistration = registration;
      setSwStatus("Activo", true);

      navigator.serviceWorker.ready.then(updateCacheStatus).catch(() => {});
      updateCacheStatus();

      if (registration.waiting) {
        toast("Actualización lista. Cierra y vuelve a abrir la app.", 4200);
      }

      registration.addEventListener("updatefound", () => {
        const worker = registration.installing;
        if (!worker) return;
        worker.addEventListener("statechange", () => {
          if (worker.state === "installed" && navigator.serviceWorker.controller) {
            toast("Nueva versión lista. Cierra y vuelve a abrir la app.", 4200);
          }
        });
      });

      const lastCheck = Number(localStorage.getItem("kanan:swCheck") || 0);
      if (Date.now() - lastCheck > 3600000) {
        try {
          localStorage.setItem("kanan:swCheck", String(Date.now()));
        } catch (error) {
          /* sin almacenamiento */
        }
        registration.update().catch(() => {});
      }

      navigator.serviceWorker.addEventListener("controllerchange", () => {
        if (state.reloadOnControllerChange) window.location.reload();
      });
    } catch (error) {
      setSwStatus("Error de registro", false);
    }
  }

  /* ---------- instalación y almacenamiento ---------- */

  function isStandalone() {
    return (
      window.matchMedia("(display-mode: standalone)").matches ||
      window.navigator.standalone === true
    );
  }

  function initInstall() {
    const button = $("#installAppBtn");

    window.addEventListener("beforeinstallprompt", (event) => {
      event.preventDefault();
      state.deferredPrompt = event;
      if (button && !isStandalone()) button.hidden = false;
    });

    window.addEventListener("appinstalled", () => {
      state.deferredPrompt = null;
      if (button) button.hidden = true;
      toast("Kanán se instaló en tu dispositivo.");
    });

    if (!button) return;

    if (isStandalone()) {
      button.hidden = true;
      return;
    }

    button.hidden = false;
    button.addEventListener("click", async () => {
      if (state.deferredPrompt) {
        state.deferredPrompt.prompt();
        try {
          await state.deferredPrompt.userChoice;
        } catch (error) {
          /* el usuario canceló */
        }
        state.deferredPrompt = null;
        button.hidden = true;
      } else {
        toast(
          "iPhone: Compartir → Añadir a pantalla de inicio. Android: menú ⋮ → Instalar aplicación.",
          6500
        );
      }
    });
  }

  async function updateStorageInfo() {
    const element = $("#storageUsed");
    if (!element) return;

    if (!navigator.storage || typeof navigator.storage.estimate !== "function") {
      element.textContent = "No disponible";
      return;
    }

    try {
      const estimate = await navigator.storage.estimate();
      const used = (estimate.usage || 0) / 1048576;
      const quota = (estimate.quota || 0) / 1048576;
      element.textContent = `${used.toFixed(1)} MB de ${Math.round(quota)} MB`;
    } catch (error) {
      element.textContent = "No disponible";
    }
  }

  async function refreshPersistence() {
    const button = $("#persistStorageBtn");
    const note = $("#persistNote");
    if (!button) return;

    if (!navigator.storage || typeof navigator.storage.persisted !== "function") {
      button.hidden = true;
      return;
    }

    try {
      const persisted = await navigator.storage.persisted();
      if (persisted) {
        button.disabled = true;
        button.textContent = "Protección activa";
        if (note) note.hidden = false;
      }
    } catch (error) {
      /* sin soporte */
    }
  }

  function initOfflinePage() {
    const download = $("#downloadAllBtn");
    if (!download) return;

    download.addEventListener("click", () => downloadAll({ force: true }));

    const clear = $("#clearCacheBtn");
    if (clear) {
      clear.addEventListener("click", async () => {
        if (!window.confirm("¿Borrar todo el contenido guardado? La app necesitará internet para descargarlo otra vez.")) {
          return;
        }
        try {
          const keys = await caches.keys();
          await Promise.all(
            keys.filter((key) => key.startsWith("kanan-")).map((key) => caches.delete(key))
          );
          try {
            localStorage.removeItem("kanan:lastSync");
            localStorage.removeItem("kanan:autoWarm");
            localStorage.removeItem("kanan:manifest");
          } catch (error) {
            /* almacenamiento bloqueado */
          }
          window.location.reload();
        } catch (error) {
          toast("No se pudo borrar la caché.");
        }
      });
    }

    const persist = $("#persistStorageBtn");
    if (persist) {
      persist.addEventListener("click", async () => {
        if (!navigator.storage || typeof navigator.storage.persist !== "function") {
          toast("Tu navegador no permite proteger el almacenamiento.");
          return;
        }
        try {
          const granted = await navigator.storage.persist();
          if (granted) {
            persist.disabled = true;
            persist.textContent = "Protección activa";
            const note = $("#persistNote");
            if (note) note.hidden = false;
            toast("Contenido protegido contra el borrado automático.");
          } else {
            toast("El navegador no concedió la protección. Instala la app para mejorar la retención.");
          }
        } catch (error) {
          toast("No se pudo solicitar la protección.");
        }
      });
    }

    const lastSync = $("#lastSync");
    if (lastSync) {
      lastSync.textContent = formatDate(readLS("kanan:lastSync", null));
    }

    updateStorageInfo();
    refreshPersistence();

    const demo = $("#demoOfflineToggle");
    const banner = $("#demoBanner");
    if (demo) {
      let storedDemo = false;
      try {
        storedDemo = sessionStorage.getItem("kanan:demo") === "1";
      } catch (error) {
        storedDemo = false;
      }
      state.demoMode = storedDemo;
      demo.checked = storedDemo;
      if (banner) banner.hidden = !storedDemo;
      updateNetworkUI();

      demo.addEventListener("change", () => {
        state.demoMode = demo.checked;
        try {
          sessionStorage.setItem("kanan:demo", demo.checked ? "1" : "0");
        } catch (error) {
          /* sin almacenamiento de sesión */
        }
        if (banner) banner.hidden = !demo.checked;
        updateNetworkUI();
        updateCacheStatus();
        toast(
          demo.checked
            ? "Simulación activada: así se ve Kanán sin conexión."
            : "Simulación desactivada.",
          3200
        );
        vibrate(30);
      });
    }
  }

  /* ---------- descarga automática ---------- */

  function scheduleAutoWarm() {
    if (!navigator.onLine || !("caches" in self) || !("serviceWorker" in navigator)) return;
    if (document.visibilityState === "hidden") return;

    if (navigator.connection) {
      if (navigator.connection.saveData) return;
      if (navigator.connection.effectiveType === "slow-2g" || navigator.connection.effectiveType === "2g") {
        return;
      }
    }

    let last = 0;
    try {
      last = Number(localStorage.getItem("kanan:autoWarm") || 0);
    } catch (error) {
      last = 0;
    }
    if (Date.now() - last < 24 * 60 * 60 * 1000) return;

    window.setTimeout(async () => {
      try {
        const manifest = await getManifest();
        const urls = Array.isArray(manifest.urls) ? manifest.urls : [];
        if (!urls.length) return;
        const cached = await getCachedSet(urls);
        if (cached.size >= urls.length) {
          updateCacheStatus();
          return;
        }

        const complete = await downloadAll({ force: false, silent: true });
        try {
          localStorage.setItem("kanan:autoWarm", String(Date.now()));
        } catch (error) {
          /* sin almacenamiento */
        }
        if (complete) toast("Guías guardadas para usar sin conexión.", 3200);
      } catch (error) {
        /* se reintenta en otra visita */
      }
    }, 4000);
  }

  /* ---------- arranque ---------- */

  function initNetworkListeners() {
    window.addEventListener("online", () => {
      updateNetworkUI();
      updateCacheStatus();
      toast("Conexión restablecida. Puedes actualizar el contenido.", 3400);
    });

    window.addEventListener("offline", () => {
      updateNetworkUI();
      updateCacheStatus();
      toast("Sin conexión. Kanán sigue funcionando con el contenido guardado.", 4200);
    });

    document.addEventListener("visibilitychange", () => {
      if (document.visibilityState === "visible") {
        updateNetworkUI();
        updateCacheStatus();
      }
    });
  }

  function init() {
    updateNetworkUI();
    initDialog();
    initSos();
    initTelLinks();
    initHomeSearch();
    initGuideFilters();
    initContactFilter();
    initChecklists();
    initPhaseTabs();
    initInstall();
    initNetworkListeners();
    initServiceWorker();
    updateCacheStatus();
    initOfflinePage();
    scheduleAutoWarm();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init, { once: true });
  } else {
    init();
  }
})();
