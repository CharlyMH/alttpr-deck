(() => {
  "use strict";

  const I18N = window.ALTTPR_I18N;
  const t = (key, vars) => I18N.t(key, vars);

  const TABS = ["play", "options", "cosmetics", "history", "tracker", "settings"];
  const GEN_MODE_KEYS = ["auto", "online", "offline"];
  function getGenModes() {
    return [
      { key: "auto", label: t("play.mode_auto") },
      { key: "online", label: t("play.mode_online") },
      { key: "offline", label: t("play.mode_offline") },
    ];
  }
  const BATCH_COUNTS = [1, 2, 3, 5, 10, 15, 20];

  function getHeartColorLabels() {
    return {
      red: t("heart_color.red"),
      blue: t("heart_color.blue"),
      green: t("heart_color.green"),
      yellow: t("heart_color.yellow"),
    };
  }
  function getHeartSpeedLabels() {
    return {
      off: t("heart_speed.off"),
      quarter: t("heart_speed.quarter"),
      half: t("heart_speed.half"),
      normal: t("heart_speed.normal"),
      double: t("heart_speed.double"),
    };
  }
  function getMenuSpeedLabels() {
    return {
      instant: t("menu_speed.instant"),
      fast: t("menu_speed.fast"),
      normal: t("menu_speed.normal"),
      slow: t("menu_speed.slow"),
    };
  }
  function getRandomModeLabels() {
    return {
      fixed: t("rand_mode.fixed"),
      favorites: t("rand_mode.favorites"),
      all: t("rand_mode.all"),
    };
  }

  function defaultCustomizerState() {
    return {
      enabled: false,
      custom_settings: {
        "item.Goal.Required": "",
        "item.require.Lamp": false,
        "prize.crossWorld": true,
        "prize.shuffleCrystals": true,
        "prize.shufflePendants": true,
        "region.bossNormalLocation": true,
        "region.wildMaps": false,
        "region.wildCompasses": false,
        "region.wildKeys": false,
        "region.wildBigKeys": false,
        "rom.dungeonCount": "off",
        "rom.freeItemMenu": false,
        "rom.freeItemText": false,
        "rom.mapOnPickup": false,
        "rom.timerMode": "off",
        "rom.timerStart": "",
        "item.value.GreenClock": "",
        "item.value.BlueClock": "",
        "item.value.RedClock": "",
        "item.value.Rupoor": "",
        "rom.rupeeBow": false,
        "rom.genericKeys": false,
        "spoil.BootsLocation": false,
      },
      custom_glitches: {
        canBombJump: false,
        canBootsClip: false,
        canBunnyRevive: false,
        canBunnySurf: false,
        canDungeonRevive: false,
        canFakeFlipper: false,
        canMirrorClip: false,
        canMirrorWrap: false,
        canOneFrameClipOW: false,
        canOneFrameClipUW: false,
        canOWYBA: false,
        canSuperBunny: false,
        canSuperSpeed: false,
        canWaterFairyRevive: false,
        canWaterWalk: false,
      },
      starting_equipment: {
        BossHeartContainer: 3,
        ProgressiveSword: 0,
        ProgressiveShield: 0,
        ProgressiveArmor: 0,
        ProgressiveGlove: 0,
        ProgressiveBow: 0,
        Bottle1: 0,
        Bottle2: 0,
        Bottle3: 0,
        Bottle4: 0,
        Boomerang: 0,
        Ocarina: 0,
        Rupees: 0,
        PegasusBoots: 0,
        MoonPearl: 0,
        Flippers: 0,
        MagicMirror: 0,
        Lamp: 0,
        Hookshot: 0,
        Hammer: 0,
        FireRod: 0,
        IceRod: 0,
        CaneOfSomaria: 0,
        CaneOfByrna: 0,
        Cape: 0,
        BookOfMudora: 0,
        BugCatchingNet: 0,
        Shovel: 0,
        Powder: 0,
        Mushroom: 0,
        Bombos: 0,
        Ether: 0,
        Quake: 0,
        HalfMagic: 0,
      },
      item_pool_overrides: {
        ProgressiveSword: 4,
        ProgressiveBow: 2,
        ProgressiveGlove: 2,
        ProgressiveArmor: 2,
        ProgressiveShield: 3,
        BottleWithRandom: 4,
        BossHeartContainer: 10,
        PieceOfHeart: 24,
        TriforcePiece: 0,
        HalfMagic: 1,
        QuarterMagic: 0,
        SilverArrowUpgrade: 0,
        ThreeBombs: 16,
        TenArrows: 12,
        GreenClock: 0,
        BlueClock: 0,
        RedClock: 0,
        Rupoor: 0,
        Nothing: 0,
        BigKeyA2: 1,
        KeyA2: 4,
      },
      locations: {},
    };
  }

  const state = {
    activeTab: "play",
    genModeIdx: 0,
    batchCountIdx: 0,
    qrLayout: "V",
    status: null,
    schemaData: null,
    appSettings: null,
    history: [],
    sprites: [],
    allSpritesLoaded: [],
    spriteQuery: "",
    spriteLetterRange: "all",
    cosSubTab: "settings",
    optSubTab: "standard",
    custSection: "rules",
    showOnlyFavSprites: false,
    activePresetId: "open_standard",
    activePresetLabel: t("play.default_preset_label"),
    activePresetDesc: t("play.default_preset_desc"),
    doorShuffle: "vanilla",
    options: {
      glitches: "none",
      item_placement: "advanced",
      dungeon_items: "standard",
      accessibility: "items",
      goal: "ganon",
      tower_open: "7",
      ganon_open: "7",
      world_state: "open",
      entrance_shuffle: "none",
      boss_shuffle: "none",
      enemy_shuffle: "none",
      enemy_damage: "default",
      enemy_health: "default",
      pot_shuffle: "off",
      hints: "on",
      weapons: "randomized",
      item_pool: "normal",
      item_functionality: "normal",
      spoilers: "on",
      tournament: false,
      allow_quickswap: true,
      pseudoboots: false,
      lang: "en",
      customizer: defaultCustomizerState(),
      customizer_json: null,
    },
    cosmetics: {
      sprite: "Link",
      heart_color: "red",
      heart_speed: "half",
      menu_speed: "normal",
      quickswap: true,
      music: true,
      msu1_resume: true,
      reduce_flashing: false,
      shuffle_sfx: false,
    },
    cosmeticFavorites: {
      sprites: ["Link"],
      heart_colors: ["red", "blue", "green", "yellow"],
      heart_speeds: ["off", "quarter", "half", "normal"],
      menu_speeds: ["instant", "fast", "normal"],
    },
    cosmeticsRandom: {
      sprite_mode: "fixed",
      heart_color_mode: "fixed",
      heart_speed_mode: "fixed",
      menu_speed_mode: "fixed",
    },
    focusedEl: null,
    focusedId: null,
    focusIdBeforeModal: null,
    lastFocusByZone: new WeakMap(),
    editingEl: null,
    modalOpen: false,
    gameRunning: false,
    launchingLock: false,
  };

  // ---------- API helper ----------
  async function api(path, opts = {}) {
    const res = await fetch(path, {
      headers: { "Content-Type": "application/json" },
      ...opts,
    });
    const text = await res.text();
    let data = {};
    try {
      data = text ? JSON.parse(text) : {};
    } catch {
      data = { detail: text };
    }
    if (!res.ok) {
      throw new Error(data.detail || `Error HTTP ${res.status}`);
    }
    return data;
  }

  function showToast(msg, ms = 3200) {
    const el = document.getElementById("toast");
    el.textContent = msg;
    el.classList.remove("hidden");
    clearTimeout(showToast._t);
    showToast._t = setTimeout(() => el.classList.add("hidden"), ms);
  }

  function setBusy(on, text = null) {
    document.getElementById("busy-text").textContent = text || t("busy.processing");
    document.getElementById("busy-overlay").classList.toggle("hidden", !on);
  }

  async function persistCosmeticSettings(silent = true) {
    if (!state.appSettings) return;
    state.appSettings.default_cosmetics = { ...state.cosmetics };
    state.appSettings.cosmetic_favorites = { ...state.cosmeticFavorites };
    state.appSettings.cosmetics_random = { ...state.cosmeticsRandom };
    await api("/api/settings", { method: "PUT", body: JSON.stringify(state.appSettings) });
    if (!silent) showToast(t("toast.cosmetics_saved"));
  }

  // ---------- Focus Identity & Deterministic Zone Navigation ----------
  function isVisible(el) {
    return Boolean(el && el.isConnected && el.offsetParent !== null && !el.disabled);
  }

  function getActiveScopeRoot() {
    return state.modalOpen
      ? document.getElementById("modal-card")
      : document.getElementById(`tab-${state.activeTab}`);
  }

  function getFocusId(el) {
    if (!el) return null;
    return el.dataset.focusId || el.id || null;
  }

  function findByFocusId(focusId, scopeRoot = getActiveScopeRoot()) {
    if (!focusId || !scopeRoot) return null;
    const byData = scopeRoot.querySelector(`[data-focus-id="${CSS.escape(focusId)}"]`);
    if (isVisible(byData)) return byData;
    const byId = document.getElementById(focusId);
    if (byId && scopeRoot.contains(byId) && isVisible(byId)) return byId;
    return null;
  }

  function getActiveFocusables(root = getActiveScopeRoot()) {
    if (!root) return [];
    return Array.from(root.querySelectorAll(".focusable")).filter(isVisible);
  }

  function setFocus(el) {
    if (state.focusedEl) {
      state.focusedEl.classList.remove("gp-focus");
      const oldCard = state.focusedEl.closest(".card");
      if (oldCard) oldCard.classList.remove("gp-active-card");
    }
    state.focusedEl = el || null;
    state.focusedId = getFocusId(el);
    if (el) {
      el.classList.add("gp-focus");
      const card = el.closest(".card");
      if (card) card.classList.add("gp-active-card");
      if (el.tagName !== "INPUT" && el.tagName !== "TEXTAREA") {
        el.focus({ preventScroll: true });
      }
      el.scrollIntoView({ block: "nearest", inline: "nearest", behavior: "auto" });
    }
  }

  function withPreservedFocus(renderFn, explicitFocusId = null) {
    const targetId = explicitFocusId || state.focusedId || getFocusId(state.focusedEl);
    const wasEditing = Boolean(state.editingEl);
    renderFn();
    if (targetId) {
      const match = findByFocusId(targetId);
      if (match) {
        setFocus(match);
        if (wasEditing && isCyclerElement(match)) {
          state.editingEl = match;
          match.classList.add("gp-editing");
        }
        return;
      }
    }
    // Fallback only if the previously focused element truly no longer exists
    if (!isVisible(state.focusedEl)) {
      const items = getActiveFocusables();
      if (items.length > 0) setFocus(items[0]);
    }
  }

  function focusFirstInActiveScope() {
    const items = getActiveFocusables();
    if (items.length > 0) setFocus(items[0]);
  }

  function isCyclerElement(el) {
    if (!el) return false;
    return Boolean(
      el.dataset.cycler ||
      el.dataset.action === "cycle-gen-mode" ||
      el.dataset.action === "cycle-batch-count"
    );
  }

  function cycleElement(el, delta) {
    if (!el) return;
    if (el.dataset.cycler) {
      handleCycle(el, delta);
    } else if (el.dataset.action === "cycle-gen-mode") {
      cycleGenMode(delta);
    } else if (el.dataset.action === "cycle-batch-count") {
      cycleBatchCount(delta);
    }
  }

  function exitEditMode() {
    if (state.editingEl) {
      state.editingEl.classList.remove("gp-editing");
      state.editingEl = null;
      updateBottomHints();
    }
  }

  function enterEditMode(el) {
    exitEditMode();
    if (!el || !isCyclerElement(el)) return;
    state.editingEl = el;
    el.classList.add("gp-editing");
    updateBottomHints();
  }

  function updateBottomHints() {
    const hints = document.getElementById("bottom-hints");
    if (!hints) return;
    if (state.editingEl) {
      hints.innerHTML = `
        <span class="btn-chip chip-a">${t("hint.editing_badge")}</span>
        <span class="btn-chip">◀ ▶ / L2 R2</span> ${t("hint.editing_change")}
        <span class="btn-chip chip-a">A</span> ${t("hint.editing_confirm")}
        <span class="btn-chip chip-b">B</span> ${t("hint.editing_exit")}
      `;
    } else {
      hints.innerHTML = `
        <span class="btn-chip">L1/R1</span> ${t("hint.tab")}
        <span class="btn-chip">D-Pad</span> ${t("hint.move")}
        <span class="btn-chip">L2/R2</span> ${t("hint.change")}
        <span class="btn-chip chip-a">A</span> ${t("hint.edit_confirm")}
        <span class="btn-chip chip-x">X</span> ${t("hint.gen_play")}
        <span class="btn-chip chip-y">Y</span> ${t("hint.qr")}
        <span class="btn-chip">View</span> ${t("hint.help_fav")}
        <span class="btn-chip chip-b">B</span> ${t("hint.back")}
      `;
    }
  }

  // --- Zone helpers ---
  function getNavZones(root = getActiveScopeRoot()) {
    if (!root) return [];
    const all = Array.from(root.querySelectorAll("[data-nav-zone]"));
    return all.filter((z) => {
      if (!isVisible(z)) return false;
      // Ignore nested zones if any
      if (z.parentElement && z.parentElement.closest("[data-nav-zone]") && root.contains(z.parentElement.closest("[data-nav-zone]"))) {
        return false;
      }
      return getActiveFocusables(z).length > 0;
    });
  }

  function getRowsInContainer(container) {
    // Explicit [data-nav-row] blocks or direct .option-row items in DOM order
    const rows = [];
    const rowNodes = Array.from(container.querySelectorAll("[data-nav-row], .option-row.focusable"));
    const seen = new Set();
    for (const node of rowNodes) {
      if (!isVisible(node)) continue;
      // Skip option-rows already inside an explicit data-nav-row
      if (!node.hasAttribute("data-nav-row") && node.closest("[data-nav-row]") && container.contains(node.closest("[data-nav-row]"))) {
        continue;
      }
      if (node.hasAttribute("data-nav-row")) {
        const items = getActiveFocusables(node).filter((el) => !seen.has(el));
        if (items.length > 0) {
          items.forEach((el) => seen.add(el));
          rows.push(items);
        }
      } else if (!seen.has(node)) {
        seen.add(node);
        rows.push([node]);
      }
    }
    // Any remaining focusables in container not wrapped in data-nav-row
    const leftovers = getActiveFocusables(container).filter((el) => !seen.has(el));
    for (const el of leftovers) {
      rows.push([el]);
    }
    return rows;
  }

  function getGridMatrix(gridZone) {
    const cells = getActiveFocusables(gridZone);
    if (cells.length === 0) return { cells: [], cols: 1, rows: [] };
    const firstTop = cells[0].getBoundingClientRect().top;
    let cols = 1;
    while (cols < cells.length && Math.abs(cells[cols].getBoundingClientRect().top - firstTop) < 14) {
      cols++;
    }
    const rows = [];
    for (let i = 0; i < cells.length; i += cols) {
      rows.push(cells.slice(i, i + cols));
    }
    return { cells, cols, rows };
  }

  function getColumnsInZone(colZone) {
    const colNodes = Array.from(colZone.querySelectorAll(":scope > [data-nav-col], :scope > .card")).filter(
      (c) => isVisible(c) && getActiveFocusables(c).length > 0
    );
    return colNodes.map((colEl) => ({
      el: colEl,
      rows: getRowsInContainer(colEl),
    }));
  }

  function enterZone(zone, fromDir, preferredX = null) {
    // 1. If entering a header bar from below that owns an active sub-tab button, land on that active sub-tab!
    if (fromDir === "up") {
      const activeSubtab = zone.querySelector(".subtab-btn.active.focusable");
      if (isVisible(activeSubtab)) {
        return activeSubtab;
      }
    }

    // 2. Restore exact element/column we last left in this zone (unless it's gone/hidden)
    const rememberedId = state.lastFocusByZone.get(zone);
    if (rememberedId) {
      const remembered = findByFocusId(rememberedId, zone);
      if (isVisible(remembered)) {
        return remembered;
      }
    }

    const kind = zone.dataset.navZone;
    const pickClosestX = (rowItems) => {
      if (preferredX === null || rowItems.length <= 1) return rowItems[0];
      let best = rowItems[0];
      let bestDist = Infinity;
      for (const el of rowItems) {
        const r = el.getBoundingClientRect();
        const dist = Math.abs((r.left + r.width / 2) - preferredX);
        if (dist < bestDist) {
          bestDist = dist;
          best = el;
        }
      }
      return best;
    };

    if (kind === "rows") {
      const rows = getRowsInContainer(zone);
      if (!rows.length) return null;
      const targetRow = fromDir === "down" ? rows[0] : rows[rows.length - 1];
      if (zone.dataset.navEnter === "first") return targetRow[0];
      return pickClosestX(targetRow);
    }

    if (kind === "grid") {
      const { rows } = getGridMatrix(zone);
      if (!rows.length) return null;
      const targetRow = fromDir === "down" ? rows[0] : rows[rows.length - 1];
      return pickClosestX(targetRow);
    }

    if (kind === "columns") {
      const cols = getColumnsInZone(zone);
      if (!cols.length) return null;
      // Default to leftmost column (Col 0) on first entry from above;
      // subsequent re-entries automatically restore the exact column via lastFocusByZone.
      let targetCol = cols[0];
      if (fromDir !== "down" && preferredX !== null && cols.length > 1) {
        let bestDist = Infinity;
        for (const col of cols) {
          const r = col.el.getBoundingClientRect();
          const dist = Math.abs((r.left + r.width / 2) - preferredX);
          if (dist < bestDist) {
            bestDist = dist;
            targetCol = col;
          }
        }
      }
      if (!targetCol.rows.length) return null;
      const targetRow = fromDir === "down" ? targetCol.rows[0] : targetCol.rows[targetCol.rows.length - 1];
      return fromDir === "down" ? targetRow[0] : pickClosestX(targetRow);
    }

    const items = getActiveFocusables(zone);
    return items[0] || null;
  }

  function moveBetweenZones(zones, curZoneIdx, dir, preferredX) {
    if (zones.length === 0) return;
    const curZone = zones[curZoneIdx];
    if (curZone && state.focusedId) {
      state.lastFocusByZone.set(curZone, state.focusedId);
    }
    const nextIdx = (curZoneIdx + (dir === "down" ? 1 : -1) + zones.length) % zones.length;
    const target = enterZone(zones[nextIdx], dir, preferredX);
    if (target) setFocus(target);
  }

  function moveFocus(dir) {
    if (state.editingEl) {
      if (dir === "left" || dir === "up") cycleElement(state.editingEl, -1);
      else if (dir === "right" || dir === "down") cycleElement(state.editingEl, 1);
      return;
    }

    const root = getActiveScopeRoot();
    const items = getActiveFocusables(root);
    if (items.length === 0) return;

    if (!isVisible(state.focusedEl) || !root.contains(state.focusedEl)) {
      const restored = findByFocusId(state.focusedId, root);
      setFocus(restored || items[0]);
      return;
    }

    const cur = state.focusedEl;
    const curRect = cur.getBoundingClientRect();
    const curCenterX = curRect.left + curRect.width / 2;

    const zones = getNavZones(root);
    const curZone = zones.find((z) => z.contains(cur));
    if (!curZone) {
      setFocus(items[0]);
      return;
    }
    const curZoneIdx = zones.indexOf(curZone);
    const kind = curZone.dataset.navZone;

    // --- ZONE TYPE 1: ROWS ---
    if (kind === "rows") {
      const rows = getRowsInContainer(curZone);
      let rIdx = -1;
      let cIdx = -1;
      for (let r = 0; r < rows.length; r++) {
        const pos = rows[r].indexOf(cur);
        if (pos >= 0) { rIdx = r; cIdx = pos; break; }
      }
      if (rIdx < 0) return setFocus(items[0]);

      if (dir === "left" || dir === "right") {
        const row = rows[rIdx];
        if (row.length > 1) {
          const next = (cIdx + (dir === "right" ? 1 : -1) + row.length) % row.length;
          setFocus(row[next]);
        }
        return;
      }

      if (dir === "down") {
        if (rIdx < rows.length - 1) {
          const nextRow = rows[rIdx + 1];
          setFocus(nextRow[Math.min(cIdx, nextRow.length - 1)]);
        } else {
          moveBetweenZones(zones, curZoneIdx, "down", curCenterX);
        }
        return;
      }

      if (dir === "up") {
        if (rIdx > 0) {
          const prevRow = rows[rIdx - 1];
          setFocus(prevRow[Math.min(cIdx, prevRow.length - 1)]);
        } else {
          moveBetweenZones(zones, curZoneIdx, "up", curCenterX);
        }
        return;
      }
    }

    // --- ZONE TYPE 2: GRID ---
    if (kind === "grid") {
      const { rows } = getGridMatrix(curZone);
      let rIdx = -1;
      let cIdx = -1;
      for (let r = 0; r < rows.length; r++) {
        const pos = rows[r].indexOf(cur);
        if (pos >= 0) { rIdx = r; cIdx = pos; break; }
      }
      if (rIdx < 0) return setFocus(items[0]);

      if (dir === "left" || dir === "right") {
        const row = rows[rIdx];
        const next = (cIdx + (dir === "right" ? 1 : -1) + row.length) % row.length;
        setFocus(row[next]);
        return;
      }

      if (dir === "down") {
        if (rIdx < rows.length - 1) {
          const nextRow = rows[rIdx + 1];
          setFocus(nextRow[Math.min(cIdx, nextRow.length - 1)]);
        } else if (curZoneIdx < zones.length - 1) {
          moveBetweenZones(zones, curZoneIdx, "down", curCenterX);
        } else {
          // Bottom of last grid wraps cleanly to top of same column in the grid
          setFocus(rows[0][Math.min(cIdx, rows[0].length - 1)]);
        }
        return;
      }

      if (dir === "up") {
        if (rIdx > 0) {
          const prevRow = rows[rIdx - 1];
          setFocus(prevRow[Math.min(cIdx, prevRow.length - 1)]);
        } else {
          moveBetweenZones(zones, curZoneIdx, "up", curCenterX);
        }
        return;
      }
    }

    // --- ZONE TYPE 3: COLUMNS ---
    if (kind === "columns") {
      const cols = getColumnsInZone(curZone);
      let colIdx = -1;
      let rIdx = -1;
      let itemIdx = -1;

      for (let ci = 0; ci < cols.length; ci++) {
        for (let ri = 0; ri < cols[ci].rows.length; ri++) {
          const pos = cols[ci].rows[ri].indexOf(cur);
          if (pos >= 0) { colIdx = ci; rIdx = ri; itemIdx = pos; break; }
        }
        if (colIdx >= 0) break;
      }
      if (colIdx < 0) return setFocus(items[0]);

      const curCol = cols[colIdx];
      const curRow = curCol.rows[rIdx];

      if (dir === "left" || dir === "right") {
        // First move inside multi-item rows (such as fav chips or tracker buttons)
        if (dir === "right" && itemIdx < curRow.length - 1) {
          setFocus(curRow[itemIdx + 1]);
          return;
        }
        if (dir === "left" && itemIdx > 0) {
          setFocus(curRow[itemIdx - 1]);
          return;
        }
        // At horizontal edge of this column -> move strictly to adjacent column with wrap-around
        if (cols.length > 1) {
          const nextColIdx = (colIdx + (dir === "right" ? 1 : -1) + cols.length) % cols.length;
          const targetCol = cols[nextColIdx];
          const targetRow = targetCol.rows[Math.min(rIdx, targetCol.rows.length - 1)];
          if (targetRow && targetRow.length > 0) {
            setFocus(dir === "right" ? targetRow[0] : targetRow[targetRow.length - 1]);
            return;
          }
        }
        // Single column wrap
        if (curRow.length > 1) {
          setFocus(dir === "right" ? curRow[0] : curRow[curRow.length - 1]);
        }
        return;
      }

      if (dir === "down") {
        if (rIdx < curCol.rows.length - 1) {
          const nextRow = curCol.rows[rIdx + 1];
          setFocus(nextRow[Math.min(itemIdx, nextRow.length - 1)]);
        } else if (curZoneIdx < zones.length - 1) {
          // Another zone exists below (e.g. Updates section in Settings)
          moveBetweenZones(zones, curZoneIdx, "down", curCenterX);
        } else {
          // Last zone on page -> wrap cleanly to Row 0 of THIS SAME column
          setFocus(curCol.rows[0][0]);
        }
        return;
      }

      if (dir === "up") {
        if (rIdx > 0) {
          const prevRow = curCol.rows[rIdx - 1];
          setFocus(prevRow[Math.min(itemIdx, prevRow.length - 1)]);
        } else if (curZoneIdx > 0) {
          // Move up to header zone
          moveBetweenZones(zones, curZoneIdx, "up", curCenterX);
        } else {
          // Wrap to bottom of THIS SAME column
          const lastRow = curCol.rows[curCol.rows.length - 1];
          setFocus(lastRow[0]);
        }
        return;
      }
    }
  }

  function activateFocused() {
    if (!state.focusedEl) return;
    if (state.editingEl) {
      exitEditMode();
      return;
    }
    if (isCyclerElement(state.focusedEl)) {
      enterEditMode(state.focusedEl);
      return;
    }
    if (state.focusedEl.tagName === "INPUT" || state.focusedEl.tagName === "TEXTAREA") {
      state.focusedEl.focus();
      return;
    }
    state.focusedEl.click();
  }

  function handleSecondaryActionOnFocused() {
    if (!state.focusedEl) return;
    if (state.focusedEl.dataset.helpKey) {
      openOptionHelpModal(state.focusedEl.dataset.helpKey);
      return;
    }
    if (state.focusedEl.dataset.action === "select-sprite") {
      const favBtn = state.focusedEl.querySelector('[data-action="toggle-fav-sprite"]');
      if (favBtn) favBtn.click();
    }
  }

  // ---------- Tab Management ----------
  function switchTab(tabId) {
    if (!TABS.includes(tabId)) return;
    exitEditMode();
    state.activeTab = tabId;
    document.querySelectorAll(".tab-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.tab === tabId);
    });
    document.querySelectorAll(".tab-panel").forEach((p) => {
      p.classList.toggle("active", p.id === `tab-${tabId}`);
    });
    document.getElementById("viewport").scrollTop = 0;
    if (tabId === "tracker") refreshTracker();
    if (tabId === "history") refreshHistory();
    if (tabId === "cosmetics" && state.allSpritesLoaded.length === 0) loadSprites();
    setTimeout(() => focusFirstInActiveScope(), 20);
  }

  function cycleTab(delta) {
    const idx = TABS.indexOf(state.activeTab);
    const next = (idx + delta + TABS.length) % TABS.length;
    switchTab(TABS[next]);
  }

  // ---------- Renderers ----------
  function renderStatus() {
    const s = state.status;
    if (!s) return;
    document.getElementById("status-summary").textContent = t("status.summary", {
      ip: s.lan_ip,
      port: s.web_port,
      mode: s.retroarch.mode,
    });

    const pillNet = document.getElementById("pill-net");
    if (s.online_available) {
      pillNet.textContent = t("pill.net_online");
      pillNet.className = "pill pill-ok";
    } else if (s.offline_available) {
      pillNet.textContent = t("pill.net_offline");
      pillNet.className = "pill pill-warn";
    } else {
      pillNet.textContent = t("pill.net_none");
      pillNet.className = "pill pill-bad";
    }

    const pillRom = document.getElementById("pill-rom");
    if (s.base_rom && s.base_rom.valid) {
      pillRom.textContent = t("pill.rom_ok");
      pillRom.className = "pill pill-ok";
    } else {
      pillRom.textContent = t("pill.rom_missing");
      pillRom.className = "pill pill-bad";
    }

    const pillSni = document.getElementById("pill-sni");
    if (s.sni && s.sni.running) {
      const devs = (s.sni.devices || []).length;
      pillSni.textContent = devs > 0 ? t("pill.sni_emu", { count: devs }) : t("pill.sni_on");
      pillSni.className = "pill pill-ok";
    } else {
      pillSni.textContent = t("pill.sni_off");
      pillSni.className = "pill pill-muted";
    }
  }

  function renderHeroSummary() {
    const count = BATCH_COUNTS[state.batchCountIdx];
    const genModes = getGenModes();
    const randomModeLabels = getRandomModeLabels();
    document.getElementById("active-preset-label").textContent = state.activePresetLabel;
    document.getElementById("active-preset-desc").textContent = state.activePresetDesc;
    document.getElementById("gen-mode-value").textContent = `◀ ${genModes[state.genModeIdx].label} ▶`;
    document.getElementById("batch-count-value").textContent =
      `◀ ${count === 1 ? t("play.seed_one") : t("play.seed_many", { count })} ▶`;

    document.getElementById("btn-gen-play").textContent =
      count === 1 ? t("play.gen_play") : t("play.gen_play_many", { count });
    document.getElementById("btn-gen-only").textContent =
      count === 1 ? t("play.gen_only") : t("play.gen_only_many", { count });

    const o = state.options;
    const r = state.cosmeticsRandom;
    const spriteLabel =
      r.sprite_mode === "favorites"
        ? t("play.badge_sprite_fav", { count: state.cosmeticFavorites.sprites.length })
        : r.sprite_mode === "all"
          ? t("play.badge_sprite_all")
          : t("play.badge_sprite_fixed", { sprite: state.cosmetics.sprite });

    const badges = [
      t("play.badge_world", { val: o.world_state }),
      t("play.badge_goal", { val: o.goal }),
      t("play.badge_crystals", { tower: o.tower_open, ganon: o.ganon_open }),
      t("play.badge_dungeons", { val: o.dungeon_items }),
      t("play.badge_swords", { val: o.weapons }),
      o.entrance_shuffle !== "none" ? t("play.badge_entrances", { val: o.entrance_shuffle }) : null,
      o.boss_shuffle !== "none" || o.enemy_shuffle !== "none" ? t("play.badge_enemizer") : null,
      o.customizer && o.customizer.enabled ? t("play.badge_customizer_on") : null,
      o.customizer_json ? t("play.badge_customizer_json") : null,
      state.doorShuffle !== "vanilla" ? t("play.badge_doors", { val: state.doorShuffle }) : null,
      spriteLabel,
      r.heart_color_mode !== "fixed" ? t("play.badge_hearts", { mode: randomModeLabels[r.heart_color_mode] }) : null,
    ].filter(Boolean);

    document.getElementById("active-summary-badges").innerHTML = badges
      .map((b) => `<span class="badge">${b}</span>`)
      .join("");
  }

  function renderPresets() {
    if (!state.schemaData) return;
    const grid = document.getElementById("preset-grid");
    const cards = [];

    for (const [id, p] of Object.entries(state.schemaData.community_presets || {})) {
      cards.push({ id, label: p.label, description: p.description, options: p.options, tag: t("play.tag_official") });
    }
    for (const p of state.schemaData.user_presets || []) {
      cards.push({ id: `user:${p.id}`, label: p.name, description: p.description || t("play.user_preset_default_desc"), options: p.settings, tag: t("play.tag_custom"), rawId: p.id });
    }

    grid.innerHTML = cards
      .map(
        (c) => `
        <div class="preset-card focusable ${state.activePresetId === c.id ? "selected" : ""}"
             data-focus-id="preset:${c.id}"
             data-action="select-preset" data-preset-id="${c.id}" tabindex="0">
          <div class="preset-card-head">
            <span class="preset-card-title">${c.label}</span>
            <span class="preset-tag">${c.tag}</span>
          </div>
          <div class="preset-card-desc">${c.description}</div>
        </div>`
      )
      .join("");
  }

  function renderAllOptions() {
    if (!state.schemaData) return;
    const schema = state.schemaData.schema;
    const container = document.getElementById("options-container");
    document.getElementById("customizer-banner").classList.toggle("hidden", !state.options.customizer_json);

    const groups = [
      {
        title: t("opt.group_logic"),
        fields: [
          { key: "world_state", label: t("opt.f_world_state"), choices: schema.world_state },
          { key: "glitches", label: t("opt.f_glitches"), choices: schema.glitches_required },
          { key: "item_placement", label: t("opt.f_item_placement"), choices: schema.item_placement },
          { key: "accessibility", label: t("opt.f_accessibility"), choices: schema.accessibility },
          { key: "hints", label: t("opt.f_hints"), choices: schema.hints },
          { key: "spoilers", label: t("opt.f_spoilers"), choices: schema.spoilers },
          { key: "tournament", label: t("opt.f_tournament"), choices: { false: t("common.no"), true: t("common.yes_no_spoiler") }, bool: true },
          { key: "allow_quickswap", label: t("opt.f_allow_quickswap"), choices: { true: t("common.yes"), false: t("common.no") }, bool: true },
          { key: "pseudoboots", label: t("opt.f_pseudoboots"), choices: { false: t("common.no"), true: t("common.yes") }, bool: true },
        ],
      },
      {
        title: t("opt.group_goal"),
        fields: [
          { key: "goal", label: t("opt.f_goal"), choices: schema.goals },
          { key: "tower_open", label: t("opt.f_tower_open"), choices: schema.tower_open },
          { key: "ganon_open", label: t("opt.f_ganon_open"), choices: schema.ganon_open },
          { key: "dungeon_items", label: t("opt.f_dungeon_items"), choices: schema.dungeon_items },
          { key: "entrance_shuffle", label: t("opt.f_entrance_shuffle"), choices: schema.entrance_shuffle },
          {
            key: "__door_shuffle",
            label: t("opt.f_door_shuffle"),
            choices: state.schemaData.offline_door_shuffle,
          },
        ],
      },
      {
        title: t("opt.group_weapons"),
        fields: [
          { key: "weapons", label: t("opt.f_weapons"), choices: schema.weapons },
          { key: "item_pool", label: t("opt.f_item_pool"), choices: schema.item_pool },
          { key: "item_functionality", label: t("opt.f_item_functionality"), choices: schema.item_functionality },
          { key: "boss_shuffle", label: t("opt.f_boss_shuffle"), choices: schema.boss_shuffle },
          { key: "enemy_shuffle", label: t("opt.f_enemy_shuffle"), choices: schema.enemy_shuffle },
          { key: "enemy_damage", label: t("opt.f_enemy_damage"), choices: schema.enemy_damage },
          { key: "enemy_health", label: t("opt.f_enemy_health"), choices: schema.enemy_health },
          { key: "pot_shuffle", label: t("opt.f_pot_shuffle"), choices: schema.pot_shuffle },
        ],
      },
    ];

    container.innerHTML = groups
      .map((g) => {
        const rows = g.fields
          .map((f) => {
            const rawVal = f.key === "__door_shuffle" ? state.doorShuffle : state.options[f.key];
            const strVal = String(rawVal);
            const labelVal = (f.choices && f.choices[strVal]) || strVal;
            return `
              <div class="option-row-wrap">
                <div class="option-row focusable" data-focus-id="cycler:option:${f.key}" data-cycler="option" data-key="${f.key}" data-help-key="${f.key}" data-bool="${f.bool ? "1" : "0"}" tabindex="0">
                  <span class="opt-label">${f.label}</span>
                  <span class="opt-value">◀ ${labelVal} ▶</span>
                </div>
                <button class="help-btn" title="${t("opt.help_tooltip")}" data-action="show-help" data-help-key="${f.key}">?</button>
              </div>`;
          })
          .join("");
        return `<div class="card" data-nav-col><h3 class="card-title">${g.title}</h3><div class="option-list">${rows}</div></div>`;
      })
      .join("");

    for (const g of groups) {
      for (const f of g.fields) {
        const el = container.querySelector(`[data-cycler="option"][data-key="${f.key}"]`);
        if (el) el._choices = f.choices;
      }
    }

    renderCustomizerPanel();
  }

  function renderCustomizerPanel() {
    const cust = state.options.customizer;
    const toggleBtn = document.getElementById("btn-cust-toggle");
    const subBtn = document.getElementById("btn-opt-sub-customizer");
    if (toggleBtn) {
      toggleBtn.textContent = cust.enabled ? t("cust.toggle_on") : t("cust.toggle_off");
      toggleBtn.classList.toggle("btn-primary", cust.enabled);
      toggleBtn.classList.toggle("btn-secondary", !cust.enabled);
    }
    if (subBtn) {
      subBtn.textContent = cust.enabled ? t("opt.sub_customizer_on") : t("opt.sub_customizer");
    }

    const host = document.getElementById("customizer-section-container");
    if (!host) return;

    const yesNo = { false: t("common.no"), true: t("common.yes") };
    const offOn = { "0": t("common.no"), "1": t("common.yes") };
    const rangeChoices = (min, max, step = 1) => {
      const out = {};
      for (let i = min; i <= max; i += step) out[String(i)] = String(i);
      return out;
    };

    let groups = [];
    if (state.custSection === "rules") {
      host.style.gridTemplateColumns = "repeat(2, 1fr)";
      groups = [
        {
          title: t("cust.grp_prizes"),
          cyclerKind: "cust_setting",
          fields: [
            { key: "item.Goal.Required", label: t("cust.f_goal_req"), choices: { "": t("common.auto"), "10": "10", "15": "15", "20": "20", "25": "25", "30": "30", "40": "40", "50": "50" } },
            { key: "item.require.Lamp", label: t("cust.f_require_lamp"), choices: yesNo, bool: true },
            { key: "prize.crossWorld", label: t("cust.f_cross_world"), choices: yesNo, bool: true },
            { key: "prize.shuffleCrystals", label: t("cust.f_shuffle_crystals"), choices: yesNo, bool: true },
            { key: "prize.shufflePendants", label: t("cust.f_shuffle_pendants"), choices: yesNo, bool: true },
            { key: "region.bossNormalLocation", label: t("cust.f_boss_normal"), choices: yesNo, bool: true },
            { key: "region.wildMaps", label: t("cust.f_wild_maps"), choices: yesNo, bool: true },
            { key: "region.wildCompasses", label: t("cust.f_wild_compasses"), choices: yesNo, bool: true },
            { key: "region.wildKeys", label: t("cust.f_wild_keys"), choices: yesNo, bool: true },
            { key: "region.wildBigKeys", label: t("cust.f_wild_big_keys"), choices: yesNo, bool: true },
          ],
        },
        {
          title: t("cust.grp_rom"),
          cyclerKind: "cust_setting",
          fields: [
            { key: "rom.dungeonCount", label: t("cust.f_dungeon_count"), choices: { off: "Off", on: t("cust.v_always_on"), pickup: t("cust.v_on_compass") } },
            { key: "rom.freeItemMenu", label: t("cust.f_free_item_menu"), choices: yesNo, bool: true },
            { key: "rom.freeItemText", label: t("cust.f_free_item_text"), choices: yesNo, bool: true },
            { key: "rom.mapOnPickup", label: t("cust.f_map_on_pickup"), choices: yesNo, bool: true },
            { key: "rom.timerMode", label: t("cust.f_timer_mode"), choices: { off: "Off", stopwatch: t("cust.v_stopwatch"), "countdown-ohko": "Countdown OHKO", "countdown-continue": "Countdown Continue", "countdown-stop": "Countdown Stop" } },
            { key: "rom.timerStart", label: t("cust.f_timer_start"), choices: { "": t("common.auto"), "600": "10 min", "1800": "30 min", "3600": "60 min", "5400": "90 min", "7200": "120 min" } },
            { key: "item.value.GreenClock", label: t("cust.f_green_clock"), choices: { "": `${t("common.auto")} (+4m)`, "60": "+1m", "240": "+4m", "600": "+10m" } },
            { key: "item.value.BlueClock", label: t("cust.f_blue_clock"), choices: { "": `${t("common.auto")} (+2m)`, "60": "+1m", "120": "+2m", "300": "+5m" } },
            { key: "item.value.RedClock", label: t("cust.f_red_clock"), choices: { "": `${t("common.auto")} (-2m)`, "-60": "-1m", "-120": "-2m", "-300": "-5m" } },
            { key: "rom.rupeeBow", label: t("cust.f_rupee_bow"), choices: yesNo, bool: true },
            { key: "rom.genericKeys", label: t("cust.f_generic_keys"), choices: yesNo, bool: true },
            { key: "spoil.BootsLocation", label: t("cust.f_boots_hint"), choices: yesNo, bool: true },
          ],
        },
      ];
    } else if (state.custSection === "glitches") {
      host.style.gridTemplateColumns = "repeat(3, 1fr)";
      groups = [
        {
          title: t("cust.grp_move_glitches"),
          cyclerKind: "cust_glitch",
          fields: [
            { key: "canBombJump", label: "Bomb Jump", choices: yesNo, bool: true, helpKey: "cust_glitches" },
            { key: "canBootsClip", label: "Boots Clip", choices: yesNo, bool: true, helpKey: "cust_glitches" },
            { key: "canSuperSpeed", label: "Super Speed", choices: yesNo, bool: true, helpKey: "cust_glitches" },
            { key: "canFakeFlipper", label: "Fake Flipper", choices: yesNo, bool: true, helpKey: "cust_glitches" },
            { key: "canWaterWalk", label: "Water Walk", choices: yesNo, bool: true, helpKey: "cust_glitches" },
          ],
        },
        {
          title: t("cust.grp_bunny_glitches"),
          cyclerKind: "cust_glitch",
          fields: [
            { key: "canSuperBunny", label: "Super Bunny", choices: yesNo, bool: true, helpKey: "cust_glitches" },
            { key: "canBunnySurf", label: "Bunny Surf", choices: yesNo, bool: true, helpKey: "cust_glitches" },
            { key: "canBunnyRevive", label: "Bunny Revival", choices: yesNo, bool: true, helpKey: "cust_glitches" },
            { key: "canMirrorClip", label: "Mirror Clip", choices: yesNo, bool: true, helpKey: "cust_glitches" },
            { key: "canMirrorWrap", label: "Mirror Wrap", choices: yesNo, bool: true, helpKey: "cust_glitches" },
          ],
        },
        {
          title: t("cust.grp_major_glitches"),
          cyclerKind: "cust_glitch",
          fields: [
            { key: "canDungeonRevive", label: "Dungeon Revival", choices: yesNo, bool: true, helpKey: "cust_glitches" },
            { key: "canWaterFairyRevive", label: "Water Fairy Revival", choices: yesNo, bool: true, helpKey: "cust_glitches" },
            { key: "canOneFrameClipOW", label: "1-Frame Clip (OW)", choices: yesNo, bool: true, helpKey: "cust_glitches" },
            { key: "canOneFrameClipUW", label: "1-Frame Clip (UW)", choices: yesNo, bool: true, helpKey: "cust_glitches" },
            { key: "canOWYBA", label: "Overworld YBA", choices: yesNo, bool: true, helpKey: "cust_glitches" },
          ],
        },
      ];
    } else if (state.custSection === "eq") {
      host.style.gridTemplateColumns = "repeat(3, 1fr)";
      const bottleChoices = {
        "0": t("cust.bottle_0"),
        "1": t("cust.bottle_1"),
        "2": t("cust.bottle_2"),
        "3": t("cust.bottle_3"),
        "4": t("cust.bottle_4"),
        "5": t("cust.bottle_5"),
        "6": t("cust.bottle_6"),
        "7": t("cust.bottle_7"),
      };
      groups = [
        {
          title: t("cust.grp_eq_main"),
          cyclerKind: "cust_eq",
          fields: [
            { key: "BossHeartContainer", label: t("cust.eq_hearts"), choices: rangeChoices(3, 20), int: true },
            { key: "ProgressiveSword", label: t("cust.eq_sword"), choices: { "0": t("cust.bottle_0"), "1": t("cust.sword_1"), "2": t("cust.sword_2"), "3": t("cust.sword_3"), "4": t("cust.sword_4") }, int: true },
            { key: "ProgressiveShield", label: t("cust.eq_shield"), choices: { "0": t("common.none"), "1": t("cust.shield_1"), "2": t("cust.shield_2"), "3": t("cust.shield_3") }, int: true },
            { key: "ProgressiveArmor", label: t("cust.eq_armor"), choices: { "0": t("cust.armor_0"), "1": t("cust.armor_1"), "2": t("cust.armor_2") }, int: true },
            { key: "ProgressiveGlove", label: t("cust.eq_glove"), choices: { "0": t("common.none"), "1": "Power Glove", "2": "Titan's Mitt" }, int: true },
            { key: "ProgressiveBow", label: t("cust.eq_bow"), choices: { "0": t("common.none"), "1": t("cust.bow_1"), "2": t("cust.bow_2"), "3": t("cust.bow_3") }, int: true },
            { key: "Boomerang", label: t("cust.eq_boomerang"), choices: { "0": t("common.none"), "1": t("cust.boom_1"), "2": t("cust.boom_2"), "3": t("cust.boom_3") }, int: true },
            { key: "Ocarina", label: t("cust.eq_ocarina"), choices: { "0": t("cust.bottle_0"), "1": t("cust.flute_1"), "2": t("cust.flute_2") }, int: true },
            { key: "Rupees", label: t("cust.eq_rupees"), choices: { "0": "0", "100": "100", "300": "300", "500": "500", "999": "999" }, int: true },
            { key: "Bottle1", label: t("cust.eq_bottle", { n: 1 }), choices: bottleChoices, int: true },
            { key: "Bottle2", label: t("cust.eq_bottle", { n: 2 }), choices: bottleChoices, int: true },
          ],
        },
        {
          title: t("cust.grp_eq_tools"),
          cyclerKind: "cust_eq",
          fields: [
            { key: "PegasusBoots", label: t("cust.eq_boots"), choices: offOn, int: true },
            { key: "MoonPearl", label: t("cust.eq_pearl"), choices: offOn, int: true },
            { key: "Flippers", label: t("cust.eq_flippers"), choices: offOn, int: true },
            { key: "MagicMirror", label: t("cust.eq_mirror"), choices: offOn, int: true },
            { key: "Lamp", label: t("cust.eq_lamp"), choices: offOn, int: true },
            { key: "Hookshot", label: t("cust.eq_hookshot"), choices: offOn, int: true },
            { key: "Hammer", label: t("cust.eq_hammer"), choices: offOn, int: true },
            { key: "FireRod", label: t("cust.eq_firerod"), choices: offOn, int: true },
            { key: "IceRod", label: t("cust.eq_icerod"), choices: offOn, int: true },
            { key: "CaneOfSomaria", label: t("cust.eq_somaria"), choices: offOn, int: true },
            { key: "CaneOfByrna", label: t("cust.eq_byrna"), choices: offOn, int: true },
          ],
        },
        {
          title: t("cust.grp_eq_magic"),
          cyclerKind: "cust_eq",
          fields: [
            { key: "Cape", label: t("cust.eq_cape"), choices: offOn, int: true },
            { key: "BookOfMudora", label: t("cust.eq_book"), choices: offOn, int: true },
            { key: "BugCatchingNet", label: t("cust.eq_net"), choices: offOn, int: true },
            { key: "Shovel", label: t("cust.eq_shovel"), choices: offOn, int: true },
            { key: "Powder", label: t("cust.eq_powder"), choices: offOn, int: true },
            { key: "Mushroom", label: t("cust.eq_mushroom"), choices: offOn, int: true },
            { key: "Bombos", label: t("cust.eq_bombos"), choices: offOn, int: true },
            { key: "Ether", label: t("cust.eq_ether"), choices: offOn, int: true },
            { key: "Quake", label: t("cust.eq_quake"), choices: offOn, int: true },
            { key: "HalfMagic", label: t("cust.eq_half_magic"), choices: offOn, int: true },
            { key: "Bottle3", label: t("cust.eq_bottle", { n: 3 }), choices: bottleChoices, int: true },
            { key: "Bottle4", label: t("cust.eq_bottle", { n: 4 }), choices: bottleChoices, int: true },
          ],
        },
      ];
    } else {
      host.style.gridTemplateColumns = "repeat(3, 1fr)";
      groups = [
        {
          title: t("cust.grp_pool_prog"),
          cyclerKind: "cust_pool",
          fields: [
            { key: "ProgressiveSword", label: t("cust.pool_swords"), choices: rangeChoices(0, 8), int: true },
            { key: "ProgressiveBow", label: t("cust.pool_bows"), choices: rangeChoices(0, 6), int: true },
            { key: "ProgressiveGlove", label: t("cust.pool_gloves"), choices: rangeChoices(0, 6), int: true },
            { key: "ProgressiveArmor", label: t("cust.pool_armors"), choices: rangeChoices(0, 6), int: true },
            { key: "ProgressiveShield", label: t("cust.pool_shields"), choices: rangeChoices(0, 6), int: true },
            { key: "SilverArrowUpgrade", label: t("cust.pool_silver"), choices: rangeChoices(0, 4), int: true },
            { key: "BottleWithRandom", label: t("cust.pool_bottles"), choices: rangeChoices(0, 8), int: true },
          ],
        },
        {
          title: t("cust.grp_pool_life"),
          cyclerKind: "cust_pool",
          fields: [
            { key: "BossHeartContainer", label: t("cust.pool_hearts"), choices: rangeChoices(0, 20), int: true },
            { key: "PieceOfHeart", label: t("cust.pool_poh"), choices: rangeChoices(0, 32, 4), int: true },
            { key: "TriforcePiece", label: t("cust.pool_triforce"), choices: rangeChoices(0, 50, 5), int: true },
            { key: "HalfMagic", label: t("cust.pool_half_magic"), choices: rangeChoices(0, 4), int: true },
            { key: "QuarterMagic", label: t("cust.pool_quarter_magic"), choices: rangeChoices(0, 4), int: true },
            { key: "ThreeBombs", label: t("cust.pool_bombs"), choices: rangeChoices(0, 24, 2), int: true },
            { key: "TenArrows", label: t("cust.pool_arrows"), choices: rangeChoices(0, 24, 2), int: true },
          ],
        },
        {
          title: t("cust.grp_pool_clocks"),
          cyclerKind: "cust_pool",
          fields: [
            { key: "GreenClock", label: t("cust.pool_green_clock"), choices: rangeChoices(0, 20), int: true },
            { key: "BlueClock", label: t("cust.pool_blue_clock"), choices: rangeChoices(0, 20), int: true },
            { key: "RedClock", label: t("cust.pool_red_clock"), choices: rangeChoices(0, 20), int: true },
            { key: "Rupoor", label: t("cust.pool_rupoor"), choices: rangeChoices(0, 20), int: true },
            { key: "Nothing", label: t("cust.pool_nothing"), choices: rangeChoices(0, 30, 2), int: true },
            { key: "BigKeyA2", label: t("cust.pool_gt_bigkey"), choices: rangeChoices(0, 4), int: true },
            { key: "KeyA2", label: t("cust.pool_gt_keys"), choices: rangeChoices(0, 8), int: true },
          ],
        },
      ];
    }

    host.innerHTML = groups
      .map((g) => {
        const rows = g.fields
          .map((f) => {
            let rawVal;
            if (g.cyclerKind === "cust_setting") rawVal = cust.custom_settings[f.key];
            else if (g.cyclerKind === "cust_glitch") rawVal = cust.custom_glitches[f.key];
            else if (g.cyclerKind === "cust_eq") rawVal = cust.starting_equipment[f.key];
            else rawVal = cust.item_pool_overrides[f.key];

            const strVal = String(rawVal ?? "");
            const labelVal = (f.choices && f.choices[strVal]) || strVal;
            const helpKey = f.helpKey || (g.cyclerKind === "cust_setting" ? `cust_${f.key}` : "");
            const helpHtml = helpKey
              ? `<button class="help-btn" title="${t("opt.help_tooltip")}" data-action="show-help" data-help-key="${helpKey}">?</button>`
              : "";
            return `
              <div class="option-row-wrap">
                <div class="option-row focusable"
                     data-focus-id="cycler:${g.cyclerKind}:${f.key}"
                     data-cycler="${g.cyclerKind}"
                     data-key="${f.key}"
                     ${helpKey ? `data-help-key="${helpKey}"` : ""}
                     data-bool="${f.bool ? "1" : "0"}"
                     data-int="${f.int ? "1" : "0"}"
                     tabindex="0">
                  <span class="opt-label">${f.label}</span>
                  <span class="opt-value">◀ ${labelVal} ▶</span>
                </div>
                ${helpHtml}
              </div>`;
          })
          .join("");
        return `<div class="card" data-nav-col><h3 class="card-title">${g.title}</h3><div class="option-list">${rows}</div></div>`;
      })
      .join("");

    for (const g of groups) {
      for (const f of g.fields) {
        const el = host.querySelector(`[data-cycler="${g.cyclerKind}"][data-key="${f.key}"]`);
        if (el) el._choices = f.choices;
      }
    }
  }

  function renderCosmetics() {
    const heartColorLabels = getHeartColorLabels();
    const heartSpeedLabels = getHeartSpeedLabels();
    const menuSpeedLabels = getMenuSpeedLabels();
    const randomModeLabels = getRandomModeLabels();

    // 1. Randomization mode cyclers
    const randControls = [
      { key: "sprite_mode", label: t("cos.f_sprite"), choices: randomModeLabels },
      { key: "heart_color_mode", label: t("cos.f_heart_color"), choices: randomModeLabels },
      { key: "heart_speed_mode", label: t("cos.f_heart_speed"), choices: randomModeLabels },
      { key: "menu_speed_mode", label: t("cos.f_menu_speed"), choices: randomModeLabels },
    ];
    const randHost = document.getElementById("cosmetics-random-controls");
    randHost.innerHTML = randControls
      .map((c) => {
        const val = String(state.cosmeticsRandom[c.key] || "fixed");
        return `
          <div class="option-row focusable" data-focus-id="cycler:cosmetic_rand:${c.key}" data-cycler="cosmetic_rand" data-key="${c.key}" tabindex="0">
            <span class="opt-label">${c.label}</span>
            <span class="opt-value">◀ ${c.choices[val] || val} ▶</span>
          </div>`;
      })
      .join("");
    for (const c of randControls) {
      const el = randHost.querySelector(`[data-key="${c.key}"]`);
      if (el) el._choices = c.choices;
    }

    // 2. Favorite chips for colors, heart speed, menu speed
    const renderChipGroup = (containerId, favField, labelsMap) => {
      const selectedList = state.cosmeticFavorites[favField] || [];
      document.getElementById(containerId).innerHTML = Object.entries(labelsMap)
        .map(([k, lbl]) => {
          const active = selectedList.includes(k);
          return `
            <button class="fav-chip focusable ${active ? "active" : ""}"
                    data-focus-id="favchip:${favField}:${k}"
                    data-action="toggle-fav-chip" data-fav-field="${favField}" data-value="${k}">
              ${active ? "★" : "☆"} ${lbl}
            </button>`;
        })
        .join("");
    };
    renderChipGroup("fav-heart-colors", "heart_colors", heartColorLabels);
    renderChipGroup("fav-heart-speeds", "heart_speeds", heartSpeedLabels);
    renderChipGroup("fav-menu-speeds", "menu_speeds", menuSpeedLabels);

    // 3. Base fixed cosmetics controls (with ? help buttons)
    const controls = [
      { key: "heart_color", label: t("cos.f_heart_color"), choices: heartColorLabels },
      { key: "heart_speed", label: t("cos.f_heart_speed"), choices: heartSpeedLabels },
      { key: "menu_speed", label: t("cos.f_menu_speed"), choices: menuSpeedLabels },
      { key: "quickswap", label: t("cos.f_quickswap"), choices: { true: t("common.enabled"), false: t("common.disabled") }, bool: true },
      { key: "music", label: t("cos.f_music"), choices: { true: t("cos.music_on"), false: t("cos.music_off") }, bool: true },
      { key: "msu1_resume", label: t("cos.f_msu1"), choices: { true: t("common.enabled"), false: t("common.disabled") }, bool: true },
      { key: "reduce_flashing", label: t("cos.f_flashing"), choices: { false: t("common.no"), true: t("common.yes") }, bool: true },
      { key: "shuffle_sfx", label: t("cos.f_sfx"), choices: { false: t("common.no"), true: t("common.yes") }, bool: true },
    ];

    const host = document.getElementById("cosmetics-controls");
    host.innerHTML = controls
      .map((c) => {
        const val = String(state.cosmetics[c.key]);
        const helpKey = `cosmetic_${c.key}`;
        return `
          <div class="option-row-wrap">
            <div class="option-row focusable" data-focus-id="cycler:cosmetic:${c.key}" data-cycler="cosmetic" data-key="${c.key}" data-help-key="${helpKey}" data-bool="${c.bool ? "1" : "0"}" tabindex="0">
              <span class="opt-label">${c.label}</span>
              <span class="opt-value">◀ ${c.choices[val] || val} ▶</span>
            </div>
            <button class="help-btn" title="${t("cos.help_tooltip")}" data-action="show-help" data-help-key="${helpKey}">?</button>
          </div>`;
      })
      .join("");

    for (const c of controls) {
      const el = host.querySelector(`[data-cycler="cosmetic"][data-key="${c.key}"]`);
      if (el) el._choices = c.choices;
    }

    document.getElementById("selected-sprite-name").textContent = state.cosmetics.sprite;
    document.getElementById("fav-sprites-count").textContent = String((state.cosmeticFavorites.sprites || []).length);

    const favFilterBtn = document.getElementById("btn-toggle-fav-sprites");
    favFilterBtn.classList.toggle("btn-active-filter", state.showOnlyFavSprites);
    favFilterBtn.textContent = state.showOnlyFavSprites
      ? t("cos.only_favs_count", { count: state.cosmeticFavorites.sprites.length })
      : t("cos.only_favs");
  }

  function renderSprites() {
    const grid = document.getElementById("sprite-grid");
    const favSet = new Set((state.cosmeticFavorites.sprites || []).map((s) => s.toLowerCase()));
    if (!state.sprites.length) {
      grid.innerHTML = `<div class="muted" style="grid-column:1/-1;padding:12px;">${t("cos.no_sprites")}</div>`;
      return;
    }
    grid.innerHTML = state.sprites
      .map((sp) => {
        const selected = sp.name === state.cosmetics.sprite;
        const isFav = favSet.has(sp.name.toLowerCase());
        const imgHtml = sp.preview
          ? `<img src="${sp.preview}" alt="${sp.name}" loading="lazy" />`
          : `<div style="height:48px;display:grid;place-items:center;font-size:22px;">🧝</div>`;
        return `
          <div class="sprite-item focusable ${selected ? "selected" : ""}" data-focus-id="sprite:${sp.name}" data-action="select-sprite" data-sprite="${sp.name}" tabindex="0">
            <button class="sprite-fav-btn ${isFav ? "is-fav" : ""}" data-action="toggle-fav-sprite" data-sprite="${sp.name}" title="${isFav ? t("cos.sprite_rem_fav") : t("cos.sprite_add_fav")}">
              ${isFav ? "★" : "☆"}
            </button>
            ${imgHtml}
            <div class="sprite-name">${sp.name}</div>
            <div class="sprite-author">${sp.author || ""}</div>
          </div>`;
      })
      .join("");
  }

  function renderHistory() {
    const host = document.getElementById("history-list");
    if (!state.history.length) {
      host.innerHTML = `<div class="card muted">${t("hist.empty_html")}</div>`;
      return;
    }
    const locale = I18N.getLang() === "es" ? "es-ES" : "en-US";
    host.innerHTML = state.history
      .map((item) => {
        const codeBadges = (item.file_select_code || [])
          .map((c) => `<span class="badge">${c}</span>`)
          .join("");
        const cos = item.cosmetics || {};
        const cosBadge = cos.sprite
          ? `<span class="badge">🧝 ${cos.sprite}${cos.heart_color ? ` · ♥ ${cos.heart_color}` : ""}</span>`
          : "";
        const dateStr = new Date(item.created_at).toLocaleString(locale);
        return `
          <div class="history-item">
            <div class="history-meta">
              <div class="history-title">${item.name} <span class="preset-tag">${item.source}</span></div>
              <div class="muted">${dateStr} · <code>${item.rom_path}</code></div>
              <div class="code-badges">${cosBadge}${codeBadges}</div>
            </div>
            <div class="btn-row" data-nav-row>
              <button class="btn btn-primary btn-sm focusable" data-focus-id="hist:play:${item.id}" data-action="launch-history" data-id="${item.id}" data-rom="${item.rom_path}">${t("hist.btn_play")}</button>
              <button class="btn btn-secondary btn-sm focusable" data-focus-id="hist:qr:${item.id}" data-action="history-qr" data-id="${item.id}">${t("hist.btn_qr")}</button>
              ${item.spoiler_path ? `<button class="btn btn-ghost btn-sm focusable" data-focus-id="hist:spoiler:${item.id}" data-action="view-spoiler" data-id="${item.id}">${t("hist.btn_spoiler")}</button>` : ""}
              <button class="btn btn-danger btn-sm focusable" data-focus-id="hist:del:${item.id}" data-action="delete-history" data-id="${item.id}">${t("hist.btn_delete")}</button>
            </div>
          </div>`;
      })
      .join("");
  }

  function renderSettings() {
    if (!state.appSettings || !state.status) return;
    const s = state.appSettings;
    const romInfo = state.status.base_rom;
    document.getElementById("rom-status-detail").textContent = romInfo.valid
      ? t("set.rom_valid", {
          header: romInfo.headered ? t("set.rom_headered") : t("set.rom_unheadered"),
          path: romInfo.path,
        })
      : romInfo.reason;
    document.getElementById("input-base-rom").value = s.base_rom_path || romInfo.path || "";
    document.getElementById("input-roms-out").value = s.roms_output_dir || "";

    const ra = state.status.retroarch;
    const coreChoices = { auto: t("set.core_auto") };
    for (const c of ra.available_cores || []) {
      coreChoices[c.path] = `${c.name} (${c.mode})`;
    }

    const cyclers = [
      { key: "ui_language", label: t("set.f_language"), choices: { en: "English", es: "Español" } },
      { key: "retroarch_mode", label: t("set.f_ra_mode"), choices: { auto: t("set.ra_auto"), flatpak: t("set.ra_flatpak"), native: t("set.ra_native") } },
      { key: "retroarch_core", label: t("set.f_ra_core"), choices: coreChoices },
      { key: "auto_start_sni", label: t("set.f_auto_sni"), choices: { true: t("common.yes"), false: t("common.no") }, bool: true },
      { key: "prefer_offline", label: t("set.f_prefer_offline"), choices: { false: t("common.no"), true: t("common.yes") }, bool: true },
    ];

    const host = document.getElementById("settings-cyclers");
    host.innerHTML = cyclers
      .map((c) => {
        const val = String(s[c.key] ?? (c.key === "ui_language" ? "en" : ""));
        return `
          <div class="option-row focusable" data-focus-id="cycler:setting:${c.key}" data-cycler="setting" data-key="${c.key}" data-bool="${c.bool ? "1" : "0"}" tabindex="0">
            <span class="opt-label">${c.label}</span>
            <span class="opt-value">◀ ${c.choices[val] || val} ▶</span>
          </div>`;
      })
      .join("");

    for (const c of cyclers) {
      const el = host.querySelector(`[data-key="${c.key}"]`);
      if (el) el._choices = c.choices;
    }

    document.getElementById("ra-cores-info").innerHTML = `
      <div class="kv-row"><span>${t("set.kv_ra_detected")}</span><strong>${ra.mode}</strong></div>
      <div class="kv-row"><span>${t("set.kv_core_active")}</span><code>${ra.selected_core || t("common.none")}</code></div>
      <div class="kv-row"><span>${t("set.kv_udp_port")}</span><code>${s.retroarch_udp_port}</code></div>
      <div class="kv-row"><span>${t("set.kv_sni_port")}</span><code>${s.sni_ws_port} / ${s.sni_legacy_port}</code></div>
    `;
  }

  function renderUpdatesReport(components) {
    const host = document.getElementById("updates-status-list");
    if (!host || !components) return;
    const statusLabels = {
      up_to_date: t("upd.st_up_to_date"),
      ready: t("upd.st_ready"),
      updated: t("upd.st_updated"),
      update_available: t("upd.st_update_available"),
      warning_new_options: t("upd.st_warning_new_options"),
      updated_with_warning: t("upd.st_updated_with_warning"),
      blocked_breaking_change: t("upd.st_blocked_breaking_change"),
      error: t("upd.st_error"),
    };

    host.innerHTML = Object.entries(components)
      .map(([compKey, c]) => {
        const badge = statusLabels[c.status] || c.status;
        const ver = c.current && c.latest ? `<div class="muted">${c.current} → ${c.latest}</div>` : "";
        const msg = c.message || (c.commit_message ? t("upd.last_commit", { msg: c.commit_message }) : "");
        return `
          <div class="update-item focusable status-${c.status}" data-focus-id="upd:${compKey}" tabindex="0">
            <div class="update-head">
              <span>${c.name}</span>
              <span class="preset-tag">${badge}</span>
            </div>
            ${ver}
            ${msg ? `<div class="update-msg">${msg}</div>` : ""}
          </div>`;
      })
      .join("");
    host.scrollIntoView({ behavior: "auto", block: "end" });
  }

  function openUpdatesResultModal(res) {
    const title = res.any_blocked
      ? t("upd.modal_blocked")
      : res.any_warning
        ? t("upd.modal_warn")
        : t("upd.modal_ok");

    const rows = Object.values(res.components || {})
      .map(
        (c) => `
          <div class="update-item status-${c.status}">
            <div class="update-head">
              <span>${c.name}</span>
              <span class="preset-tag">${c.status}</span>
            </div>
            <div class="update-msg">${c.message || ""}</div>
          </div>`
      )
      .join("");

    const footerNote = res.any_blocked
      ? `<p class="muted" style="color:#ffaaaa;">${t("upd.modal_blocked_note_html")}</p>`
      : "";

    openModal(
      title,
      `${footerNote}<div class="option-list">${rows}</div>`,
      `<div data-nav-row><button class="btn btn-primary focusable" data-focus-id="modal:ok" data-action="close-modal">${t("common.got_it_b")}</button></div>`
    );
  }

  // ---------- Cycling & Actions ----------
  function cycleGenMode(delta) {
    state.genModeIdx = (state.genModeIdx + delta + GEN_MODE_KEYS.length) % GEN_MODE_KEYS.length;
    renderHeroSummary();
  }

  function cycleBatchCount(delta) {
    state.batchCountIdx = (state.batchCountIdx + delta + BATCH_COUNTS.length) % BATCH_COUNTS.length;
    renderHeroSummary();
  }

  function syncActivePresetTextForLanguage() {
    if (state.activePresetId === "custom") {
      state.activePresetLabel = t("play.custom_preset_label");
      state.activePresetDesc = t("play.custom_preset_desc");
      return;
    }
    if (state.activePresetId && !state.activePresetId.startsWith("user:") && state.schemaData) {
      const found = (state.schemaData.community_presets || {})[state.activePresetId];
      if (found) {
        state.activePresetLabel = found.label;
        state.activePresetDesc = found.description;
      }
    }
  }

  async function applyLanguageChange(newLang, focusId = "cycler:setting:ui_language") {
    const normalized = I18N.setLang(newLang);
    if (state.appSettings) {
      state.appSettings.ui_language = normalized;
    }
    I18N.applyStatic();
    updateBottomHints();

    try {
      if (state.appSettings) {
        await api("/api/settings", { method: "PUT", body: JSON.stringify(state.appSettings) });
      }
      const [schemaData, status] = await Promise.all([
        api(`/api/schema?lang=${encodeURIComponent(normalized)}`),
        api("/api/status"),
      ]);
      state.schemaData = schemaData;
      state.status = status;
    } catch {
      // Keep UI switched even if backend refresh fails temporarily
    }

    syncActivePresetTextForLanguage();
    withPreservedFocus(() => {
      renderStatus();
      renderHeroSummary();
      renderPresets();
      renderAllOptions();
      renderCosmetics();
      if (state.allSpritesLoaded.length > 0) renderSprites();
      renderHistory();
      renderSettings();
    }, focusId);
    showToast(t("toast.lang_changed"));
  }

  function handleCycle(el, delta) {
    const kind = el.dataset.cycler;
    const key = el.dataset.key;
    const isBool = el.dataset.bool === "1";
    const isInt = el.dataset.int === "1";
    const choices = el._choices || {};
    const keys = Object.keys(choices);
    if (!keys.length) return;

    let current;
    if (kind === "option") {
      current = String(key === "__door_shuffle" ? state.doorShuffle : state.options[key]);
    } else if (kind === "cust_setting") {
      current = String(state.options.customizer.custom_settings[key] ?? "");
    } else if (kind === "cust_glitch") {
      current = String(Boolean(state.options.customizer.custom_glitches[key]));
    } else if (kind === "cust_eq") {
      current = String(state.options.customizer.starting_equipment[key] ?? 0);
    } else if (kind === "cust_pool") {
      current = String(state.options.customizer.item_pool_overrides[key] ?? 0);
    } else if (kind === "cosmetic") {
      current = String(state.cosmetics[key]);
    } else if (kind === "cosmetic_rand") {
      current = String(state.cosmeticsRandom[key]);
    } else if (kind === "setting") {
      current = String(state.appSettings[key] ?? (key === "ui_language" ? "en" : ""));
    }

    const idx = Math.max(0, keys.indexOf(current));
    const nextKey = keys[(idx + delta + keys.length) % keys.length];
    const nextVal = isBool ? nextKey === "true" : isInt ? parseInt(nextKey, 10) : nextKey;
    const focusId = `cycler:${kind}:${key}`;

    if (kind === "setting" && key === "ui_language") {
      applyLanguageChange(nextVal, focusId);
      return;
    }

    withPreservedFocus(() => {
      if (kind === "option") {
        if (key === "__door_shuffle") state.doorShuffle = nextVal;
        else state.options[key] = nextVal;
        state.activePresetId = "custom";
        state.activePresetLabel = t("play.custom_preset_label");
        state.activePresetDesc = t("play.custom_preset_desc");
        renderAllOptions();
        renderHeroSummary();
        renderPresets();
      } else if (kind === "cust_setting") {
        state.options.customizer.enabled = true;
        state.options.customizer.custom_settings[key] = nextVal;
        renderCustomizerPanel();
        renderHeroSummary();
      } else if (kind === "cust_glitch") {
        state.options.customizer.enabled = true;
        state.options.customizer.custom_glitches[key] = nextVal;
        renderCustomizerPanel();
        renderHeroSummary();
      } else if (kind === "cust_eq") {
        state.options.customizer.enabled = true;
        state.options.customizer.starting_equipment[key] = nextVal;
        renderCustomizerPanel();
        renderHeroSummary();
      } else if (kind === "cust_pool") {
        state.options.customizer.enabled = true;
        state.options.customizer.item_pool_overrides[key] = nextVal;
        renderCustomizerPanel();
        renderHeroSummary();
      } else if (kind === "cosmetic") {
        state.cosmetics[key] = nextVal;
        renderCosmetics();
        renderHeroSummary();
      } else if (kind === "cosmetic_rand") {
        state.cosmeticsRandom[key] = nextVal;
        renderCosmetics();
        renderHeroSummary();
        persistCosmeticSettings(true).catch(() => {});
      } else if (kind === "setting") {
        state.appSettings[key] = nextVal;
        renderSettings();
      }
    }, focusId);
  }

  function applyPresetById(presetId) {
    let found = null;
    if (presetId.startsWith("user:")) {
      const rawId = presetId.slice(5);
      const u = (state.schemaData.user_presets || []).find((p) => p.id === rawId);
      if (u) found = { label: u.name, description: u.description || t("play.user_preset_default_desc"), options: u.settings };
    } else {
      found = (state.schemaData.community_presets || {})[presetId];
    }
    if (!found) return;

    withPreservedFocus(() => {
      state.activePresetId = presetId;
      state.activePresetLabel = found.label;
      state.activePresetDesc = found.description;
      state.options = {
        ...state.options,
        ...found.options,
        customizer_json: null,
      };
      renderHeroSummary();
      renderPresets();
      renderAllOptions();
    }, `preset:${presetId}`);
    showToast(t("toast.preset_selected", { label: found.label }));
  }

  // ---------- Backend Operations ----------
  async function refreshStatus() {
    state.status = await api("/api/status");
    renderStatus();
    if (state.appSettings) {
      withPreservedFocus(() => renderSettings());
    }
  }

  async function refreshHistory() {
    const res = await api("/api/history");
    state.history = res.items || [];
    withPreservedFocus(() => renderHistory());
  }

  function setOptSubTab(sub) {
    exitEditMode();
    state.optSubTab = sub === "customizer" ? "customizer" : "standard";
    document.getElementById("opt-view-standard").classList.toggle("hidden", state.optSubTab !== "standard");
    document.getElementById("opt-view-customizer").classList.toggle("hidden", state.optSubTab !== "customizer");
    document.getElementById("btn-opt-sub-standard").classList.toggle("active", state.optSubTab === "standard");
    document.getElementById("btn-opt-sub-customizer").classList.toggle("active", state.optSubTab === "customizer");
    document.getElementById("viewport").scrollTop = 0;
    if (state.optSubTab === "customizer") renderCustomizerPanel();
    const btnId = state.optSubTab === "customizer" ? "opt:sub-customizer" : "opt:sub-standard";
    const btn = findByFocusId(btnId);
    if (btn) setFocus(btn);
  }

  function setCustSection(sec) {
    exitEditMode();
    state.custSection = sec;
    document.querySelectorAll('[data-action="set-cust-section"]').forEach((b) => {
      b.classList.toggle("active", b.dataset.value === sec);
    });
    withPreservedFocus(() => renderCustomizerPanel(), `cust:sec-${sec}`);
  }

  function setCosSubTab(sub) {
    exitEditMode();
    state.cosSubTab = sub === "sprites" ? "sprites" : "settings";
    document.getElementById("cos-view-settings").classList.toggle("hidden", state.cosSubTab !== "settings");
    document.getElementById("cos-view-sprites").classList.toggle("hidden", state.cosSubTab !== "sprites");
    document.getElementById("btn-cos-sub-settings").classList.toggle("active", state.cosSubTab === "settings");
    document.getElementById("btn-cos-sub-sprites").classList.toggle("active", state.cosSubTab === "sprites");
    document.getElementById("viewport").scrollTop = 0;
    if (state.cosSubTab === "sprites" && state.allSpritesLoaded.length === 0) {
      loadSprites();
    }
    const btnId = state.cosSubTab === "sprites" ? "cos:sub-sprites" : "cos:sub-settings";
    const btn = findByFocusId(btnId);
    if (btn) setFocus(btn);
  }

  function applySpriteFilters(keepFocusId = null) {
    const favSet = new Set((state.cosmeticFavorites.sprites || []).map((s) => s.toLowerCase()));
    const q = (state.spriteQuery || "").trim().toLowerCase();
    const range = state.spriteLetterRange;

    let list = state.allSpritesLoaded;
    if (state.showOnlyFavSprites) {
      list = list.filter((s) => favSet.has(String(s.name || "").toLowerCase()));
    }
    if (range !== "all") {
      const [startCh, endCh] = range.split("-");
      list = list.filter((s) => {
        const ch = String(s.name || "").trim().charAt(0).toUpperCase();
        return ch >= startCh && ch <= endCh;
      });
    }
    if (q) {
      list = list.filter(
        (s) =>
          String(s.name || "").toLowerCase().includes(q) ||
          String(s.author || "").toLowerCase().includes(q) ||
          (s.tags || []).some((t) => String(t).toLowerCase().includes(q))
      );
    }
    state.sprites = list;
    withPreservedFocus(() => renderSprites(), keepFocusId);
  }

  async function loadSprites(q = state.spriteQuery) {
    state.spriteQuery = q;
    if (state.allSpritesLoaded.length === 0) {
      const res = await api("/api/sprites?limit=600");
      state.allSpritesLoaded = res.sprites || [];
    }
    applySpriteFilters();
  }

  async function refreshTracker() {
    const info = await api(`/api/tracker/info?layout=${encodeURIComponent(state.qrLayout)}`);
    document.getElementById("qr-svg-box").innerHTML = info.qr_svg;
    document.getElementById("tracker-selected-url").textContent = info.selected_url;
    document.getElementById("sni-ws-code").textContent = info.urls.sni_ws_url;

    const sni = info.sni;
    const devs = (info.sni_devices || []).join(", ") || t("trk.kv_emus_none");
    const udp = info.retroarch_udp || {};
    const udpText = udp.reachable ? t("trk.kv_udp_ok", { reply: udp.reply || "OK" }) : t("trk.kv_udp_off");
    document.getElementById("sni-kv-list").innerHTML = `
      <div class="kv-row"><span>${t("trk.kv_status")}</span><strong>${sni.running ? t("trk.kv_active") : t("trk.kv_stopped")}</strong></div>
      <div class="kv-row"><span>${t("trk.kv_proxy")}</span><code>ws://${info.lan_ip}:${state.status ? state.status.web_port : 8765}/ws/sni</code></div>
      <div class="kv-row"><span>${t("trk.kv_direct")}</span><code>${info.urls.sni_ws_url}</code></div>
      <div class="kv-row"><span>${t("trk.kv_udp")}</span><strong>${udpText}</strong></div>
      <div class="kv-row"><span>${t("trk.kv_emus")}</span><strong>${devs}</strong></div>
      <div class="kv-row"><span>${t("trk.kv_seed")}</span><strong>${info.active_seed ? info.active_seed.name : t("trk.kv_seed_default")}</strong></div>
    `;
  }

  let gamePollTimer = null;

  function beginGameRunningGuard() {
    state.gameRunning = true;
    setBusy(true, t("busy.game_running"));
    clearInterval(gamePollTimer);
    gamePollTimer = setInterval(async () => {
      try {
        const st = await api("/api/launch/status");
        if (!st.game_running) {
          clearInterval(gamePollTimer);
          gamePollTimer = null;
          state.gameRunning = false;
          setBusy(false);
          refreshStatus().catch(() => {});
          showToast(t("toast.retroarch_closed"));
        }
      } catch {
        // ignore transient poll errors
      }
    }, 1500);
  }

  async function runGenerate(launchAfter) {
    if (state.launchingLock || state.gameRunning) return;
    state.launchingLock = true;
    const mode = GEN_MODE_KEYS[state.genModeIdx];
    const count = BATCH_COUNTS[state.batchCountIdx];
    setBusy(
      true,
      count > 1
        ? t("busy.batch", { count })
        : mode === "offline"
          ? t("busy.offline")
          : t("busy.online")
    );

    const pollTimer = setInterval(async () => {
      try {
        const p = await api("/api/generate/progress");
        if (p.running && p.message) {
          document.getElementById("busy-text").textContent = p.message;
        }
      } catch {
        // ignore transient polling errors
      }
    }, 350);

    try {
      const payload = {
        mode,
        door_shuffle: state.doorShuffle,
        count,
        launch_after: launchAfter,
        options: {
          ...state.options,
          preset_name: state.activePresetLabel,
          cosmetics: state.cosmetics,
        },
        cosmetics_random: state.cosmeticsRandom,
        cosmetic_favorites: state.cosmeticFavorites,
      };
      const res = await api("/api/generate", { method: "POST", body: JSON.stringify(payload) });
      await refreshStatus();
      await refreshHistory();

      if (res.fallback_used) {
        showToast(t("toast.fallback_offline", { count: res.count }), 4500);
      } else if (launchAfter) {
        showToast(
          res.count > 1
            ? t("toast.batch_launching", { count: res.count, name: res.seed.name })
            : t("toast.launching", { name: res.seed.name })
        );
      } else {
        showToast(
          res.count > 1
            ? t("toast.batch_saved", { count: res.count })
            : t("toast.rom_generated", { name: res.seed.name })
        );
      }

      if (launchAfter && res.launch && (res.launch.launched || res.launch.already_running)) {
        beginGameRunningGuard();
      } else if (!launchAfter) {
        if (res.seeds && res.seeds.length > 1) {
          openBatchReadyModal(res.seeds);
        } else {
          openSeedReadyModal(res.seed);
        }
      }
    } catch (err) {
      showToast(t("toast.error", { error: err.message }), 5000);
    } finally {
      clearInterval(pollTimer);
      state.launchingLock = false;
      if (!state.gameRunning) setBusy(false);
    }
  }

  async function runDaily() {
    setBusy(true, t("busy.daily"));
    try {
      const res = await api("/api/generate/daily", {
        method: "POST",
        body: JSON.stringify({
          cosmetics: state.cosmetics,
          cosmetics_random: state.cosmeticsRandom,
          launch_after: false,
        }),
      });
      await refreshStatus();
      await refreshHistory();
      openSeedReadyModal(res.seed);
    } catch (err) {
      showToast(t("toast.daily_error", { error: err.message }), 5000);
    } finally {
      setBusy(false);
    }
  }

  async function launchSeed(romPath, seedId = "") {
    if (state.launchingLock || state.gameRunning) return;
    state.launchingLock = true;
    try {
      const res = await api("/api/launch", { method: "POST", body: JSON.stringify({ rom_path: romPath, seed_id: seedId }) });
      if (res.already_running) {
        showToast(res.message || t("toast.ra_already_running"));
      } else {
        showToast(t("toast.ra_launching"));
      }
      beginGameRunningGuard();
    } catch (err) {
      showToast(t("toast.launch_error", { error: err.message }), 5000);
    } finally {
      state.launchingLock = false;
    }
  }

  // ---------- Modals ----------
  function openModal(title, bodyHtml, footerHtml) {
    exitEditMode();
    state.focusIdBeforeModal = state.focusedId || getFocusId(state.focusedEl);
    state.modalOpen = true;
    document.getElementById("modal-title").textContent = title;
    document.getElementById("modal-body").innerHTML = bodyHtml;
    document.getElementById("modal-footer").innerHTML = footerHtml;
    document.getElementById("modal-backdrop").classList.remove("hidden");
    setTimeout(() => {
      // Prefer focusing primary footer/body element over top-right close button
      const bodyFocus = getActiveFocusables(document.getElementById("modal-body"));
      const footerFocus = getActiveFocusables(document.getElementById("modal-footer"));
      if (bodyFocus.length > 0) setFocus(bodyFocus[0]);
      else if (footerFocus.length > 0) setFocus(footerFocus[footerFocus.length - 1]);
      else focusFirstInActiveScope();
    }, 20);
  }

  function closeModal() {
    state.modalOpen = false;
    document.getElementById("modal-backdrop").classList.add("hidden");
    const restoreId = state.focusIdBeforeModal;
    state.focusIdBeforeModal = null;
    setTimeout(() => {
      const target = findByFocusId(restoreId);
      if (target) setFocus(target);
      else focusFirstInActiveScope();
    }, 20);
  }

  function openOptionHelpModal(helpKey) {
    const helpMap = (state.schemaData && state.schemaData.help) || {};
    const entry = helpMap[helpKey];
    if (!entry) {
      showToast(t("toast.no_help"));
      return;
    }

    let currentVal = null;
    if (helpKey === "__door_shuffle") currentVal = String(state.doorShuffle);
    else if (helpKey.startsWith("cosmetic_")) currentVal = String(state.cosmetics[helpKey.replace("cosmetic_", "")]);
    else if (helpKey.startsWith("cust_") && helpKey !== "cust_glitches") currentVal = String(state.options.customizer.custom_settings[helpKey.replace("cust_", "")] ?? "");
    else if (helpKey in state.options) currentVal = String(state.options[helpKey]);

    const valuesEntries = Object.entries(entry.values || {});
    const valuesHtml = valuesEntries.length
      ? `<div class="help-values-list">${valuesEntries
          .map(([k, desc]) => {
            const isCur = currentVal !== null && k === currentVal;
            return `<div class="help-val-item ${isCur ? "current" : ""}">${desc}${isCur ? `<span class="help-val-tag">${t("modal.help_current")}</span>` : ""}</div>`;
          })
          .join("")}</div>`
      : "";

    openModal(
      t("modal.help_title", { title: entry.title }),
      `
        <p class="help-summary">${entry.summary}</p>
        ${valuesHtml}
        <p class="muted" style="margin-top:12px;">${t("modal.help_ref_html")}</p>
      `,
      `<div data-nav-row><button class="btn btn-primary focusable" data-focus-id="modal:ok" data-action="close-modal">${t("common.got_it_b")}</button></div>`
    );
  }

  function openSeedReadyModal(seed) {
    const codeHtml = (seed.file_select_code || [])
      .map((c) => `<span class="badge">${c}</span>`)
      .join("");
    const cos = seed.cosmetics || {};
    openModal(
      t("modal.seed_ready", { name: seed.name }),
      `
        <p class="muted">${t("modal.seed_file_html", { path: seed.rom_path })}</p>
        <div class="code-badges">
          ${cos.sprite ? `<span class="badge">🧝 Sprite: ${cos.sprite}</span>` : ""}
          ${cos.heart_color ? `<span class="badge">${t("modal.seed_hearts", { color: cos.heart_color })}</span>` : ""}
          ${codeHtml}
        </div>
        <div style="display:flex;gap:16px;align-items:center;margin-top:12px;">
          <img src="/api/tracker/qr.svg?layout=V&t=${Date.now()}" alt="QR Tracker" style="width:160px;height:160px;background:#fff;padding:8px;border-radius:10px;" />
          <div class="muted">${t("modal.seed_qr_note_html")}</div>
        </div>
      `,
      `
        <div class="btn-row" data-nav-row>
          <button class="btn btn-secondary focusable" data-focus-id="modal:close" data-action="close-modal">${t("common.close")}</button>
          <button class="btn btn-primary focusable" data-focus-id="modal:launch" data-action="modal-launch-seed" data-rom="${seed.rom_path}" data-id="${seed.id}">${t("modal.seed_play_now")}</button>
        </div>
      `
    );
  }

  function openBatchReadyModal(seeds) {
    const rows = seeds
      .map((seed, i) => {
        const cos = seed.cosmetics || {};
        const code = (seed.file_select_code || []).join(" · ");
        return `
          <div class="batch-row" data-nav-row>
            <div>
              <strong>#${i + 1} ${seed.name}</strong>
              <div class="muted">🧝 ${cos.sprite || "Link"} · ♥ ${cos.heart_color || "red"}${code ? ` · ${code}` : ""}</div>
            </div>
            <button class="btn btn-primary btn-sm focusable" data-focus-id="batch:play:${i}" data-action="modal-launch-seed" data-rom="${seed.rom_path}" data-id="${seed.id}">${t("hist.btn_play")}</button>
          </div>`;
      })
      .join("");

    openModal(
      t("modal.batch_ready", { count: seeds.length }),
      `
        <p class="muted">${t("modal.batch_note_html")}</p>
        <div class="batch-list">${rows}</div>
      `,
      `<div data-nav-row><button class="btn btn-secondary focusable" data-focus-id="modal:close" data-action="close-modal">${t("common.close")}</button></div>`
    );
  }

  function openHashModal() {
    openModal(
      t("modal.hash_title"),
      `
        <label class="field-label" for="modal-hash-input">${t("modal.hash_label_html")}</label>
        <div data-nav-row><input type="text" id="modal-hash-input" data-focus-id="modal:hash-input" class="text-input focusable" placeholder="https://alttpr.com/en/h/..." /></div>
      `,
      `
        <div class="btn-row" data-nav-row>
          <button class="btn btn-ghost focusable" data-focus-id="modal:cancel" data-action="close-modal">${t("common.cancel")}</button>
          <button class="btn btn-primary focusable" data-focus-id="modal:submit" data-action="submit-hash">${t("modal.hash_submit")}</button>
        </div>
      `
    );
  }

  function openSavePresetModal() {
    openModal(
      t("modal.preset_title"),
      `
        <label class="field-label" for="modal-preset-name">${t("modal.preset_name_label")}</label>
        <div data-nav-row><input type="text" id="modal-preset-name" data-focus-id="modal:preset-name" class="text-input focusable" placeholder="${t("modal.preset_name_ph")}" /></div>
        <label class="field-label" for="modal-preset-desc">${t("modal.preset_desc_label")}</label>
        <div data-nav-row><input type="text" id="modal-preset-desc" data-focus-id="modal:preset-desc" class="text-input focusable" placeholder="${t("modal.preset_desc_ph")}" /></div>
      `,
      `
        <div class="btn-row" data-nav-row>
          <button class="btn btn-ghost focusable" data-focus-id="modal:cancel" data-action="close-modal">${t("common.cancel")}</button>
          <button class="btn btn-primary focusable" data-focus-id="modal:submit" data-action="submit-save-preset">${t("common.save")}</button>
        </div>
      `
    );
  }

  function openCustomizerModal() {
    const existing = state.options.customizer_json ? JSON.stringify(state.options.customizer_json, null, 2) : "";
    openModal(
      t("modal.cust_json_title"),
      `
        <p class="muted">${t("modal.cust_json_note_html")}</p>
        <div data-nav-row><textarea id="modal-customizer-text" data-focus-id="modal:customizer-text" class="text-area focusable" placeholder="{ ... }">${existing}</textarea></div>
      `,
      `
        <div class="btn-row" data-nav-row>
          <button class="btn btn-ghost focusable" data-focus-id="modal:cancel" data-action="close-modal">${t("common.cancel")}</button>
          <button class="btn btn-primary focusable" data-focus-id="modal:submit" data-action="submit-customizer">${t("modal.cust_json_submit")}</button>
        </div>
      `
    );
  }

  // ---------- Click Event Delegation ----------
  document.addEventListener("click", async (e) => {
    const tabBtn = e.target.closest(".tab-btn");
    if (tabBtn) {
      switchTab(tabBtn.dataset.tab);
      return;
    }

    // Handle star button inside sprite cards BEFORE card select
    const favSpriteBtn = e.target.closest('[data-action="toggle-fav-sprite"]');
    if (favSpriteBtn) {
      e.stopPropagation();
      const name = favSpriteBtn.dataset.sprite;
      const list = [...(state.cosmeticFavorites.sprites || [])];
      const existsIdx = list.findIndex((s) => s.toLowerCase() === name.toLowerCase());
      if (existsIdx >= 0) {
        if (list.length <= 1) {
          showToast(t("toast.min_fav_sprite"));
          return;
        }
        list.splice(existsIdx, 1);
        showToast(t("toast.fav_sprite_removed", { name }));
      } else {
        list.push(name);
        showToast(t("toast.fav_sprite_added", { name }));
      }
      state.cosmeticFavorites.sprites = list;
      await persistCosmeticSettings(true);
      withPreservedFocus(() => {
        renderCosmetics();
        renderHeroSummary();
        if (state.showOnlyFavSprites) {
          applySpriteFilters(`sprite:${name}`);
        } else {
          renderSprites();
        }
      }, `sprite:${name}`);
      return;
    }

    const cycler = e.target.closest("[data-cycler]");
    if (cycler) {
      setFocus(cycler);
      handleCycle(cycler, 1);
      return;
    }

    const actionEl = e.target.closest("[data-action]");
    if (!actionEl) return;
    const action = actionEl.dataset.action;

    if (action === "show-help") return openOptionHelpModal(actionEl.dataset.helpKey);
    if (action === "cycle-gen-mode") { setFocus(actionEl); return cycleGenMode(1); }
    if (action === "cycle-batch-count") { setFocus(actionEl); return cycleBatchCount(1); }
    if (action === "generate-and-play") return runGenerate(true);
    if (action === "generate-only") return runGenerate(false);
    if (action === "generate-daily") return runDaily();
    if (action === "open-hash-modal") return openHashModal();
    if (action === "open-save-preset-modal") return openSavePresetModal();
    if (action === "open-customizer-modal") return openCustomizerModal();
    if (action === "close-modal") return closeModal();

    if (action === "toggle-fav-chip") {
      const field = actionEl.dataset.favField;
      const val = actionEl.dataset.value;
      const chipFocusId = `favchip:${field}:${val}`;
      const list = [...(state.cosmeticFavorites[field] || [])];
      const idx = list.indexOf(val);
      if (idx >= 0) {
        if (list.length <= 1) {
          showToast(t("toast.min_fav_chip"));
          setFocus(actionEl);
          return;
        }
        list.splice(idx, 1);
      } else {
        list.push(val);
      }
      state.cosmeticFavorites[field] = list;
      withPreservedFocus(() => {
        renderCosmetics();
        renderHeroSummary();
      }, chipFocusId);
      persistCosmeticSettings(true).catch(() => {});
      return;
    }

    if (action === "set-opt-subtab") {
      setOptSubTab(actionEl.dataset.value);
      return;
    }

    if (action === "set-cust-section") {
      setCustSection(actionEl.dataset.value);
      return;
    }

    if (action === "toggle-customizer-enabled") {
      state.options.customizer.enabled = !state.options.customizer.enabled;
      withPreservedFocus(() => {
        renderCustomizerPanel();
        renderHeroSummary();
      }, "cust:toggle-enabled");
      showToast(state.options.customizer.enabled ? t("toast.cust_enabled") : t("toast.cust_disabled"));
      return;
    }

    if (action === "reset-customizer") {
      state.options.customizer = defaultCustomizerState();
      withPreservedFocus(() => {
        renderCustomizerPanel();
        renderHeroSummary();
      }, "cust:reset");
      showToast(t("toast.cust_reset"));
      return;
    }

    if (action === "set-cos-subtab") {
      setCosSubTab(actionEl.dataset.value);
      return;
    }

    if (action === "set-sprite-letter") {
      state.spriteLetterRange = actionEl.dataset.value;
      document.querySelectorAll(".letter-btn").forEach((b) => {
        b.classList.toggle("active", b.dataset.value === state.spriteLetterRange);
      });
      applySpriteFilters(`spr:letter-${state.spriteLetterRange}`);
      return;
    }

    if (action === "toggle-fav-sprites-filter") {
      state.showOnlyFavSprites = !state.showOnlyFavSprites;
      withPreservedFocus(() => {
        renderCosmetics();
        applySpriteFilters("spr:fav-filter");
      }, "spr:fav-filter");
      return;
    }

    if (action === "select-preset") {
      applyPresetById(actionEl.dataset.presetId);
      return;
    }

    if (action === "clear-customizer") {
      state.options.customizer_json = null;
      withPreservedFocus(() => renderAllOptions(), "opt:customizer");
      showToast(t("toast.cust_disabled"));
      return;
    }

    if (action === "submit-customizer") {
      try {
        const raw = document.getElementById("modal-customizer-text").value.trim();
        state.options.customizer_json = raw ? JSON.parse(raw) : null;
        closeModal();
        withPreservedFocus(() => renderAllOptions());
        showToast(t("toast.cust_json_applied"));
      } catch {
        showToast(t("toast.cust_json_invalid"));
      }
      return;
    }

    if (action === "submit-save-preset") {
      const name = document.getElementById("modal-preset-name").value.trim();
      const description = document.getElementById("modal-preset-desc").value.trim();
      if (!name) return showToast(t("toast.preset_name_required"));
      const optsCopy = { ...state.options };
      delete optsCopy.customizer_json;
      const res = await api("/api/presets", {
        method: "POST",
        body: JSON.stringify({ name, description, settings: optsCopy }),
      });
      state.schemaData.user_presets = res.user_presets;
      closeModal();
      withPreservedFocus(() => renderPresets());
      showToast(t("toast.preset_saved", { name }));
      return;
    }

    if (action === "submit-hash") {
      const val = document.getElementById("modal-hash-input").value.trim();
      if (!val) return showToast(t("toast.hash_required"));
      closeModal();
      setBusy(true, t("busy.hash"));
      try {
        const res = await api("/api/generate/hash", {
          method: "POST",
          body: JSON.stringify({
            hash_or_url: val,
            cosmetics: state.cosmetics,
            cosmetics_random: state.cosmeticsRandom,
            launch_after: false,
          }),
        });
        await refreshHistory();
        openSeedReadyModal(res.seed);
      } catch (err) {
        showToast(t("toast.error", { error: err.message }), 5000);
      } finally {
        setBusy(false);
      }
      return;
    }

    if (action === "select-sprite") {
      const chosen = actionEl.dataset.sprite;
      state.cosmetics.sprite = chosen;
      withPreservedFocus(() => {
        renderCosmetics();
        renderSprites();
        renderHeroSummary();
      }, `sprite:${chosen}`);
      showToast(t("toast.sprite_selected", { name: state.cosmetics.sprite }));
      return;
    }

    if (action === "save-default-cosmetics") {
      await persistCosmeticSettings(false);
      setFocus(actionEl);
      return;
    }

    if (action === "refresh-history") return refreshHistory();

    if (action === "launch-history" || action === "modal-launch-seed") {
      if (state.modalOpen) closeModal();
      return launchSeed(actionEl.dataset.rom, actionEl.dataset.id || "");
    }

    if (action === "history-qr") {
      switchTab("tracker");
      return;
    }

    if (action === "view-spoiler") {
      try {
        const sp = await api(`/api/history/${actionEl.dataset.id}/spoiler`);
        const formatted = sp.format === "json" ? JSON.stringify(sp.content, null, 2) : sp.content;
        openModal(
          t("modal.spoiler_title"),
          `<pre style="white-space:pre-wrap;font-size:12px;max-height:55vh;overflow:auto;">${formatted.slice(0, 25000)}</pre>`,
          `<div data-nav-row><button class="btn btn-primary focusable" data-focus-id="modal:close" data-action="close-modal">${t("common.close")}</button></div>`
        );
      } catch (err) {
        showToast(err.message);
      }
      return;
    }

    if (action === "delete-history") {
      await api(`/api/history/${actionEl.dataset.id}?delete_files=true`, { method: "DELETE" });
      await refreshHistory();
      showToast(t("toast.seed_deleted"));
      return;
    }

    if (action === "set-qr-layout") {
      state.qrLayout = actionEl.dataset.value;
      document.querySelectorAll(".qr-mode-btn").forEach((b) => {
        b.classList.toggle("active", b.dataset.value === state.qrLayout);
      });
      setFocus(actionEl);
      refreshTracker();
      return;
    }

    if (action === "sni-start") {
      await api("/api/sni/start", { method: "POST" });
      await refreshStatus();
      await refreshTracker();
      setFocus(actionEl);
      showToast(t("toast.sni_started"));
      return;
    }

    if (action === "sni-stop") {
      await api("/api/sni/stop", { method: "POST" });
      await refreshStatus();
      await refreshTracker();
      setFocus(actionEl);
      showToast(t("toast.sni_stopped"));
      return;
    }

    if (action === "refresh-tracker") {
      await refreshStatus();
      await refreshTracker();
      setFocus(actionEl);
      return;
    }

    if (action === "validate-base-rom") {
      const pathVal = document.getElementById("input-base-rom").value.trim();
      const res = await api("/api/rom/validate", { method: "POST", body: JSON.stringify({ path: pathVal }) });
      state.appSettings = await api("/api/settings");
      await refreshStatus();
      setFocus(findByFocusId("set:validate-rom"));
      showToast(res.valid ? t("toast.rom_valid") : res.reason, 4500);
      return;
    }

    if (action === "save-app-settings") {
      state.appSettings.base_rom_path = document.getElementById("input-base-rom").value.trim();
      state.appSettings.roms_output_dir = document.getElementById("input-roms-out").value.trim();
      await api("/api/settings", { method: "PUT", body: JSON.stringify(state.appSettings) });
      await refreshStatus();
      setFocus(findByFocusId("set:save"));
      showToast(t("toast.settings_saved"));
      return;
    }

    if (action === "check-updates") {
      setBusy(true, t("busy.upd_check"));
      try {
        const res = await api("/api/updates/check");
        withPreservedFocus(() => renderUpdatesReport(res.components), "set:check-upd");
        showToast(t("toast.upd_checked"));
      } catch (err) {
        showToast(t("toast.upd_check_err", { error: err.message }), 5000);
      } finally {
        setBusy(false);
      }
      return;
    }

    if (action === "apply-updates") {
      setBusy(true, t("busy.upd_apply"));
      try {
        const res = await api("/api/updates/apply", { method: "POST", body: JSON.stringify({}) });
        renderUpdatesReport(res.components);
        state.schemaData = await api(`/api/schema?lang=${encodeURIComponent(I18N.getLang())}`);
        await refreshStatus();
        renderAllOptions();
        openUpdatesResultModal(res);
      } catch (err) {
        showToast(t("toast.upd_apply_err", { error: err.message }), 5000);
      } finally {
        setBusy(false);
      }
      return;
    }
  });

  // Sprite search input debounce
  let spriteSearchTimer = null;
  document.getElementById("sprite-search").addEventListener("input", (e) => {
    clearTimeout(spriteSearchTimer);
    spriteSearchTimer = setTimeout(() => {
      state.spriteQuery = e.target.value;
      applySpriteFilters("spr:search");
    }, 200);
  });

  // ---------- Keyboard Support ----------
  document.addEventListener("keydown", (e) => {
    const inText = document.activeElement && (document.activeElement.tagName === "INPUT" || document.activeElement.tagName === "TEXTAREA");
    if (e.key === "Escape") {
      if (state.modalOpen) closeModal();
      else if (state.editingEl) exitEditMode();
      else if (inText) document.activeElement.blur();
      return;
    }
    if (inText) return;

    if (e.key === "ArrowUp") { e.preventDefault(); moveFocus("up"); }
    else if (e.key === "ArrowDown") { e.preventDefault(); moveFocus("down"); }
    else if (e.key === "ArrowLeft") { e.preventDefault(); moveFocus("left"); }
    else if (e.key === "ArrowRight") { e.preventDefault(); moveFocus("right"); }
    else if (e.key === "Enter" || e.key === " ") { e.preventDefault(); activateFocused(); }
    else if (e.key === "q" || e.key === "Q") { e.preventDefault(); if (!state.modalOpen) cycleTab(-1); }
    else if (e.key === "e" || e.key === "E") { e.preventDefault(); if (!state.modalOpen) cycleTab(1); }
    else if (e.key === "PageUp" || e.key === "[") { e.preventDefault(); cycleElement(state.editingEl || state.focusedEl, -1); }
    else if (e.key === "PageDown" || e.key === "]") { e.preventDefault(); cycleElement(state.editingEl || state.focusedEl, 1); }
    else if (e.key === "h" || e.key === "H" || e.key === "?") { e.preventDefault(); if (!state.modalOpen) handleSecondaryActionOnFocused(); }
  });

  // ---------- HTML5 Gamepad Polling Loop (Steam Deck Controller) ----------
  const prevButtons = {};
  let heldDir = null;
  let heldSince = 0;
  let lastNavAt = 0;

  function formatGamepadName(rawId) {
    const isDeck = Boolean(state.status && state.status.is_steam_deck);
    if (isDeck && /x-?box\s*360|steam\s*virtual/i.test(rawId || "")) {
      return t("gp.steamdeck");
    }
    return t("gp.named", { name: (rawId || "Gamepad").slice(0, 28) });
  }

  function pollGamepads() {
    const pads = navigator.getGamepads ? navigator.getGamepads() : [];
    const pad = Array.from(pads).find((p) => p && p.connected);
    const indicator = document.getElementById("gamepad-indicator");

    if (pad) {
      indicator.textContent = formatGamepadName(pad.id);
      const pressed = (idx) => Boolean(pad.buttons[idx] && (pad.buttons[idx].pressed || pad.buttons[idx].value > 0.5));

      // CRITICAL for Steam Deck Gaming Mode:
      // Ignore ALL controller inputs when ALTTPR Deck is in the background (e.g. while playing in RetroArch!)
      // or while RetroArch/generation is active, keeping prevButtons synced so returning never triggers stale presses.
      if (!document.hasFocus() || document.hidden || state.gameRunning || state.launchingLock) {
        heldDir = null;
        heldSince = 0;
        pad.buttons.forEach((b, i) => { prevButtons[i] = Boolean(b && (b.pressed || b.value > 0.5)); });
        requestAnimationFrame(pollGamepads);
        return;
      }

      const now = performance.now();
      const justPressed = (idx) => pressed(idx) && !prevButtons[idx];

      // Standard mapping: 0=A, 1=B, 2=X, 3=Y, 4=L1, 5=R1, 6=L2, 7=R2, 8=View/Select, 12=Up, 13=Down, 14=Left, 15=Right
      const axX = pad.axes[0] || 0;
      const axY = pad.axes[1] || 0;
      const rightStickY = pad.axes[3] || 0;
      if (Math.abs(rightStickY) > 0.25) {
        const scrollTarget = state.modalOpen
          ? document.getElementById("modal-card")
          : document.getElementById("viewport");
        if (scrollTarget) scrollTarget.scrollTop += rightStickY * 22;
      }

      let navDir = null;
      if (pressed(12) || axY < -0.5) navDir = "up";
      else if (pressed(13) || axY > 0.5) navDir = "down";
      else if (pressed(14) || axX < -0.5) navDir = "left";
      else if (pressed(15) || axX > 0.5) navDir = "right";

      if (!navDir) {
        heldDir = null;
        heldSince = 0;
      } else if (navDir !== heldDir) {
        heldDir = navDir;
        heldSince = now;
        lastNavAt = now;
        moveFocus(navDir);
      } else {
        const heldMs = now - heldSince;
        const repeatInterval = heldMs < 220 ? 220 : heldMs < 650 ? 95 : 55;
        if (now - lastNavAt >= repeatInterval) {
          lastNavAt = now;
          moveFocus(navDir);
        }
      }

      if (justPressed(0)) activateFocused();
      if (justPressed(1)) {
        if (state.modalOpen) closeModal();
        else if (state.editingEl) exitEditMode();
        else if (document.activeElement && (document.activeElement.tagName === "INPUT" || document.activeElement.tagName === "TEXTAREA")) {
          document.activeElement.blur();
        }
      }
      if (justPressed(2) && !state.modalOpen && !state.editingEl) runGenerate(true);
      if (justPressed(3) && !state.modalOpen && !state.editingEl) switchTab("tracker");
      if (justPressed(4) && !state.modalOpen) cycleTab(-1);
      if (justPressed(5) && !state.modalOpen) cycleTab(1);
      if (justPressed(6) && !state.modalOpen) cycleElement(state.editingEl || state.focusedEl, -1);
      if (justPressed(7) && !state.modalOpen) cycleElement(state.editingEl || state.focusedEl, 1);
      if (justPressed(8) && !state.modalOpen) handleSecondaryActionOnFocused();

      pad.buttons.forEach((b, i) => { prevButtons[i] = Boolean(b && (b.pressed || b.value > 0.5)); });
    }

    requestAnimationFrame(pollGamepads);
  }

  // Expose tiny test hook for automated E2E verification
  window.__ALTTPR_DECK_DEBUG__ = {
    state,
    moveFocus,
    activateFocused,
    handleSecondaryActionOnFocused,
    switchTab,
    cycleElement,
    closeModal,
    renderUpdatesReport,
    renderHistory,
    getFocusedId: () => state.focusedId,
    isEditing: () => Boolean(state.editingEl),
    isModalOpen: () => state.modalOpen,
  };

  // ---------- Bootstrap ----------
  async function init() {
    // Apply locally cached language immediately to avoid flicker before backend responds
    I18N.setLang(I18N.getLang());
    I18N.applyStatic();
    updateBottomHints();

    try {
      const [status, schemaData, appSettings, history] = await Promise.all([
        api("/api/status"),
        api("/api/schema"),
        api("/api/settings"),
        api("/api/history"),
      ]);
      state.status = status;
      state.schemaData = schemaData;
      state.appSettings = appSettings;
      state.history = history.items || [];

      const savedLang = I18N.setLang(appSettings.ui_language || "en");
      I18N.applyStatic();
      updateBottomHints();
      if (schemaData.lang && schemaData.lang !== savedLang) {
        state.schemaData = await api(`/api/schema?lang=${encodeURIComponent(savedLang)}`);
      }
      syncActivePresetTextForLanguage();

      if (appSettings.default_cosmetics) {
        state.cosmetics = { ...state.cosmetics, ...appSettings.default_cosmetics };
      }
      if (appSettings.cosmetic_favorites) {
        state.cosmeticFavorites = { ...state.cosmeticFavorites, ...appSettings.cosmetic_favorites };
      }
      if (appSettings.cosmetics_random) {
        state.cosmeticsRandom = { ...state.cosmeticsRandom, ...appSettings.cosmetics_random };
      }

      renderStatus();
      renderHeroSummary();
      renderPresets();
      renderAllOptions();
      renderCosmetics();
      renderHistory();
      renderSettings();
      focusFirstInActiveScope();
      pollGamepads();
    } catch (err) {
      document.getElementById("status-summary").textContent = t("status.connect_error", { error: err.message });
    }
  }

  init();
})();
