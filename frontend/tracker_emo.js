/* ALTTPR Deck — EmoTracker HUD, Visual Dungeon Maps (eg1.png), Boss Shuffle Picker,
 * Mobile Map Item Tagger, Keep-Awake, & Backend/localStorage Auto-Save.
 */
(function () {
  "use strict";

  var CFG = window.__ALTTPR_DECK_CFG || {};
  var STR = CFG.strings || {};
  var DUNGEONS = CFG.dungeons || [];

  var BOSS_CATALOG = [
    { id: 0, name: STR.bossUnknown || "Unknown (?)", hint: "", img: "images/dungeons/prize0.png" },
    { id: 1, name: "Armos Knights", hint: "Sword/Bow/Hammer", img: "images/dungeons/boss0.png" },
    { id: 2, name: "Lanmolas", hint: "Melee/Bow/Rod", img: "images/dungeons/boss1.png" },
    { id: 3, name: "Moldorm", hint: "Sword/Hammer", img: "images/dungeons/boss2.png" },
    { id: 4, name: "Helmasaur", hint: "Hammer/Bomb", img: "images/dungeons/boss3.png" },
    { id: 5, name: "Arrghus", hint: "Hookshot", img: "images/dungeons/boss4.png" },
    { id: 6, name: "Mothula", hint: "Sword/Fire/Cane", img: "images/dungeons/boss5.png" },
    { id: 7, name: "Blind", hint: "Sword/Hammer/Cane", img: "images/dungeons/boss6.png" },
    { id: 8, name: "Kholdstare", hint: "Fire Rod/Bombos", img: "images/dungeons/boss7.png" },
    { id: 9, name: "Vitreous", hint: "Melee/Bow", img: "images/dungeons/boss8.png" },
    { id: 10, name: "Trinexx", hint: "Fire + Ice Rod", img: "images/dungeons/boss9.png" },
  ];

  var ICON_MAP = {
    "Flute": "images/items/flute.png",
    "Flute (active)": "images/items/flute.png",
    "Hammer": "images/items/hammer.png",
    "Hookshot": "images/items/hookshot.png",
    "Mushroom": "images/items/mushroom.png",
    "Powder": "images/items/powder.png",
    "Bombos": "images/items/bombos.png",
    "Ether": "images/items/ether.png",
    "Quake": "images/items/quake.png",
    "Lamp": "images/items/lantern.png",
    "Shovel": "images/items/shovel.png",
    "Cape": "images/items/cape.png",
    "Flippers": "images/items/flippers.png",
    "Fire Rod": "images/items/firerod.png",
    "Ice Rod": "images/items/icerod.png",
    "Cane of Somaria": "images/items/somaria.png",
    "Cane of Byrna": "images/items/byrna.png",
    "Mirror": "images/items/mirror.png",
    "Book of Mudora": "images/items/book.png",
    "Moon Pearl": "images/items/moonpearl.png",
    "Bug Net": "images/items/net.png",
    "Blue Boomerang": "images/items/boomerang1.png",
    "Red Boomerang": "images/items/boomerang2.png",
    "Pegasus Boots": "images/items/boots.png",
    "Half Magic": "images/items/magic.png",
    "Quarter Magic": "images/items/magic.png",
    "Bow": "images/items/bow2.png",
    "Silver Arrows": "images/items/bow1.png",
    "Bow And Silver Arrows": "images/items/bow3.png",
    "Sword": "images/items/sword1.png",
    "Shield": "images/items/shield1.png",
    "Armor": "images/sprites/link_tunic2.png",
    "Gloves": "images/items/glove1.png",
    "Bottle": "images/items/bottle1.png",
    "Bottle (Red Potion)": "images/items/bottle2.png",
    "Bottle (Green Potion)": "images/items/bottle3.png",
    "Bottle (Blue Potion)": "images/items/bottle4.png",
    "Bottle (Bee)": "images/items/bottle5.png",
    "Bottle (Gold Bee)": "images/items/bottle6.png",
    "Bottle (Fairy)": "images/items/bottle7.png",
    "3 Bombs": "images/items/bomb.png",
    "10 Bombs": "images/items/bomb.png",
    "Heart Container": "images/items/heartcontainer.png",
    "Sanctuary Heart": "images/items/heartcontainer.png",
    "TT Bomb Floor": "images/dungeons/bombablefloor1.png",
    "Big Key": "images/dungeons/bigkey.png",
    "Small Key": "images/dungeons/smallkeyfull.png",
  };

  var PICKER_ITEMS = [
    "Flute", "Pegasus Boots", "Hookshot", "Hammer", "Mirror", "Lamp",
    "Fire Rod", "Ice Rod", "Cane of Somaria", "Cane of Byrna", "Cape", "Flippers",
    "Moon Pearl", "Book of Mudora", "Shovel", "Powder", "Mushroom", "Bug Net",
    "Bombos", "Ether", "Quake", "Bow", "Silver Arrows", "Sword",
    "Gloves", "Bottle", "Blue Boomerang", "Half Magic", "Big Key", "Small Key",
  ];

  var QUICK_SPOT_KEYWORDS = [
    { label: "Lumberjack", match: "lumberjack tree" },
    { label: "Pedestal", match: "master sword pedestal" },
    { label: "Spectacle Rock", match: "spectacle rock" },
    { label: "Floating Island", match: "floating island" },
    { label: "Zora", match: "king zora" },
    { label: "Bombos", match: "bombos tablet" },
    { label: "Ether", match: "ether tablet" },
    { label: "Library", match: "library" },
  ];

  var LW_DUNGEONS = [
    { id: "HC", label: "HC", dIdx: 11, keyProp: "smallkeyhalf0", bkProp: "bigkeyhalf0", hasBoss: false, hasPrize: false },
    { id: "EP", label: "EP", dIdx: 0, keyProp: "smallkey0", bkProp: "bigkey0", hasBoss: true, hasPrize: true },
    { id: "DP", label: "DP", dIdx: 1, keyProp: "smallkey1", bkProp: "bigkey1", hasBoss: true, hasPrize: true },
    { id: "ToH", label: "TOH", dIdx: 2, keyProp: "smallkey2", bkProp: "bigkey2", hasBoss: true, hasPrize: true },
    { id: "CT", label: "AT", dIdx: 12, keyProp: "smallkeyhalf1", bkProp: "bigkeyhalf1", hasBoss: false, hasPrize: false },
  ];

  var DW_DUNGEONS = [
    { id: "PoD", label: "POD", dIdx: 3, keyProp: "smallkey3", bkProp: "bigkey3", hasBoss: true, hasPrize: true },
    { id: "SP", label: "SP", dIdx: 4, keyProp: "smallkey4", bkProp: "bigkey4", hasBoss: true, hasPrize: true },
    { id: "SW", label: "SW", dIdx: 5, keyProp: "smallkey5", bkProp: "bigkey5", hasBoss: true, hasPrize: true },
    { id: "TT", label: "TT", dIdx: 6, keyProp: "smallkey6", bkProp: "bigkey6", hasBoss: true, hasPrize: true },
    { id: "IP", label: "IP", dIdx: 7, keyProp: "smallkey7", bkProp: "bigkey7", hasBoss: true, hasPrize: true },
    { id: "MM", label: "MM", dIdx: 8, keyProp: "smallkey8", bkProp: "bigkey8", hasBoss: true, hasPrize: true, medIdx: 0 },
    { id: "TR", label: "TR", dIdx: 9, keyProp: "smallkey9", bkProp: "bigkey9", hasBoss: true, hasPrize: true, medIdx: 1 },
    { id: "GT", label: "GT", dIdx: 10, keyProp: "smallkey10", bkProp: "bigkey10", hasBoss: false, hasPrize: false },
  ];

  // Runtime state
  var seedKey = (function () {
    try {
      var params = new URLSearchParams(window.location.search);
      return (params.get("seed") || "default").replace(/[^a-zA-Z0-9_.-]+/g, "_").slice(0, 64) || "default";
    } catch (e) {
      return "default";
    }
  })();
  var activeStateKey = seedKey;
  var romIdBound = "";

  var emoMode = true;
  var hideRed = true;
  var manualHasBombs = true;
  var tagMode = false;
  var dunOpen = false;
  var dunViewMode = "map"; // "map" | "list"
  var autoFollow = true;
  var remainingOnly = false;
  var selectedDunId = "EP";
  var liveDungeonId = null;
  var currentRoomId = -1;
  var manualDunChecks = {};
  var activeTagTarget = null;
  var activeBossDungeonIdx = -1;
  var zoomDunId = null;
  var zoomRoomIdx = -1;
  var stateLoaded = false;
  var lastSavedSig = "";
  var saveTimer = null;
  var suppressNextClick = false;
  var longPressTimer = null;
  var touchStartX = 0;
  var touchStartY = 0;

  // DOM refs (filled on init)
  var hudEl, dunBtn, tagBtn, redBtn, viewBtn, savePill, resetBtn, awakeBtn, awakeVid;
  var dunBackdrop, dunCloseBtn, dunHeadingEl, dunTabsEl, dunFollowBtn, dunViewBtn, dunFilterBtn, dunStatsEl, dunBodyEl;
  var tagBackdrop, tagTitleEl, tagSpotsEl, tagGridEl, tagClearBtn, tagCloseBtn;
  var bossBackdrop, bossTitleEl, bossGridEl, bossDefeatBtn, bossCloseBtn;
  var zoomBackdrop, zoomTitleEl, zoomStageEl, zoomChestsEl, zoomPrevBtn, zoomNextBtn, zoomCloseBtn, zoomDoneBtn;

  function safeFn(name) {
    return typeof window[name] === "function" ? window[name] : null;
  }

  function refreshDunkaLogic() {
    var f1 = safeFn("updateLocationAvailability");
    if (f1) try { f1(); } catch (e) {}
    var f2 = safeFn("updateMapTracker");
    if (f2) try { f2(); } catch (e) {}
  }

  function iconForName(rawName) {
    var name = (rawName || "").trim();
    if (!name) return null;
    if (ICON_MAP[name]) return ICON_MAP[name];
    if (name.indexOf("Bottle") === 0) return "images/items/bottle1.png";
    if (name.indexOf("Big Key") !== -1) return "images/dungeons/bigkey.png";
    if (name.indexOf("Key") !== -1) return "images/dungeons/smallkeyfull.png";
    return null;
  }

  function cleanCaption(raw) {
    return String(raw || "").replace(/\{[^}]+\}/g, "").replace(/\s+/g, " ").trim();
  }

  function getSram() {
    return window.__alttprLiveSram || window.autotrackPrevData || null;
  }

  function hasBit(sram, pair) {
    if (!sram || !pair) return false;
    return (sram[pair[0]] & pair[1]) !== 0;
  }

  function dunChestKey(dunId, idx) {
    return dunId + ":" + idx;
  }

  function isDunChestOpened(dun, idx, sram) {
    var ch = dun.chests[idx];
    var fromSram = sram ? ((sram[ch.off] & ch.mask) !== 0) : false;
    var k = dunChestKey(dun.id, idx);
    if (manualDunChecks[k] === true) return true;
    if (manualDunChecks[k] === false) return false;
    return fromSram;
  }

  function dunKeyDropKey(dunId, idx) {
    return dunId + ":kd:" + idx;
  }

  function isKeyDropCollected(dun, idx, sram) {
    var kd = (dun.keyDrops || [])[idx];
    if (!kd) return false;
    var fromSram = sram ? ((sram[kd.off] & kd.mask) !== 0) : false;
    var k = dunKeyDropKey(dun.id, idx);
    if (manualDunChecks[k] === true) return true;
    if (manualDunChecks[k] === false) return false;
    return fromSram;
  }

  function countKeyDrops(dun, sram) {
    var drops = dun.keyDrops || [];
    var got = 0;
    for (var i = 0; i < drops.length; i++) {
      if (isKeyDropCollected(dun, i, sram)) got++;
    }
    return { got: got, total: drops.length };
  }

  function countDungeon(dun, sram) {
    var opened = 0;
    for (var i = 0; i < dun.chests.length; i++) {
      if (isDunChestOpened(dun, i, sram)) opened++;
    }
    return { opened: opened, total: dun.chests.length, remaining: dun.chests.length - opened };
  }

  function findDungeonByByte(b) {
    if (typeof b !== "number" || b === 0xFF) return null;
    for (var i = 0; i < DUNGEONS.length; i++) {
      if (DUNGEONS[i].ramBytes.indexOf(b) !== -1) return DUNGEONS[i].id;
    }
    return null;
  }

  function getDungeonById(id) {
    for (var i = 0; i < DUNGEONS.length; i++) {
      if (DUNGEONS[i].id === id) return DUNGEONS[i];
    }
    return DUNGEONS[0];
  }

  function getDungeonByDunkaIdx(idx) {
    for (var i = 0; i < DUNGEONS.length; i++) {
      if (DUNGEONS[i].dunkaIndex === idx) return DUNGEONS[i];
    }
    return null;
  }

  // ---------- Bomb Count Helper (Always logically accessible; 0 bombs -> Purple) ----------
  function getActualBombCount() {
    if (typeof window.__alttprBombCount === "number") return window.__alttprBombCount;
    var sram = getSram();
    if (sram && typeof sram[0x343] === "number") return sram[0x343];
    return manualHasBombs ? 10 : 0;
  }

  function ensureLogicBombsEnabled() {
    if (window.items && window.items.bomb !== true) {
      window.items.bomb = true;
      refreshDunkaLogic();
    }
  }

  // ---------- Live SRAM Per-Chest Reachability (fixes false yellow in SW, DP, ToH, TT, SP, EP) ----------
  function isDunChestReachableLive(dun, idx, sram) {
    if (!sram || !dun || !window.items) return true;
    var fl = window.flags || {};
    if (fl.doorshuffle && fl.doorshuffle !== "N") return true;
    var it = window.items;
    var hasBK = hasBit(sram, dun.bigkey);
    var hasFire = Boolean(it.lantern || it.firerod);
    var hasSwordOrLess = (it.sword || 0) > 0 || fl.swordmode === "S";

    switch (dun.id) {
      case "SW":
        // 0..4 front chests, 5 Big Chest (SW Big Key), 6 Bridge (Fire Rod), 7 Boss (Fire Rod + Sword/Swordless)
        if (idx === 5) return hasBK;
        if (idx === 6) return Boolean(it.firerod);
        if (idx === 7) return Boolean(it.firerod && hasSwordOrLess);
        return true;
      case "DP":
        // 0 Map, 1 Torch (Boots), 2 Big Chest (BK), 3 Compass, 4 BK Chest, 5 Boss (BK + Fire + Glove)
        if (idx === 1) return Boolean(it.boots);
        if (idx === 2) return hasBK;
        if (idx === 5) return Boolean(hasBK && hasFire && (it.glove || 0) > 0);
        return true;
      case "ToH":
        // 0 Cage, 1 Map, 2 BK Chest (Fire), 3 Compass (BK), 4 Big Chest (BK), 5 Boss (BK)
        if (idx === 2) return hasFire;
        if (idx >= 3) return hasBK;
        return true;
      case "TT":
        // 0..3 Front, 4 Attic (BK), 5 Blind's Cell (BK), 6 Big Chest (BK + Hammer), 7 Boss (BK)
        if (idx === 6) return Boolean(hasBK && it.hammer);
        if (idx >= 4) return hasBK;
        return true;
      case "SP":
        // 0 Entrance, 1 Map, 2 Big Chest (BK + Hammer), 3..5 Hammer, 6..9 Hammer + Hookshot
        if (idx === 2) return Boolean(hasBK && it.hammer);
        if (idx >= 6) return Boolean(it.hammer && it.hookshot);
        if (idx >= 3) return Boolean(it.hammer);
        return true;
      case "EP":
        // 0..2 Free, 3 Big Chest (BK), 4 BK Chest (Lamp / dark-possible -> keep true), 5 Boss (Bow + BK)
        if (idx === 3) return hasBK;
        if (idx === 5) return Boolean(hasBK && (it.bow || 0) >= 2);
        return true;
      default:
        return true;
    }
  }

  function computeLiveSramDungeonReachable(dun, sram) {
    if (!sram || !dun) return -1;
    var fl = window.flags || {};
    if (fl.doorshuffle && fl.doorshuffle !== "N") return -1;
    if (["SW", "DP", "ToH", "TT", "SP", "EP"].indexOf(dun.id) === -1) return -1;
    var reachable = 0;
    for (var i = 0; i < dun.chests.length; i++) {
      if (isDunChestOpened(dun, i, sram)) continue;
      if (isDunChestReachableLive(dun, i, sram)) reachable++;
    }
    return reachable;
  }

  // ---------- Dungeon Color Classification (Green / Green+YellowRing / Orange / Yellow / Red / Done) ----------
  function classifyDungeonStatus(dIdx) {
    var it = window.items || {};
    var fl = window.flags || {};
    var dg = Array.isArray(window.dungeons) ? window.dungeons[dIdx] : null;
    var rem = typeof it["chest" + dIdx] === "number" ? it["chest" + dIdx] : 0;
    var beaten = dg ? Boolean(dg.is_beaten) : false;
    if (rem === 0 && (dIdx >= 10 || beaten)) return { color: "done", bossUnknownRing: false };

    // Live SRAM override: if SRAM proves 0 remaining chests in this dungeon are reachable
    // (e.g. Skull Woods with all 5 front chests opened, no Big Key, no Fire Rod), mark locked/red!
    var sram = getSram();
    var dunMeta = getDungeonByDunkaIdx(dIdx);
    if (sram && dunMeta) {
      var liveReach = computeLiveSramDungeonReachable(dunMeta, sram);
      if (liveReach === 0) return { color: "red", bossUnknownRing: false };
    }

    var chestAvail = dg && typeof dg.can_get_chest === "function" ? dg.can_get_chest() : "unavailable";
    var bossAvail = dg && typeof dg.is_beatable === "function" ? dg.is_beatable() : "available";

    // Boss Shuffle with unidentified boss:
    // If the player has ALL traversal requirements to reach the boss (ignoring boss shuffle uncertainty),
    // show GREEN center with a YELLOW outer ring until the boss is identified in the Boss Picker.
    var isBossShuffle = fl.bossshuffle && fl.bossshuffle !== "N";
    var curBoss = Array.isArray(window.enemizer) ? (window.enemizer[dIdx] || 0) : 0;
    if (isBossShuffle && dIdx < 10 && !beaten && curBoss === 0 && bossAvail === "possible" && dg) {
      var prevShuffle = fl.bossshuffle;
      var travBoss = "unavailable";
      var travChest = "unavailable";
      fl.bossshuffle = "N";
      try {
        travBoss = typeof dg.is_beatable === "function" ? dg.is_beatable() : "unavailable";
        travChest = typeof dg.can_get_chest === "function" ? dg.can_get_chest() : "unavailable";
      } catch (e) {}
      fl.bossshuffle = prevShuffle;
      if (travBoss === "available" && (travChest === "available" || rem === 0)) {
        return { color: "green", bossUnknownRing: true };
      }
    }

    if (chestAvail === "available") {
      if (dIdx < 10 && !beaten && bossAvail !== "available") {
        return { color: "orange", bossUnknownRing: false }; // Can enter/get chests, cannot complete dungeon yet
      }
      return { color: "green", bossUnknownRing: false };
    }
    if (chestAvail === "possible" || chestAvail === "darkavailable" || chestAvail === "darkpossible") {
      return { color: "yellow", bossUnknownRing: false };
    }
    if (chestAvail === "partialavailable") return { color: "orange", bossUnknownRing: false };
    return { color: "red", bossUnknownRing: false };
  }

  function classifyDungeonColor(dIdx) {
    return classifyDungeonStatus(dIdx).color;
  }

  function applyEmoMapDungeonColors() {
    if (!Array.isArray(window.dungeons)) return;
    for (var d = 0; d < window.dungeons.length; d++) {
      var el = document.getElementById("dungeon" + d);
      if (!el) continue;
      var st = classifyDungeonStatus(d);
      el.classList.toggle("alttpr-emo-partial", st.color === "orange");
      el.classList.toggle("alttpr-emo-locked", st.color === "red");
      el.classList.toggle("alttpr-boss-unk-ring", Boolean(st.bossUnknownRing));
    }
  }

  function applyBombNeedHighlights() {
    var noBombs = getActualBombCount() === 0;
    var it = window.items || {};
    if (Array.isArray(window.chests)) {
      for (var i = 0; i < window.chests.length; i++) {
        var el = document.getElementById("locationMap" + i);
        var c = window.chests[i];
        if (!el || !c) continue;
        if (!noBombs || c.is_opened) {
          el.classList.remove("alttpr-need-bombs");
          continue;
        }
        var availWith = typeof c.is_available === "function" ? c.is_available() : "unavailable";
        if (availWith === "unavailable" || availWith === "information" || availWith === "opened") {
          el.classList.remove("alttpr-need-bombs");
          continue;
        }
        var needsBombs = false;
        // 1. Check Dunka's own logic with items.bomb temporarily false
        var prevBomb = it.bomb;
        it.bomb = false;
        try {
          var availWithout = typeof c.is_available === "function" ? c.is_available() : availWith;
          if (availWithout === "unavailable" || (availWith === "available" && availWithout === "partialavailable")) {
            needsBombs = true;
          }
        } catch (e) {}
        it.bomb = prevBomb;

        // 2. Also check Dunka's {bomb} tag in caption (Open/Standard assumes bombs in logic)
        if (!needsBombs && c.caption && c.caption.indexOf("{bomb}") !== -1) {
          var bootsBypass = c.caption.indexOf("{bomb}/{boots}") !== -1 && Boolean(it.boots);
          if (!bootsBypass) needsBombs = true;
        }
        el.classList.toggle("alttpr-need-bombs", needsBombs);
      }
    }
    if (Array.isArray(window.dungeons)) {
      for (var d = 0; d < window.dungeons.length; d++) {
        var del = document.getElementById("dungeon" + d);
        var dg = window.dungeons[d];
        if (!del || !dg) continue;
        if (!noBombs || del.classList.contains("opened") || del.classList.contains("alttpr-emo-locked")) {
          del.classList.remove("alttpr-need-bombs");
          continue;
        }
        var dWith = typeof dg.can_get_chest === "function" ? dg.can_get_chest() : "unavailable";
        var dNeeds = false;
        if (dWith !== "unavailable") {
          var prevB = it.bomb;
          it.bomb = false;
          try {
            var dWithout = typeof dg.can_get_chest === "function" ? dg.can_get_chest() : dWith;
            if (dWithout === "unavailable") dNeeds = true;
          } catch (e) {}
          it.bomb = prevB;
        }
        del.classList.toggle("alttpr-need-bombs", dNeeds);
      }
    }
  }

  function computeGoMode() {
    var it = window.items || {};
    var fl = window.flags || {};
    var dgs = window.dungeons || [];
    var prz = window.prizes || [];
    if (fl.goals === "P") {
      // Pedestal goal: 3 pendants (prize 1 = green pendant, prize 2 = blue/red pendant)
      var pends = 0;
      for (var i = 0; i < 10; i++) {
        if ((prz[i] === 1 || prz[i] === 2) && it["boss" + i]) pends++;
      }
      return pends >= 3;
    }
    var crystals = 0;
    for (var k = 0; k < 10; k++) {
      if ((prz[k] === 3 || prz[k] === 4) && it["boss" + k]) crystals++;
    }
    var reqTower = parseInt(fl.opentowercount, 10);
    if (isNaN(reqTower)) reqTower = 7;
    var reqGanon = parseInt(fl.ganonvulncount, 10);
    if (isNaN(reqGanon)) reqGanon = 7;

    var hasWeapon = (fl.swordmode === "S" ? Boolean(it.hammer) : (it.sword || 0) >= 2);
    var hasFire = Boolean(it.lantern || it.firerod);
    var hasSilvers = (it.bow || 0) === 1 || (it.bow || 0) === 3 || fl.swordmode === "S";
    if (fl.goals === "F") {
      return crystals >= reqGanon && hasWeapon && hasFire && hasSilvers;
    }
    if (fl.goals === "A") {
      for (var a = 0; a < 10; a++) if (!it["boss" + a]) return false;
      return Boolean(it.agahnim) && hasWeapon && hasFire;
    }
    // Standard Defeat Ganon: enough crystals for GT + Ganon, sword/fire/bow
    var gtEntry = dgs[10] && typeof dgs[10].is_beatable === "function" ? dgs[10].is_beatable() : "unavailable";
    return (crystals >= reqTower && crystals >= reqGanon && hasWeapon && hasFire && (it.bow || 0) >= 2 && (gtEntry === "available" || Boolean(it.agahnim2)));
  }

  function computeTotalChecks() {
    var opened = 0;
    var total = 0;
    if (Array.isArray(window.chests)) {
      for (var i = 0; i < window.chests.length; i++) {
        if (!window.chests[i]) continue;
        total++;
        if (window.chests[i].is_opened) opened++;
      }
    }
    var sram = getSram();
    var it = window.items || {};
    if (sram) {
      for (var d = 0; d < DUNGEONS.length; d++) {
        var c = countDungeon(DUNGEONS[d], sram);
        opened += c.opened;
        total += c.total;
      }
    } else {
      for (var k = 0; k <= 12; k++) {
        var mx = typeof it["maxchest" + k] === "number" ? it["maxchest" + k] : 0;
        var rem = typeof it["chest" + k] === "number" ? it["chest" + k] : 0;
        total += mx;
        opened += Math.max(0, mx - rem);
      }
    }
    return { opened: opened, total: Math.max(total, 1) };
  }

  // ---------- Build & Render EmoTracker HUD ----------
  function buildHudSkeleton() {
    hudEl = document.createElement("div");
    hudEl.id = "alttpr-emo-hud";
    hudEl.innerHTML =
      '<div class="emo-top-split">' +
      '  <div class="emo-items-grid" id="emo-items-grid"></div>' +
      '  <div class="emo-lw-dungeons" id="emo-lw-dungeons"></div>' +
      '</div>' +
      '<div class="emo-dw-strip" id="emo-dw-strip"></div>' +
      '<div class="emo-meta-bar">' +
      '  <div class="emo-legend">' +
      '    <span class="emo-leg-item"><span class="emo-dot green"></span>' + (STR.legendGreen || "Available") + '</span>' +
      '    <span class="emo-leg-item"><span class="emo-dot blue"></span>' + (STR.legendBlue || "Peek only") + '</span>' +
      '    <span class="emo-leg-item"><span class="emo-dot yellow"></span>' + (STR.legendYellow || "Out of logic") + '</span>' +
      '    <span class="emo-leg-item"><span class="emo-dot orange"></span>' + (STR.legendOrange || "Partial dungeon") + '</span>' +
      '    <span class="emo-leg-item"><span class="emo-dot purple"></span>' + (STR.legendNoBombs || "Need bombs (0)") + '</span>' +
      '    <span class="emo-leg-item"><span class="emo-dot boss-unk"></span>' + (STR.legendBossUnk || "Unknown boss") + '</span>' +
      '  </div>' +
      '  <div class="emo-sni-live" id="emo-sni-live"></div>' +
      '</div>';

    var appEl = document.getElementById("app");
    var mapEl = document.getElementById("map");
    if (mapEl && mapEl.parentNode) {
      mapEl.parentNode.insertBefore(hudEl, mapEl);
    } else if (appEl) {
      appEl.insertBefore(hudEl, appEl.firstChild);
    }
    // Move #caption right after #map so it sits cleanly underneath the side-by-side maps
    var capEl = document.getElementById("caption");
    if (capEl && mapEl && mapEl.parentNode && capEl.parentNode === mapEl) {
      mapEl.parentNode.insertBefore(capEl, mapEl.nextSibling);
    }
  }

  function makeItemCell(imgSrc, isOn, title, onClick, badgeText, medTag) {
    var d = document.createElement("div");
    d.className = "emo-item" + (isOn ? "" : " off");
    d.title = title;
    var img = document.createElement("img");
    img.src = imgSrc;
    img.alt = title;
    d.appendChild(img);
    if (badgeText) {
      var b = document.createElement("span");
      b.className = "emo-item-badge";
      b.textContent = badgeText;
      d.appendChild(b);
    }
    if (medTag) {
      var mt = document.createElement("span");
      mt.className = "emo-med-tag";
      mt.textContent = medTag;
      d.appendChild(mt);
    }
    d.addEventListener("click", function () {
      onClick();
      scheduleSave();
      renderAll();
    });
    return d;
  }

  function medTagFor(medValue) {
    var meds = window.medallions || [0, 0];
    var mm = meds[0] === medValue;
    var tr = meds[1] === medValue;
    if (mm && tr) return "BOTH";
    if (mm) return "MM";
    if (tr) return "TR";
    return "";
  }

  function renderItemsGrid() {
    var grid = document.getElementById("emo-items-grid");
    if (!grid || !window.items) return;
    var it = window.items;
    grid.innerHTML = "";

    var tog = function (k) {
      if (typeof window.toggle === "function") window.toggle(k);
    };

    // Row 1: Bow, Boomerang, Hookshot, Bombs, Mushroom/Powder, Boots, Sword
    var bowVal = it.bow || 0;
    var bowImg = bowVal === 3 ? "images/items/bow3.png" : (bowVal === 2 ? "images/items/bow2.png" : (bowVal === 1 ? "images/items/bow1.png" : "images/items/bow0.png"));
    grid.appendChild(makeItemCell(bowImg, bowVal > 0, "Bow / Silver Arrows", function () { tog("bow"); }));

    var boomVal = it.boomerang || 0;
    var boomImg = boomVal === 3 ? "images/items/boomerang3.png" : (boomVal === 2 ? "images/items/boomerang2.png" : "images/items/boomerang1.png");
    grid.appendChild(makeItemCell(boomImg, boomVal > 0, "Boomerang", function () { tog("boomerang"); }));

    grid.appendChild(makeItemCell("images/items/hookshot.png", Boolean(it.hookshot), "Hookshot", function () { tog("hookshot"); }));
    var bombCount = getActualBombCount();
    grid.appendChild(
      makeItemCell(
        "images/items/bomb.png",
        bombCount > 0,
        "Bombs (" + bombCount + ") — always accessible in logic",
        function () {
          manualHasBombs = !manualHasBombs;
          if (typeof window.__alttprBombCount === "number") {
            window.__alttprBombCount = bombCount > 0 ? 0 : 10;
          }
          ensureLogicBombsEnabled();
        },
        String(bombCount)
      )
    );

    // Split Mushroom / Powder
    var mp = document.createElement("div");
    mp.className = "emo-split-cell";
    var mp1 = document.createElement("div");
    mp1.className = "emo-split-half" + (it.mushroom ? "" : " off");
    mp1.title = "Mushroom";
    mp1.innerHTML = '<img src="images/items/mushroom.png" alt="Mushroom">';
    mp1.addEventListener("click", function () { tog("mushroom"); scheduleSave(); renderAll(); });
    var mp2 = document.createElement("div");
    mp2.className = "emo-split-half" + (it.powder ? "" : " off");
    mp2.title = "Magic Powder";
    mp2.innerHTML = '<img src="images/items/powder.png" alt="Powder">';
    mp2.addEventListener("click", function () { tog("powder"); scheduleSave(); renderAll(); });
    mp.appendChild(mp1);
    mp.appendChild(mp2);
    grid.appendChild(mp);

    grid.appendChild(makeItemCell("images/items/boots.png", Boolean(it.boots), "Pegasus Boots", function () { tog("boots"); }));

    var swVal = it.sword || 0;
    var swImg = "images/items/sword" + Math.max(1, Math.min(4, swVal || 1)) + ".png";
    grid.appendChild(makeItemCell(swImg, swVal > 0, "Sword", function () { tog("sword"); }, swVal > 0 ? String(swVal) : ""));

    // Row 2: Fire Rod, Ice Rod, Bombos, Ether, Quake, Lamp, Shield
    grid.appendChild(makeItemCell("images/items/firerod.png", Boolean(it.firerod), "Fire Rod", function () { tog("firerod"); }));
    grid.appendChild(makeItemCell("images/items/icerod.png", Boolean(it.icerod), "Ice Rod", function () { tog("icerod"); }));
    grid.appendChild(makeItemCell("images/items/bombos.png", Boolean(it.bombos), "Bombos", function () { tog("bombos"); }, "", medTagFor(1)));
    grid.appendChild(makeItemCell("images/items/ether.png", Boolean(it.ether), "Ether", function () { tog("ether"); }, "", medTagFor(2)));
    grid.appendChild(makeItemCell("images/items/quake.png", Boolean(it.quake), "Quake", function () { tog("quake"); }, "", medTagFor(3)));
    grid.appendChild(makeItemCell("images/items/lantern.png", Boolean(it.lantern), "Lamp", function () { tog("lantern"); }));

    var shVal = it.shield || 0;
    var shImg = "images/items/shield" + Math.max(1, Math.min(3, shVal || 1)) + ".png";
    grid.appendChild(makeItemCell(shImg, shVal > 0, "Shield", function () { tog("shield"); }, shVal > 1 ? String(shVal) : ""));

    // Row 3: Hammer, Flute/Shovel, Net, Book, Gloves, Flippers, Tunic
    grid.appendChild(makeItemCell("images/items/hammer.png", Boolean(it.hammer), "Hammer", function () { tog("hammer"); }));

    var fs = document.createElement("div");
    fs.className = "emo-split-cell";
    var fs1 = document.createElement("div");
    fs1.className = "emo-split-half" + (it.flute ? "" : " off");
    fs1.title = "Flute";
    fs1.innerHTML = '<img src="images/items/flute.png" alt="Flute">';
    fs1.addEventListener("click", function () { tog("flute"); scheduleSave(); renderAll(); });
    var fs2 = document.createElement("div");
    fs2.className = "emo-split-half" + (it.shovel ? "" : " off");
    fs2.title = "Shovel";
    fs2.innerHTML = '<img src="images/items/shovel.png" alt="Shovel">';
    fs2.addEventListener("click", function () { tog("shovel"); scheduleSave(); renderAll(); });
    fs.appendChild(fs1);
    fs.appendChild(fs2);
    grid.appendChild(fs);

    grid.appendChild(makeItemCell("images/items/net.png", Boolean(it.net), "Bug Net", function () { tog("net"); }));
    grid.appendChild(makeItemCell("images/items/book.png", Boolean(it.book), "Book of Mudora", function () { tog("book"); }));

    var glVal = it.glove || 0;
    var glImg = glVal >= 2 ? "images/items/glove2.png" : "images/items/glove1.png";
    grid.appendChild(makeItemCell(glImg, glVal > 0, "Gloves", function () { tog("glove"); }));

    grid.appendChild(makeItemCell("images/items/flippers.png", Boolean(it.flippers), "Flippers", function () { tog("flippers"); }));

    var tnVal = Math.max(1, Math.min(3, it.tunic || 1));
    grid.appendChild(makeItemCell("images/sprites/link_tunic" + tnVal + ".png", true, "Tunic", function () { tog("tunic"); }));

    // Row 4: 4 Bottles, Somaria, Byrna, Cape, Mirror, Moon Pearl, GO Mode
    var bCell = document.createElement("div");
    bCell.className = "emo-bottles-cell";
    for (var b = 1; b <= 4; b++) {
      (function (idx) {
        var val = it["bottle" + idx] || 0;
        var bm = document.createElement("div");
        bm.className = "emo-bottle-mini" + (val > 0 ? "" : " off");
        bm.title = "Bottle " + idx;
        bm.innerHTML = '<img src="images/items/bottle' + (val > 0 ? val : 1) + '.png" alt="B' + idx + '">';
        bm.addEventListener("click", function () { tog("bottle" + idx); scheduleSave(); renderAll(); });
        bCell.appendChild(bm);
      })(b);
    }
    grid.appendChild(bCell);

    grid.appendChild(makeItemCell("images/items/somaria.png", Boolean(it.somaria), "Cane of Somaria", function () { tog("somaria"); }));
    grid.appendChild(makeItemCell("images/items/byrna.png", Boolean(it.byrna), "Cane of Byrna", function () { tog("byrna"); }));
    grid.appendChild(makeItemCell("images/items/cape.png", Boolean(it.cape), "Magic Cape", function () { tog("cape"); }));
    grid.appendChild(makeItemCell("images/items/mirror.png", Boolean(it.mirror), "Magic Mirror", function () { tog("mirror"); }));
    grid.appendChild(makeItemCell("images/items/moonpearl.png", Boolean(it.moonpearl), "Moon Pearl", function () { tog("moonpearl"); }));

    var goCell = document.createElement("div");
    goCell.className = "emo-go-cell" + (computeGoMode() ? " go-ready" : "");
    goCell.title = "Go Mode";
    goCell.textContent = "GO";
    grid.appendChild(goCell);
  }

  function getBossIconForDungeon(dIdx) {
    var en = Array.isArray(window.enemizer) ? (window.enemizer[dIdx] || 0) : 0;
    var fl = window.flags || {};
    if (en >= 1 && en <= 10) return "images/dungeons/boss" + (en - 1) + ".png";
    if (fl.bossshuffle && fl.bossshuffle !== "N") return "images/dungeons/prize0.png";
    return "images/dungeons/boss" + dIdx + ".png";
  }

  function makePrizeBtn(dIdx) {
    var prz = Array.isArray(window.prizes) ? (window.prizes[dIdx] || 0) : 0;
    var b = document.createElement("div");
    b.className = "emo-icon-btn";
    b.title = "Prize (click to cycle)";
    b.innerHTML = '<img src="images/dungeons/prize' + Math.min(4, Math.max(0, prz)) + '.png" alt="Prize">';
    b.addEventListener("click", function () {
      if (typeof window.toggle_dungeon === "function") window.toggle_dungeon(dIdx);
      scheduleSave();
      renderAll();
    });
    b.addEventListener("contextmenu", function (ev) {
      ev.preventDefault();
      if (typeof window.rightClickPrize === "function") window.rightClickPrize(dIdx);
      scheduleSave();
      renderAll();
    });
    return b;
  }

  function makeBossBtn(dIdx) {
    var it = window.items || {};
    var beaten = Boolean(it["boss" + dIdx]);
    var b = document.createElement("div");
    b.className = "emo-icon-btn" + (beaten ? " boss-dead" : "");
    b.title = (STR.bossTitle || "Boss") + " (click: select / right-click: defeat)";
    b.innerHTML = '<img src="' + getBossIconForDungeon(dIdx) + '" alt="Boss">';
    b.addEventListener("click", function () {
      openBossModal(dIdx);
    });
    b.addEventListener("contextmenu", function (ev) {
      ev.preventDefault();
      if (typeof window.toggle === "function") window.toggle("boss" + dIdx);
      scheduleSave();
      renderAll();
    });
    return b;
  }

  function makeChestBox(dIdx) {
    var it = window.items || {};
    var rem = typeof it["chest" + dIdx] === "number" ? it["chest" + dIdx] : 0;
    var st = classifyDungeonStatus(dIdx);
    var box = document.createElement("div");
    box.className = "emo-chest-box " + (rem === 0 ? "open" : "closed") + (st.bossUnknownRing ? " boss-unk-ring" : "");
    box.title = "Chests remaining (click -1 / right-click +1)";
    if (rem > 0) {
      box.innerHTML = '<span class="emo-chest-num c-' + st.color + '">' + rem + '</span>';
    }
    box.addEventListener("click", function () {
      if (typeof window.toggle === "function") window.toggle("chest" + dIdx);
      scheduleSave();
      renderAll();
    });
    box.addEventListener("contextmenu", function (ev) {
      ev.preventDefault();
      if (typeof window.rightClickChest === "function") window.rightClickChest("chest" + dIdx);
      scheduleSave();
      renderAll();
    });
    return box;
  }

  function makeSmallKeyBox(keyProp, dunId) {
    var it = window.items || {};
    var sram = getSram();
    var val = typeof it[keyProp] === "number" ? it[keyProp] : 0;
    if (sram && dunId) {
      var dm = getDungeonById(dunId);
      if (dm && typeof sram[dm.smallkey] === "number") {
        val = sram[dm.smallkey];
      }
    }
    var box = document.createElement("div");
    box.className = "emo-key-box" + (val === 0 ? " zero" : "");
    box.title = "Small Keys (click +1 / right-click -1)";
    box.innerHTML = '<img src="images/dungeons/smallkey.png" alt="Key"><span class="emo-key-num">' + val + '</span>';
    box.addEventListener("click", function () {
      if (typeof window.toggle === "function") window.toggle(keyProp);
      scheduleSave();
      renderAll();
    });
    box.addEventListener("contextmenu", function (ev) {
      ev.preventDefault();
      if (typeof window.rightClickKey === "function") window.rightClickKey(keyProp);
      scheduleSave();
      renderAll();
    });
    return box;
  }

  function makeBigKeyBtn(bkProp) {
    var it = window.items || {};
    var hasBk = Boolean(it[bkProp]);
    var b = document.createElement("div");
    b.className = "emo-icon-btn" + (hasBk ? "" : " off");
    b.title = "Big Key";
    b.innerHTML = '<img src="images/dungeons/bigkey.png" alt="BK">';
    b.addEventListener("click", function () {
      if (typeof window.toggle === "function") window.toggle(bkProp);
      scheduleSave();
      renderAll();
    });
    return b;
  }

  function renderLwDungeons() {
    var el = document.getElementById("emo-lw-dungeons");
    if (!el || !window.items) return;
    el.innerHTML = "";
    for (var i = 0; i < LW_DUNGEONS.length; i++) {
      (function (cfg) {
        var row = document.createElement("div");
        row.className = "emo-lw-row" + (liveDungeonId === cfg.id ? " live-here" : "");

        var code = document.createElement("div");
        var beaten = cfg.hasBoss && Boolean(window.items["boss" + cfg.dIdx]);
        code.className = "emo-dun-code" + (beaten ? " beaten" : "");
        code.textContent = cfg.label;
        code.title = "Open " + cfg.label + " interior map";
        code.addEventListener("click", function () { openDungeonPanel(cfg.id); });
        row.appendChild(code);

        row.appendChild(cfg.hasPrize ? makePrizeBtn(cfg.dIdx) : document.createElement("div"));
        row.appendChild(cfg.hasBoss ? makeBossBtn(cfg.dIdx) : document.createElement("div"));
        row.appendChild(makeChestBox(cfg.dIdx));
        row.appendChild(makeSmallKeyBox(cfg.keyProp, cfg.id));
        row.appendChild(makeBigKeyBtn(cfg.bkProp));

        el.appendChild(row);
      })(LW_DUNGEONS[i]);
    }
  }

  function renderDwStripAndStatus() {
    var strip = document.getElementById("emo-dw-strip");
    if (!strip || !window.items) return;
    strip.innerHTML = "";

    for (var i = 0; i < DW_DUNGEONS.length; i++) {
      (function (cfg) {
        var col = document.createElement("div");
        col.className = "emo-dw-col" + (liveDungeonId === cfg.id ? " live-here" : "");

        var head = document.createElement("div");
        head.className = "emo-dw-head";
        var code = document.createElement("div");
        var beaten = cfg.hasBoss && Boolean(window.items["boss" + cfg.dIdx]);
        code.className = "emo-dun-code" + (beaten ? " beaten" : "");
        code.textContent = cfg.label;
        code.title = "Open " + cfg.label + " interior map";
        code.addEventListener("click", function () { openDungeonPanel(cfg.id); });
        head.appendChild(code);

        if (typeof cfg.medIdx === "number") {
          var medVal = (window.medallions && window.medallions[cfg.medIdx]) || 0;
          var mImg = document.createElement("img");
          mImg.className = "emo-dw-med";
          mImg.src = "images/dungeons/medallion" + medVal + ".png";
          mImg.alt = "Med";
          mImg.title = "Medallion (click to cycle)";
          mImg.addEventListener("click", function () {
            if (typeof window.toggle_medallion === "function") window.toggle_medallion(cfg.medIdx);
            scheduleSave();
            renderAll();
          });
          head.appendChild(mImg);
        }
        col.appendChild(head);

        var pb = document.createElement("div");
        pb.className = "emo-dw-pb-row";
        if (cfg.hasPrize) pb.appendChild(makePrizeBtn(cfg.dIdx));
        if (cfg.hasBoss) pb.appendChild(makeBossBtn(cfg.dIdx));
        col.appendChild(pb);

        col.appendChild(makeChestBox(cfg.dIdx));
        col.appendChild(makeSmallKeyBox(cfg.keyProp, cfg.id));
        col.appendChild(makeBigKeyBtn(cfg.bkProp));

        strip.appendChild(col);
      })(DW_DUNGEONS[i]);
    }

    // Far-right status column: Agahnim 1/2 split, GT sign, Ganon goal, Check counter
    var stCol = document.createElement("div");
    stCol.className = "emo-status-col";

    var agaWrap = document.createElement("div");
    agaWrap.className = "emo-aga-split";
    agaWrap.title = "Agahnim 1 (left) / Agahnim 2 (right)";
    var aga1 = document.createElement("div");
    aga1.className = "emo-aga-half left" + (window.items.agahnim ? "" : " off");
    aga1.addEventListener("click", function () {
      if (typeof window.toggle === "function") window.toggle("agahnim");
      scheduleSave();
      renderAll();
    });
    var aga2 = document.createElement("div");
    aga2.className = "emo-aga-half right" + (window.items.agahnim2 ? "" : " off");
    aga2.addEventListener("click", function () {
      if (typeof window.toggle === "function") window.toggle("agahnim2");
      scheduleSave();
      renderAll();
    });
    agaWrap.appendChild(aga1);
    agaWrap.appendChild(aga2);
    stCol.appendChild(agaWrap);

    var fl = window.flags || {};
    var gtVal = fl.opentowercount !== undefined && fl.opentowercount !== "" ? String(fl.opentowercount) : "?";
    var gtSign = document.createElement("div");
    gtSign.className = "emo-gt-sign";
    gtSign.title = "GT Tower Crystals (click to cycle)";
    gtSign.innerHTML = '<span>GT</span><span class="num">' + gtVal + '</span>';
    gtSign.addEventListener("click", function () {
      var cur = parseInt(fl.opentowercount, 10);
      var next = isNaN(cur) ? 7 : (cur <= 0 ? "" : cur - 1);
      if (typeof window.setCrystalGoal === "function") window.setCrystalGoal(next);
      else fl.opentowercount = next;
      scheduleSave();
      renderAll();
    });
    stCol.appendChild(gtSign);

    var ganVal = fl.ganonvulncount !== undefined && fl.ganonvulncount !== "" ? String(fl.ganonvulncount) : "?";
    var ganIcon = fl.goals === "A" ? "images/dungeons/alldungeons.png" : (ganVal !== "?" ? "images/dungeons/ganon" + ganVal + ".png" : "images/dungeons/ganon.png");
    var ganBox = document.createElement("div");
    ganBox.className = "emo-ganon-goal";
    ganBox.title = "Ganon / Goal Crystals (click to cycle)";
    ganBox.innerHTML = '<img src="' + ganIcon + '" alt="Goal"><span class="emo-ganon-num">' + ganVal + '</span>';
    ganBox.addEventListener("click", function () {
      var cur = parseInt(fl.ganonvulncount, 10);
      var next = isNaN(cur) ? 7 : (cur <= 0 ? "" : cur - 1);
      if (typeof window.setGanonGoal === "function") window.setGanonGoal(next);
      else fl.ganonvulncount = next;
      scheduleSave();
      renderAll();
    });
    stCol.appendChild(ganBox);

    var chk = computeTotalChecks();
    var pct = Math.min(100, Math.round((chk.opened / chk.total) * 100));
    var chkBox = document.createElement("div");
    chkBox.className = "emo-checks-box";
    chkBox.title = chk.opened + " / " + chk.total + " checks";
    chkBox.innerHTML =
      '<div class="emo-checks-bar"><div class="emo-checks-fill" style="width:' + pct + '%"></div></div>' +
      '<div class="emo-checks-num">' + chk.opened + '</div>';
    stCol.appendChild(chkBox);

    strip.appendChild(stCol);
  }

  // ---------- Boss Shuffle Modal ----------
  function openBossModal(dIdx) {
    activeBossDungeonIdx = dIdx;
    renderBossModal();
    if (bossBackdrop) bossBackdrop.classList.add("open");
  }

  function closeBossModal() {
    if (bossBackdrop) bossBackdrop.classList.remove("open");
    activeBossDungeonIdx = -1;
  }

  function renderBossModal() {
    if (activeBossDungeonIdx < 0 || !bossGridEl) return;
    var dun = getDungeonByDunkaIdx(activeBossDungeonIdx);
    var curBoss = Array.isArray(window.enemizer) ? (window.enemizer[activeBossDungeonIdx] || 0) : 0;
    var beaten = Boolean(window.items && window.items["boss" + activeBossDungeonIdx]);

    bossTitleEl.textContent = "👑 " + (dun ? dun.name : "Dungeon") + " · " + (STR.bossTitle || "Boss");
    bossDefeatBtn.textContent = beaten ? ("↺ " + (STR.bossUndefeated || "Mark alive")) : ("✓ " + (STR.bossDefeated || "Mark defeated"));

    bossGridEl.innerHTML = "";
    for (var i = 0; i < BOSS_CATALOG.length; i++) {
      (function (b) {
        var btn = document.createElement("button");
        btn.type = "button";
        btn.className = "alttpr-boss-opt" + (curBoss === b.id ? " active" : "");
        btn.innerHTML = '<img src="' + b.img + '" alt="' + b.name + '"><span>' + b.name + '</span>' + (b.hint ? '<small>' + b.hint + '</small>' : '');
        btn.addEventListener("click", function () {
          if (Array.isArray(window.enemizer)) {
            window.enemizer[activeBossDungeonIdx] = b.id;
            var domEn = document.getElementById("dungeonEnemy" + activeBossDungeonIdx);
            if (domEn) domEn.className = "enemizer-" + b.id;
          }
          refreshDunkaLogic();
          scheduleSave();
          renderAll();
          closeBossModal();
        });
        bossGridEl.appendChild(btn);
      })(BOSS_CATALOG[i]);
    }
  }

  // ---------- Visual Dungeon Interior Map (eg1.png) & Checklist ----------
  function openDungeonPanel(dunId) {
    if (dunId) selectedDunId = dunId;
    else if (autoFollow && liveDungeonId) selectedDunId = liveDungeonId;
    dunOpen = true;
    if (dunBackdrop) dunBackdrop.classList.add("open");
    renderDungeonPanel();
  }

  function closeDungeonPanel() {
    dunOpen = false;
    if (dunBackdrop) dunBackdrop.classList.remove("open");
    updateDungeonButton();
  }

  function updateDungeonButton() {
    if (!dunBtn) return;
    var sram = getSram();
    dunBtn.classList.toggle("open", dunOpen);
    if (liveDungeonId) {
      var ld = getDungeonById(liveDungeonId);
      var cnt = countDungeon(ld, sram);
      dunBtn.classList.add("in-dungeon");
      dunBtn.textContent = "🏰 " + ld.id + " (" + cnt.opened + "/" + cnt.total + ")";
    } else {
      dunBtn.classList.remove("in-dungeon");
      dunBtn.textContent = STR.dunBtn || "🏰 Dungeons";
    }
  }

  function renderDungeonMap(dun, sram) {
    var frag = document.createDocumentFragment();
    var floors = dun.floors || [];

    // Map supertile -> chest indices and keyDrop indices
    var byRoom = {};
    for (var i = 0; i < dun.chests.length; i++) {
      var st = dun.chests[i].off >> 1;
      if (!byRoom[st]) byRoom[st] = [];
      byRoom[st].push(i);
    }
    var kdByRoom = {};
    var keyDrops = dun.keyDrops || [];
    for (var ki = 0; ki < keyDrops.length; ki++) {
      var kst = keyDrops[ki].off >> 1;
      if (!kdByRoom[kst]) kdByRoom[kst] = [];
      kdByRoom[kst].push(ki);
    }

    for (var f = 0; f < floors.length; f++) {
      var fl = floors[f];
      var sec = document.createElement("div");
      sec.className = "alttpr-floor-section";

      var ft = document.createElement("div");
      ft.className = "alttpr-floor-title";
      ft.textContent = fl.name;
      sec.appendChild(ft);

      var grid = document.createElement("div");
      grid.className = "alttpr-dmap-grid";
      grid.style.gridTemplateColumns = "repeat(" + (fl.cols || 3) + ", minmax(0, 1fr))";

      for (var r = 0; r < fl.rooms.length; r++) {
        (function (rm) {
          var roomChests = byRoom[rm.st] || [];
          var roomKeyDrops = kdByRoom[rm.st] || [];
          var col = rm.st % 16;
          var row = Math.floor(rm.st / 16);
          var bx = ((col * 128.5 + 0.5) / 1928) * 100;
          var by = ((row * 128.5 + 0.5) / 1928) * 100;

          var allDone = (roomChests.length + roomKeyDrops.length) > 0;
          for (var ci = 0; ci < roomChests.length; ci++) {
            if (!isDunChestOpened(dun, roomChests[ci], sram)) {
              allDone = false;
              break;
            }
          }
          if (allDone) {
            for (var kci = 0; kci < roomKeyDrops.length; kci++) {
              if (!isKeyDropCollected(dun, roomKeyDrops[kci], sram)) {
                allDone = false;
                break;
              }
            }
          }
          var isHere = liveDungeonId === dun.id && currentRoomId === rm.st;

          var tile = document.createElement("div");
          tile.className = "alttpr-dmap-room"
            + (allDone ? " all-done" : "")
            + (rm.dark ? " is-dark-room" : "")
            + (isHere ? " link-here" : "");
          tile.style.gridColumn = String((rm.gx || 0) + 1);
          tile.style.gridRow = String((rm.gy || 0) + 1);
          tile.style.backgroundPosition = bx.toFixed(4) + "% " + by.toFixed(4) + "%";
          tile.title = (rm.label || ("0x" + rm.st.toString(16).toUpperCase())) + (rm.dark ? " · " + (STR.roomDark || "Dark room") : "");
          tile.addEventListener("click", function () {
            openRoomZoom(dun.id, rm.st);
          });

          if (rm.dark) {
            var dp = document.createElement("span");
            dp.className = "alttpr-room-dark-pill";
            dp.textContent = "🌑";
            tile.appendChild(dp);
          }

          if (isHere) {
            var lp = document.createElement("span");
            lp.className = "alttpr-room-link-pill";
            lp.textContent = "🧝 " + (STR.dunHere || "HERE");
            tile.appendChild(lp);
          }

          var pins = document.createElement("div");
          pins.className = "alttpr-room-pins";
          for (var p = 0; p < roomChests.length; p++) {
            (function (cIdx) {
              var ch = dun.chests[cIdx];
              var opened = isDunChestOpened(dun, cIdx, sram);
              var locked = !opened && !isDunChestReachableLive(dun, cIdx, sram);
              var pin = document.createElement("button");
              pin.type = "button";
              pin.className = "alttpr-room-pin " + (ch.tag || "chest") + (opened ? " opened" : (locked ? " locked" : ""));
              pin.title = ch.name + (locked ? " (Locked)" : "");
              pin.textContent = opened ? "✓" : (locked ? "🔒" : (ch.tag === "boss" ? "👑" : (ch.tag === "big" ? "🔑" : (ch.tag === "special" ? "🔥" : "📦"))));
              pin.addEventListener("click", function (ev) {
                ev.stopPropagation();
                var k = dunChestKey(dun.id, cIdx);
                manualDunChecks[k] = !isDunChestOpened(dun, cIdx, getSram());
                scheduleSave();
                renderAll();
              });
              pins.appendChild(pin);
            })(roomChests[p]);
          }
          for (var kp = 0; kp < roomKeyDrops.length; kp++) {
            (function (kdIdx) {
              var kd = keyDrops[kdIdx];
              var got = isKeyDropCollected(dun, kdIdx, sram);
              var isPot = kd.kind === "pot";
              var kpin = document.createElement("button");
              kpin.type = "button";
              kpin.className = "alttpr-room-pin " + (isPot ? "potkey" : "enemykey") + (got ? " opened" : "");
              kpin.title = kd.name + " (" + (isPot ? (STR.keyDropPot || "Pot Key") : (STR.keyDropEnemy || "Enemy Key")) + ")";
              kpin.textContent = got ? "✓" : (isPot ? "🏺" : "⚔");
              kpin.addEventListener("click", function (ev) {
                ev.stopPropagation();
                var k = dunKeyDropKey(dun.id, kdIdx);
                manualDunChecks[k] = !isKeyDropCollected(dun, kdIdx, getSram());
                scheduleSave();
                renderAll();
              });
              pins.appendChild(kpin);
            })(roomKeyDrops[kp]);
          }
          tile.appendChild(pins);

          var lbl = document.createElement("div");
          lbl.className = "alttpr-room-lbl";
          lbl.textContent = rm.label || ("0x" + rm.st.toString(16).toUpperCase());
          tile.appendChild(lbl);

          grid.appendChild(tile);
        })(fl.rooms[r]);
      }
      sec.appendChild(grid);
      frag.appendChild(sec);
    }
    return frag;
  }

  function renderDungeonList(dun, sram) {
    var list = document.createElement("div");
    list.className = "alttpr-dun-list";
    var rendered = 0;
    for (var j = 0; j < dun.chests.length; j++) {
      (function (idx) {
        var ch = dun.chests[idx];
        var opened = isDunChestOpened(dun, idx, sram);
        if (remainingOnly && opened) return;
        rendered++;
        var isHere = liveDungeonId === dun.id && currentRoomId === (ch.off >> 1);
        var icon = ch.tag === "boss" ? "👑" : (ch.tag === "big" ? "🔑" : (ch.tag === "special" ? "🔥" : "📦"));
        var row = document.createElement("div");
        row.className = "alttpr-dun-row" + (opened ? " opened" : "") + (isHere ? " link-here" : "");
        row.innerHTML =
          '<span class="alttpr-dun-row-left"><span>' + icon + '</span><span>' + ch.name + '</span></span>' +
          '<span class="alttpr-dun-check">' + (opened ? "✓" : "○") + '</span>';
        row.addEventListener("click", function () {
          var k = dunChestKey(dun.id, idx);
          manualDunChecks[k] = !isDunChestOpened(dun, idx, getSram());
          scheduleSave();
          renderAll();
        });
        list.appendChild(row);
      })(j);
    }
    if (rendered === 0) {
      var empty = document.createElement("div");
      empty.className = "alttpr-dun-note";
      empty.style.padding = "14px 8px";
      empty.textContent = STR.dunAllCleared || "All chests cleared!";
      list.appendChild(empty);
    }

    var keyDrops = dun.keyDrops || [];
    if (keyDrops.length) {
      var kdRows = [];
      for (var k = 0; k < keyDrops.length; k++) {
        (function (kdIdx) {
          var kd = keyDrops[kdIdx];
          var got = isKeyDropCollected(dun, kdIdx, sram);
          if (remainingOnly && got) return;
          var isPot = kd.kind === "pot";
          var isHere = liveDungeonId === dun.id && currentRoomId === (kd.off >> 1);
          var row = document.createElement("div");
          row.className = "alttpr-dun-row" + (got ? " opened" : "") + (isHere ? " link-here" : "");
          row.innerHTML =
            '<span class="alttpr-dun-row-left"><span>' + (isPot ? "🏺" : "⚔") + '</span><span>' + kd.name + '</span></span>' +
            '<span class="alttpr-dun-kind-tag ' + (isPot ? "pot" : "enemy") + '">' + (isPot ? (STR.keyDropPot || "Pot") : (STR.keyDropEnemy || "Enemy")) + '</span>' +
            '<span class="alttpr-dun-check">' + (got ? "✓" : "○") + '</span>';
          row.addEventListener("click", function () {
            var kk = dunKeyDropKey(dun.id, kdIdx);
            manualDunChecks[kk] = !isKeyDropCollected(dun, kdIdx, getSram());
            scheduleSave();
            renderAll();
          });
          kdRows.push(row);
        })(k);
      }
      if (kdRows.length) {
        var sub = document.createElement("div");
        sub.className = "alttpr-dun-subhead";
        sub.textContent = "🗝 " + (STR.dunKeyDrops || "Pot / Enemy Keys");
        list.appendChild(sub);
        for (var r = 0; r < kdRows.length; r++) list.appendChild(kdRows[r]);
      }
    }
    return list;
  }

  function renderDungeonPanel() {
    updateDungeonButton();
    if (!dunOpen || !dunBodyEl) return;
    var sram = getSram();
    var dun = getDungeonById(selectedDunId);
    var cnt = countDungeon(dun, sram);

    dunHeadingEl.textContent = "🏰 " + dun.name + (liveDungeonId === dun.id ? " · " + (STR.dunHere || "HERE") : "");

    dunTabsEl.innerHTML = "";
    for (var i = 0; i < DUNGEONS.length; i++) {
      (function (d) {
        var c = countDungeon(d, sram);
        var b = document.createElement("button");
        b.type = "button";
        b.className = "alttpr-dun-tab"
          + (d.id === selectedDunId ? " active" : "")
          + (c.remaining === 0 ? " cleared" : "")
          + (d.id === liveDungeonId ? " here" : "");
        b.innerHTML = (d.id === liveDungeonId ? '<span class="alttpr-dun-here-dot"></span>' : "")
          + d.id + " " + (c.remaining === 0 ? "✓" : c.remaining);
        b.addEventListener("click", function () {
          selectedDunId = d.id;
          renderDungeonPanel();
        });
        dunTabsEl.appendChild(b);
      })(DUNGEONS[i]);
    }

    var hasMap = hasBit(sram, dun.map);
    var hasCompass = hasBit(sram, dun.compass);
    var hasBigKey = hasBit(sram, dun.bigkey);
    var keyCount = sram && typeof sram[dun.smallkey] === "number" ? sram[dun.smallkey] : 0;
    var kdCnt = countKeyDrops(dun, sram);
    dunStatsEl.innerHTML =
      '<span class="alttpr-dun-badge ' + (hasMap ? "have" : "") + '">🗺 ' + (STR.dunMap || "Map") + '</span>' +
      '<span class="alttpr-dun-badge ' + (hasCompass ? "have" : "") + '">🧭 ' + (STR.dunCompass || "Compass") + '</span>' +
      '<span class="alttpr-dun-badge ' + (hasBigKey ? "have" : "") + '">🔑 ' + (STR.dunBigKey || "Big Key") + '</span>' +
      '<span class="alttpr-dun-badge ' + (keyCount > 0 ? "have" : "") + '">🗝 ' + (STR.dunKeys || "Keys") + ': ' + keyCount + '</span>' +
      (kdCnt.total > 0 ? '<span class="alttpr-dun-badge ' + (kdCnt.got === kdCnt.total ? "have" : "") + '" title="' + (STR.dunKeyDrops || "Pot/Enemy Keys") + '">🏺⚔ ' + kdCnt.got + '/' + kdCnt.total + '</span>' : '') +
      '<span class="alttpr-dun-badge count">' + cnt.opened + ' / ' + cnt.total + '</span>';

    if (dunViewBtn) {
      dunViewBtn.textContent = dunViewMode === "map" ? (STR.dunViewList || "📋 List") : (STR.dunViewMap || "🗺 Map");
    }
    if (dunFilterBtn) {
      dunFilterBtn.style.display = dunViewMode === "list" ? "" : "none";
    }

    dunBodyEl.innerHTML = "";
    dunBodyEl.appendChild(dunViewMode === "map" ? renderDungeonMap(dun, sram) : renderDungeonList(dun, sram));
    if (zoomDunId && zoomBackdrop && zoomBackdrop.classList.contains("open")) {
      renderRoomZoom();
    }
  }

  // ---------- High-Resolution Room Zoom Modal ----------
  function getAllRoomsFlat(dun) {
    var out = [];
    var floors = (dun && dun.floors) || [];
    for (var f = 0; f < floors.length; f++) {
      var rms = floors[f].rooms || [];
      for (var r = 0; r < rms.length; r++) {
        out.push({ room: rms[r], floorName: floors[f].name });
      }
    }
    return out;
  }

  function openRoomZoom(dunId, supertile) {
    var dun = getDungeonById(dunId);
    var flat = getAllRoomsFlat(dun);
    var idx = 0;
    for (var i = 0; i < flat.length; i++) {
      if (flat[i].room.st === supertile) { idx = i; break; }
    }
    zoomDunId = dun.id;
    zoomRoomIdx = idx;
    renderRoomZoom();
    if (zoomBackdrop) zoomBackdrop.classList.add("open");
  }

  function closeRoomZoom() {
    if (zoomBackdrop) zoomBackdrop.classList.remove("open");
    zoomDunId = null;
    zoomRoomIdx = -1;
  }

  function stepRoomZoom(delta) {
    if (!zoomDunId) return;
    var dun = getDungeonById(zoomDunId);
    var flat = getAllRoomsFlat(dun);
    if (!flat.length) return;
    zoomRoomIdx = (zoomRoomIdx + delta + flat.length) % flat.length;
    renderRoomZoom();
  }

  function renderRoomZoom() {
    if (!zoomDunId || !zoomStageEl) return;
    var dun = getDungeonById(zoomDunId);
    var flat = getAllRoomsFlat(dun);
    if (!flat.length) return;
    if (zoomRoomIdx < 0 || zoomRoomIdx >= flat.length) zoomRoomIdx = 0;

    var entry = flat[zoomRoomIdx];
    var rm = entry.room;
    var sram = getSram();
    var isHere = liveDungeonId === dun.id && currentRoomId === rm.st;
    var hex = "0x" + rm.st.toString(16).toUpperCase().padStart(2, "0");

    zoomTitleEl.textContent =
      dun.id + " · " + (rm.label || hex) + " (" + entry.floorName + ")"
      + (rm.dark ? " · " + (STR.roomDark || "🌑 Dark") : "")
      + (isHere ? " · 🧝 " + (STR.dunHere || "HERE") : "");

    var col = rm.st % 16;
    var row = Math.floor(rm.st / 16);
    var bx = ((col * 128.5 + 0.5) / 1928) * 100;
    var by = ((row * 128.5 + 0.5) / 1928) * 100;
    zoomStageEl.className = "alttpr-room-zoom-stage"
      + (rm.dark ? " is-dark-room" : "")
      + (isHere ? " link-here" : "");
    zoomStageEl.style.backgroundPosition = bx.toFixed(4) + "% " + by.toFixed(4) + "%";
    zoomStageEl.innerHTML = isHere ? '<span class="alttpr-room-link-pill">🧝 ' + (STR.dunHere || "HERE") + '</span>' : "";

    zoomChestsEl.innerHTML = "";
    for (var i = 0; i < dun.chests.length; i++) {
      if ((dun.chests[i].off >> 1) !== rm.st) continue;
      (function (cIdx) {
        var ch = dun.chests[cIdx];
        var opened = isDunChestOpened(dun, cIdx, sram);
        var locked = !opened && !isDunChestReachableLive(dun, cIdx, sram);
        var icon = opened ? "✓" : (locked ? "🔒" : (ch.tag === "boss" ? "👑" : (ch.tag === "big" ? "🔑" : (ch.tag === "special" ? "🔥" : "📦"))));
        var rowEl = document.createElement("div");
        rowEl.className = "alttpr-dun-row" + (opened ? " opened" : "");
        rowEl.innerHTML =
          '<span class="alttpr-dun-row-left"><span>' + icon + '</span><span>' + ch.name + '</span></span>' +
          '<span class="alttpr-dun-check">' + (opened ? "✓" : "○") + '</span>';
        rowEl.addEventListener("click", function () {
          var k = dunChestKey(dun.id, cIdx);
          manualDunChecks[k] = !isDunChestOpened(dun, cIdx, getSram());
          scheduleSave();
          renderAll();
        });
        zoomChestsEl.appendChild(rowEl);
      })(i);
    }
    var roomKds = dun.keyDrops || [];
    for (var ki = 0; ki < roomKds.length; ki++) {
      if ((roomKds[ki].off >> 1) !== rm.st) continue;
      (function (kdIdx) {
        var kd = roomKds[kdIdx];
        var got = isKeyDropCollected(dun, kdIdx, sram);
        var isPot = kd.kind === "pot";
        var rowEl = document.createElement("div");
        rowEl.className = "alttpr-dun-row" + (got ? " opened" : "");
        rowEl.innerHTML =
          '<span class="alttpr-dun-row-left"><span>' + (got ? "✓" : (isPot ? "🏺" : "⚔")) + '</span><span>' + kd.name + '</span></span>' +
          '<span class="alttpr-dun-kind-tag ' + (isPot ? "pot" : "enemy") + '">' + (isPot ? (STR.keyDropPot || "Pot") : (STR.keyDropEnemy || "Enemy")) + '</span>' +
          '<span class="alttpr-dun-check">' + (got ? "✓" : "○") + '</span>';
        rowEl.addEventListener("click", function () {
          var kk = dunKeyDropKey(dun.id, kdIdx);
          manualDunChecks[kk] = !isKeyDropCollected(dun, kdIdx, getSram());
          scheduleSave();
          renderAll();
        });
        zoomChestsEl.appendChild(rowEl);
      })(ki);
    }
  }

  // ---------- Map Item Tag Icons (e.g. Blue Cane on Lumberjack) + Touch Picker ----------
  function renderTagOverlay(el, content, isOpened) {
    if (!el) return;
    var show = !isOpened && Boolean(content && content.trim());
    var sig = show ? content.trim() : "";
    el.dataset.alttprHasTag = show ? "1" : "0";
    if (el.dataset.alttprTagSig === sig) return;
    el.dataset.alttprTagSig = sig;

    var old = el.querySelector(".alttpr-map-tag-wrap");
    if (old) old.remove();
    if (!show) return;

    var parts = sig.split(",");
    var icons = [];
    for (var i = 0; i < parts.length; i++) {
      var src = iconForName(parts[i]);
      if (src) icons.push({ src: src, name: parts[i].trim() });
    }
    if (!icons.length) return;

    var wrap = document.createElement("span");
    wrap.className = "alttpr-map-tag-wrap" + (icons.length > 1 ? " multi" : "");
    var maxIcons = Math.min(icons.length, 3);
    for (var j = 0; j < maxIcons; j++) {
      var img = document.createElement("img");
      img.src = icons[j].src;
      img.alt = icons[j].name;
      wrap.appendChild(img);
    }
    el.appendChild(wrap);
  }

  function syncTaggedMapIcons() {
    if (window.spoilerLoaded) return;
    if (Array.isArray(window.chests)) {
      for (var i = 0; i < window.chests.length; i++) {
        var c = window.chests[i];
        if (!c) continue;
        var el = document.getElementById("locationMap" + i);
        if (el) renderTagOverlay(el, c.content || "", Boolean(c.is_opened));
      }
    }
    if (Array.isArray(window.dungeons)) {
      for (var d = 0; d < window.dungeons.length; d++) {
        var dg = window.dungeons[d];
        if (!dg) continue;
        var del = document.getElementById("dungeon" + d);
        if (del) renderTagOverlay(del, dg.content || "", Boolean(dg.is_beaten && window.items && window.items["chest" + d] === 0));
      }
    }
  }

  function findTargetFromElement(node) {
    var cur = node;
    while (cur && cur !== document.body) {
      if (cur.id) {
        var mLoc = /^locationMap(\d+)$/.exec(cur.id);
        if (mLoc) return { kind: "chest", index: parseInt(mLoc[1], 10) };
        var mDun = /^dungeon(\d+)$/.exec(cur.id);
        if (mDun) return { kind: "dungeon", index: parseInt(mDun[1], 10) };
      }
      cur = cur.parentElement;
    }
    return null;
  }

  function findNearestMapTarget(clientX, clientY, maxDist) {
    var best = null;
    var bestDist = maxDist;
    var nodes = document.querySelectorAll('[id^="locationMap"], [id^="dungeon"]');
    for (var i = 0; i < nodes.length; i++) {
      var el = nodes[i];
      if (!el.offsetParent || el.classList.contains("opened")) continue;
      var r = el.getBoundingClientRect();
      if (r.width === 0 || r.height === 0) continue;
      var dist = Math.hypot(clientX - (r.left + r.width / 2), clientY - (r.top + r.height / 2));
      if (dist < bestDist) {
        var t = findTargetFromElement(el);
        if (t) { bestDist = dist; best = t; }
      }
    }
    return best;
  }

  function getTargetObj(target) {
    if (!target) return null;
    if (target.kind === "chest" && Array.isArray(window.chests)) return window.chests[target.index] || null;
    if (target.kind === "dungeon" && Array.isArray(window.dungeons)) return window.dungeons[target.index] || null;
    return null;
  }

  function renderTagPicker() {
    var obj = getTargetObj(activeTagTarget);
    if (!obj) return;
    var existing = (obj.content || "").split(",").map(function (s) { return s.trim(); }).filter(Boolean);
    tagTitleEl.textContent = "📍 " + cleanCaption(obj.caption || ("#" + activeTagTarget.index)) + (existing.length ? " (" + existing.join(", ") + ")" : "");

    tagSpotsEl.innerHTML = "";
    if (Array.isArray(window.chests)) {
      for (var s = 0; s < QUICK_SPOT_KEYWORDS.length; s++) {
        var kw = QUICK_SPOT_KEYWORDS[s];
        var foundIdx = -1;
        for (var ci = 0; ci < window.chests.length; ci++) {
          var cc = window.chests[ci];
          if (cc && !cc.is_opened && String(cc.caption || "").toLowerCase().indexOf(kw.match) !== -1) {
            foundIdx = ci;
            break;
          }
        }
        if (foundIdx >= 0) {
          (function (idx, lbl) {
            var b = document.createElement("button");
            b.type = "button";
            b.className = "alttpr-spot-chip" + (activeTagTarget.kind === "chest" && activeTagTarget.index === idx ? " active" : "");
            b.textContent = lbl;
            b.addEventListener("click", function () {
              activeTagTarget = { kind: "chest", index: idx };
              renderTagPicker();
            });
            tagSpotsEl.appendChild(b);
          })(foundIdx, kw.label);
        }
      }
    }

    tagGridEl.innerHTML = "";
    for (var i = 0; i < PICKER_ITEMS.length; i++) {
      (function (itemName) {
        var b = document.createElement("button");
        b.type = "button";
        var isSet = existing.indexOf(itemName) !== -1;
        b.className = "alttpr-pick-btn" + (isSet ? " active" : "");
        b.title = itemName;
        var img = document.createElement("img");
        img.src = iconForName(itemName);
        img.alt = itemName;
        b.appendChild(img);
        b.addEventListener("click", function () {
          var curObj = getTargetObj(activeTagTarget);
          if (!curObj) return;
          var list = (curObj.content || "").split(",").map(function (s) { return s.trim(); }).filter(Boolean);
          var pos = list.indexOf(itemName);
          if (pos >= 0) list.splice(pos, 1);
          else list.push(itemName);
          curObj.content = list.join(", ");
          syncTaggedMapIcons();
          scheduleSave();
          closeTagPicker();
        });
        tagGridEl.appendChild(b);
      })(PICKER_ITEMS[i]);
    }
  }

  function openTagPicker(target) {
    activeTagTarget = target;
    if (!getTargetObj(activeTagTarget)) return;
    renderTagPicker();
    if (tagBackdrop) tagBackdrop.classList.add("open");
  }

  function closeTagPicker() {
    if (tagBackdrop) tagBackdrop.classList.remove("open");
    activeTagTarget = null;
  }

  // ---------- Persistent State Snapshot / Restore (Backend + localStorage) ----------
  function captureState() {
    var it = {};
    if (window.items) {
      var keys = Object.keys(window.items);
      for (var i = 0; i < keys.length; i++) {
        var k = keys[i];
        var v = window.items[k];
        if (typeof v === "boolean" || typeof v === "number" || typeof v === "string") {
          it[k] = v;
        }
      }
    }
    var chestOpened = [];
    var chestTags = {};
    if (Array.isArray(window.chests)) {
      for (var c = 0; c < window.chests.length; c++) {
        var co = window.chests[c];
        if (!co) continue;
        if (co.is_opened) chestOpened.push(c);
        if (co.content && co.content.trim()) chestTags[c] = co.content.trim();
      }
    }
    var dunBeaten = [];
    var dunTags = {};
    if (Array.isArray(window.dungeons)) {
      for (var d = 0; d < window.dungeons.length; d++) {
        var dg = window.dungeons[d];
        if (!dg) continue;
        if (dg.is_beaten) dunBeaten.push(d);
        if (dg.content && dg.content.trim()) dunTags[d] = dg.content.trim();
      }
    }
    return {
      v: 1,
      items: it,
      chestOpened: chestOpened,
      chestTags: chestTags,
      dunBeaten: dunBeaten,
      dunTags: dunTags,
      prizes: Array.isArray(window.prizes) ? window.prizes.slice() : [],
      enemizer: Array.isArray(window.enemizer) ? window.enemizer.slice() : [],
      medallions: Array.isArray(window.medallions) ? window.medallions.slice() : [0, 0],
      opentowercount: window.flags ? window.flags.opentowercount : "7",
      ganonvulncount: window.flags ? window.flags.ganonvulncount : "7",
      manualDunChecks: manualDunChecks,
      prefs: {
        emoMode: emoMode,
        hideRed: hideRed,
        dunViewMode: dunViewMode,
        autoFollow: autoFollow,
      },
    };
  }

  function applyState(st, mergeOnlyManual) {
    if (!st || typeof st !== "object") return;
    if (st.prefs) {
      if (typeof st.prefs.emoMode === "boolean") emoMode = st.prefs.emoMode;
      if (typeof st.prefs.hideRed === "boolean") hideRed = st.prefs.hideRed;
      if (st.prefs.dunViewMode === "map" || st.prefs.dunViewMode === "list") dunViewMode = st.prefs.dunViewMode;
      if (typeof st.prefs.autoFollow === "boolean") autoFollow = st.prefs.autoFollow;
    }
    if (st.manualDunChecks && typeof st.manualDunChecks === "object") {
      var mk = Object.keys(st.manualDunChecks);
      for (var mi = 0; mi < mk.length; mi++) {
        manualDunChecks[mk[mi]] = st.manualDunChecks[mk[mi]];
      }
    }
    // Only restore raw items if live SNI SRAM hasn't already populated them
    if (!mergeOnlyManual && !getSram() && st.items && window.items) {
      var keys = Object.keys(st.items);
      for (var i = 0; i < keys.length; i++) {
        var k = keys[i];
        if (k in window.items && typeof window.items[k] !== "function") {
          window.items[k] = st.items[k];
        }
      }
    }
    if (Array.isArray(window.chests)) {
      var openedSet = {};
      if (Array.isArray(st.chestOpened)) {
        for (var o = 0; o < st.chestOpened.length; o++) openedSet[st.chestOpened[o]] = true;
      }
      for (var c = 0; c < window.chests.length; c++) {
        if (!window.chests[c]) continue;
        if (openedSet[c]) window.chests[c].is_opened = true;
        if (st.chestTags && st.chestTags[c]) window.chests[c].content = st.chestTags[c];
      }
    }
    if (Array.isArray(window.dungeons)) {
      var beatSet = {};
      if (Array.isArray(st.dunBeaten)) {
        for (var b = 0; b < st.dunBeaten.length; b++) beatSet[st.dunBeaten[b]] = true;
      }
      for (var d = 0; d < window.dungeons.length; d++) {
        if (!window.dungeons[d]) continue;
        if (beatSet[d]) window.dungeons[d].is_beaten = true;
        if (st.dunTags && st.dunTags[d]) window.dungeons[d].content = st.dunTags[d];
      }
    }
    if (Array.isArray(st.prizes) && Array.isArray(window.prizes)) {
      for (var p = 0; p < st.prizes.length; p++) {
        if (st.prizes[p]) {
          window.prizes[p] = st.prizes[p];
          var dp = document.getElementById("dungeonPrize" + p);
          if (dp) dp.className = "prize-" + st.prizes[p];
        }
      }
    }
    if (Array.isArray(st.enemizer) && Array.isArray(window.enemizer)) {
      for (var e = 0; e < st.enemizer.length; e++) {
        if (st.enemizer[e]) {
          window.enemizer[e] = st.enemizer[e];
          var de = document.getElementById("dungeonEnemy" + e);
          if (de) de.className = "enemizer-" + st.enemizer[e];
        }
      }
    }
    if (Array.isArray(st.medallions) && Array.isArray(window.medallions)) {
      for (var m = 0; m < st.medallions.length; m++) {
        if (st.medallions[m]) window.medallions[m] = st.medallions[m];
      }
    }
    if (window.flags) {
      if (st.opentowercount !== undefined && st.opentowercount !== "") window.flags.opentowercount = st.opentowercount;
      if (st.ganonvulncount !== undefined && st.ganonvulncount !== "") window.flags.ganonvulncount = st.ganonvulncount;
    }
    applyBodyModes();
    refreshDunkaLogic();
    syncTaggedMapIcons();
    renderAll();
  }

  function setSaveBadge(saving) {
    if (!savePill) return;
    savePill.classList.toggle("saving", Boolean(saving));
    savePill.textContent = saving ? (STR.saving || "💾 Saving...") : (STR.saved || "💾 Saved");
    savePill.title = "Slot: " + activeStateKey;
  }

  function putStateToServer(key, snap, keepalive) {
    return fetch("/api/tracker/state?key=" + encodeURIComponent(key), {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ state: snap }),
      keepalive: Boolean(keepalive),
    });
  }

  function performSave(forceKeepalive) {
    if (!stateLoaded) return;
    var snap = captureState();
    var serialized = JSON.stringify(snap);
    if (!forceKeepalive && serialized === lastSavedSig) return;
    lastSavedSig = serialized;
    setSaveBadge(true);
    try {
      window.localStorage.setItem("alttpr_deck_state_" + activeStateKey, serialized);
      if (seedKey !== activeStateKey) {
        window.localStorage.setItem("alttpr_deck_state_" + seedKey, serialized);
      }
    } catch (e) {}
    var reqs = [putStateToServer(activeStateKey, snap, forceKeepalive)];
    if (seedKey !== activeStateKey) {
      reqs.push(putStateToServer(seedKey, snap, forceKeepalive));
    }
    Promise.all(reqs)
      .then(function () { setSaveBadge(false); })
      .catch(function () { setSaveBadge(false); });
  }

  function scheduleSave() {
    if (!stateLoaded) return;
    try {
      var snap = captureState();
      var serialized = JSON.stringify(snap);
      window.localStorage.setItem("alttpr_deck_state_" + activeStateKey, serialized);
      if (seedKey !== activeStateKey) {
        window.localStorage.setItem("alttpr_deck_state_" + seedKey, serialized);
      }
    } catch (e) {}
    clearTimeout(saveTimer);
    saveTimer = setTimeout(function () { performSave(false); }, 350);
  }

  function bindRomStateKey(romKey) {
    if (!romKey || romKey === romIdBound) return;
    romIdBound = romKey;
    activeStateKey = romKey;
    setSaveBadge(false);
    var localRomRaw = null;
    try {
      localRomRaw = window.localStorage.getItem("alttpr_deck_state_" + romKey);
    } catch (e) {}

    fetch("/api/tracker/state?key=" + encodeURIComponent(romKey))
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (data) {
        if (data && data.state) {
          applyState(data.state, true);
          lastSavedSig = JSON.stringify(captureState());
        } else if (localRomRaw) {
          try {
            applyState(JSON.parse(localRomRaw), true);
            lastSavedSig = JSON.stringify(captureState());
          } catch (e) {}
        } else {
          // First time seeing this ROM key: persist current state under romKey immediately
          lastSavedSig = "";
          performSave(false);
        }
        setSaveBadge(false);
      })
      .catch(function () {
        if (localRomRaw) {
          try { applyState(JSON.parse(localRomRaw), true); } catch (e) {}
        }
      });
  }

  function restorePersistedState() {
    var localRaw = null;
    try {
      localRaw = window.localStorage.getItem("alttpr_deck_state_" + activeStateKey);
    } catch (e) {}

    fetch("/api/tracker/state?key=" + encodeURIComponent(activeStateKey))
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (data) {
        if (data && data.state) {
          applyState(data.state, false);
        } else if (localRaw) {
          try { applyState(JSON.parse(localRaw), false); } catch (e) {}
        }
        stateLoaded = true;
        lastSavedSig = JSON.stringify(captureState());
        setSaveBadge(false);
        // Bind to backend's active seed ID over HTTP (safe, never reads SNES ROM over RetroArch UDP)
        if (activeStateKey === "default") {
          fetch("/api/tracker/info")
            .then(function (r) { return r.ok ? r.json() : null; })
            .then(function (info) {
              var s = info && info.active_seed;
              var raw = s && (s.hash || s.id || s.filename);
              if (raw) {
                var k = String(raw).replace(/[^a-zA-Z0-9_.-]+/g, "_").slice(0, 64);
                if (k && k !== "default") bindRomStateKey(k);
              }
            })
            .catch(function () {});
        }
      })
      .catch(function () {
        if (localRaw) {
          try { applyState(JSON.parse(localRaw), false); } catch (e) {}
        }
        stateLoaded = true;
        lastSavedSig = JSON.stringify(captureState());
        setSaveBadge(false);
      });
  }

  function resetPersistedState() {
    if (!window.confirm(STR.resetConfirm || "Reset all tracker progress for this seed?")) return;
    stateLoaded = false;
    try {
      window.localStorage.removeItem("alttpr_deck_state_" + activeStateKey);
      window.localStorage.removeItem("alttpr_deck_state_" + seedKey);
    } catch (e) {}
    var dels = [fetch("/api/tracker/state?key=" + encodeURIComponent(activeStateKey), { method: "DELETE" })];
    if (seedKey !== activeStateKey) {
      dels.push(fetch("/api/tracker/state?key=" + encodeURIComponent(seedKey), { method: "DELETE" }));
    }
    Promise.all(dels).finally(function () { window.location.reload(); });
  }

  // ---------- Mode Helpers & Global Render ----------
  function applyBodyModes() {
    document.body.classList.toggle("alttpr-emo-mode", emoMode);
    document.body.classList.toggle("alttpr-hide-red", hideRed);
    var mapEl = document.getElementById("map");
    if (mapEl && emoMode) {
      mapEl.style.left = "";
      mapEl.style.top = "";
      mapEl.style.width = "";
      mapEl.style.position = "";
    }
    var ml = document.getElementById("map_light");
    var md = document.getElementById("map_dark");
    if (emoMode) {
      if (ml) ml.style.marginLeft = "";
      if (md) md.style.marginLeft = "";
    }
    var ov = document.getElementById("trackingoverlay");
    if (ov && emoMode) {
      ov.style.pointerEvents = "auto";
    }
    if (redBtn) {
      redBtn.textContent = hideRed ? (STR.redShow || "👁 Show red") : (STR.redHide || "👁 Hide red");
      redBtn.classList.toggle("active", !hideRed);
    }
    if (viewBtn) {
      viewBtn.textContent = emoMode ? (STR.layoutEmo || "🎨 Classic") : (STR.layoutClassic || "🎨 EmoView");
    }
    if (tagBtn) {
      tagBtn.classList.toggle("active", tagMode);
      tagBtn.textContent = tagMode ? (STR.tagOn || "📌 Tagging: ON") : (STR.tagOff || "📌 Tag item");
    }
    if (dunFollowBtn) {
      dunFollowBtn.classList.toggle("active", autoFollow);
    }
  }

  function syncSniStatusText() {
    var src = document.getElementById("autotrackingstatus");
    var dst = document.getElementById("emo-sni-live");
    if (src && dst) {
      dst.textContent = src.textContent || "";
    }
  }

  function renderAll() {
    ensureLogicBombsEnabled();
    applyBodyModes();
    applyEmoMapDungeonColors();
    applyBombNeedHighlights();
    syncTaggedMapIcons();
    if (emoMode) {
      renderItemsGrid();
      renderLwDungeons();
      renderDwStripAndStatus();
      syncSniStatusText();
    }
    renderDungeonPanel();
  }

  // ---------- Keep-Awake Widget ----------
  function initKeepAwake() {
    if (!awakeBtn || !awakeVid) return;
    var enabled = false;
    var wakeLock = null;

    function updateUI() {
      awakeBtn.classList.toggle("active", enabled);
      awakeBtn.textContent = enabled ? (STR.awakeOn || "☀ Screen awake") : (STR.awakeOff || "☀ Keep screen on");
    }

    async function acquire() {
      var ok = false;
      if ("wakeLock" in navigator && navigator.wakeLock && navigator.wakeLock.request) {
        try {
          wakeLock = await navigator.wakeLock.request("screen");
          wakeLock.addEventListener("release", function () { wakeLock = null; });
          ok = true;
        } catch (e) {}
      }
      if (!ok) {
        try {
          awakeVid.muted = false;
          awakeVid.volume = 0.01;
          await awakeVid.play();
          ok = true;
        } catch (e) {
          try {
            awakeVid.muted = true;
            await awakeVid.play();
            ok = true;
          } catch (e2) {}
        }
      }
      enabled = ok;
      updateUI();
    }

    async function release() {
      enabled = false;
      if (wakeLock) {
        try { await wakeLock.release(); } catch (e) {}
        wakeLock = null;
      }
      try { awakeVid.pause(); } catch (e) {}
      updateUI();
    }

    awakeBtn.addEventListener("click", function (ev) {
      ev.stopPropagation();
      if (enabled) release(); else acquire();
    });
    document.addEventListener("visibilitychange", function () {
      if (enabled && document.visibilityState === "visible") acquire();
    });
    if ("wakeLock" in navigator && navigator.wakeLock && window.isSecureContext) {
      acquire();
    } else {
      updateUI();
    }
  }

  // ---------- Hook Dunka Functions + Map Clicks / Touch ----------
  function wrapDunkaFn(name) {
    var orig = window[name];
    if (typeof orig !== "function" || orig._alttprWrapped) return;
    var wrapped = function () {
      var res = orig.apply(this, arguments);
      renderAll();
      scheduleSave();
      return res;
    };
    wrapped._alttprWrapped = true;
    window[name] = wrapped;
  }

  function installHooks() {
    var names = [
      "toggle", "toggle_bomb_floor", "rightClickLocation", "rightClickDungeon",
      "toggle_chest", "toggle_dungeon", "toggle_enemy", "toggle_medallion",
      "toggle_boss", "setCrystalGoal", "setGanonGoal",
    ];
    for (var i = 0; i < names.length; i++) wrapDunkaFn(names[i]);
  }

  function bindGlobalEvents() {
    window.__alttprOnRomId = function (romKey) {
      if (stateLoaded) {
        bindRomStateKey(romKey);
      }
    };

    window.addEventListener("pagehide", function () {
      if (stateLoaded) performSave(true);
    });
    window.addEventListener("beforeunload", function () {
      if (stateLoaded) performSave(true);
    });
    document.addEventListener("visibilitychange", function () {
      if (document.visibilityState === "hidden" && stateLoaded) {
        performSave(true);
      }
    });

    // Live SNI callback from patched autot.js
    window.__alttprOnSramUpdate = function (sramData, dungeonByte, roomWord) {
      var detected = findDungeonByByte(dungeonByte);
      var changed = detected !== liveDungeonId;
      liveDungeonId = detected;
      if (typeof roomWord === "number") currentRoomId = roomWord;
      if (autoFollow && detected && changed) {
        selectedDunId = detected;
      }
      renderAll();
      scheduleSave();
    };

    // Click handler on map: Tag Mode OR clicking a dungeon square opens Visual Interior Map!
    document.addEventListener("click", function (ev) {
      if (suppressNextClick) {
        suppressNextClick = false;
        ev.preventDefault();
        ev.stopPropagation();
        return;
      }
      var mapEl = document.getElementById("map");
      if (!mapEl || !mapEl.contains(ev.target)) return;

      if (tagMode) {
        var t = findTargetFromElement(ev.target) || findNearestMapTarget(ev.clientX, ev.clientY, 26);
        if (t) {
          ev.preventDefault();
          ev.stopPropagation();
          openTagPicker(t);
        }
        return;
      }

      // Clicking a dungeon square directly opens its Visual Dungeon Interior Map!
      var direct = findTargetFromElement(ev.target);
      if (direct && direct.kind === "dungeon") {
        var dm = getDungeonByDunkaIdx(direct.index);
        if (dm) {
          ev.preventDefault();
          ev.stopPropagation();
          openDungeonPanel(dm.id);
        }
      }
    }, true);

    // Touch long-press (~420ms) opens the item tagger on mobile without accidental chest clicks
    document.addEventListener("touchstart", function (ev) {
      if (!ev.touches || ev.touches.length !== 1) return;
      var mapEl = document.getElementById("map");
      if (!mapEl || !mapEl.contains(ev.target)) return;
      var touch = ev.touches[0];
      touchStartX = touch.clientX;
      touchStartY = touch.clientY;
      var target = findTargetFromElement(ev.target) || findNearestMapTarget(touch.clientX, touch.clientY, 22);
      if (!target) return;
      clearTimeout(longPressTimer);
      longPressTimer = setTimeout(function () {
        longPressTimer = null;
        suppressNextClick = true;
        if (navigator.vibrate) try { navigator.vibrate(25); } catch (e) {}
        openTagPicker(target);
      }, 420);
    }, { passive: true });

    document.addEventListener("touchmove", function (ev) {
      if (!longPressTimer || !ev.touches || !ev.touches.length) return;
      var t = ev.touches[0];
      if (Math.hypot(t.clientX - touchStartX, t.clientY - touchStartY) > 12) {
        clearTimeout(longPressTimer);
        longPressTimer = null;
      }
    }, { passive: true });

    document.addEventListener("touchend", function () {
      if (longPressTimer) {
        clearTimeout(longPressTimer);
        longPressTimer = null;
      }
    }, { passive: true });
  }

  // ---------- Bootstrap ----------
  function init() {
    dunBtn = document.getElementById("alttpr-dun-btn");
    tagBtn = document.getElementById("alttpr-tag-mode-btn");
    redBtn = document.getElementById("alttpr-red-btn");
    viewBtn = document.getElementById("alttpr-view-btn");
    savePill = document.getElementById("alttpr-save-pill");
    resetBtn = document.getElementById("alttpr-reset-btn");
    awakeBtn = document.getElementById("alttpr-awake-btn");
    awakeVid = document.getElementById("alttpr-awake-video");

    dunBackdrop = document.getElementById("alttpr-dun-backdrop");
    dunCloseBtn = document.getElementById("alttpr-dun-close");
    dunHeadingEl = document.getElementById("alttpr-dun-heading");
    dunTabsEl = document.getElementById("alttpr-dun-tabs");
    dunFollowBtn = document.getElementById("alttpr-dun-follow");
    dunViewBtn = document.getElementById("alttpr-dun-view");
    dunFilterBtn = document.getElementById("alttpr-dun-filter");
    dunStatsEl = document.getElementById("alttpr-dun-stats");
    dunBodyEl = document.getElementById("alttpr-dun-body");

    tagBackdrop = document.getElementById("alttpr-tag-backdrop");
    tagTitleEl = document.getElementById("alttpr-tag-title");
    tagSpotsEl = document.getElementById("alttpr-quick-spots");
    tagGridEl = document.getElementById("alttpr-item-grid");
    tagClearBtn = document.getElementById("alttpr-tag-clear");
    tagCloseBtn = document.getElementById("alttpr-tag-close");

    bossBackdrop = document.getElementById("alttpr-boss-backdrop");
    bossTitleEl = document.getElementById("alttpr-boss-title");
    bossGridEl = document.getElementById("alttpr-boss-grid");
    bossDefeatBtn = document.getElementById("alttpr-boss-defeat");
    bossCloseBtn = document.getElementById("alttpr-boss-close");

    zoomBackdrop = document.getElementById("alttpr-room-zoom-backdrop");
    zoomTitleEl = document.getElementById("alttpr-room-zoom-title");
    zoomStageEl = document.getElementById("alttpr-room-zoom-stage");
    zoomChestsEl = document.getElementById("alttpr-room-zoom-chests");
    zoomPrevBtn = document.getElementById("alttpr-room-zoom-prev");
    zoomNextBtn = document.getElementById("alttpr-room-zoom-next");
    zoomCloseBtn = document.getElementById("alttpr-room-zoom-close");
    zoomDoneBtn = document.getElementById("alttpr-room-zoom-done");

    buildHudSkeleton();
    initKeepAwake();
    bindGlobalEvents();

    if (dunBtn) {
      dunBtn.addEventListener("click", function (ev) {
        ev.stopPropagation();
        if (dunOpen) closeDungeonPanel(); else openDungeonPanel();
      });
    }
    if (dunCloseBtn) dunCloseBtn.addEventListener("click", closeDungeonPanel);
    if (dunBackdrop) {
      dunBackdrop.addEventListener("click", function (ev) {
        if (ev.target === dunBackdrop) closeDungeonPanel();
      });
    }
    if (dunFollowBtn) {
      dunFollowBtn.addEventListener("click", function () {
        autoFollow = !autoFollow;
        if (autoFollow && liveDungeonId) selectedDunId = liveDungeonId;
        scheduleSave();
        renderAll();
      });
    }
    if (dunViewBtn) {
      dunViewBtn.addEventListener("click", function () {
        dunViewMode = dunViewMode === "map" ? "list" : "map";
        scheduleSave();
        renderDungeonPanel();
      });
    }
    if (dunFilterBtn) {
      dunFilterBtn.addEventListener("click", function () {
        remainingOnly = !remainingOnly;
        dunFilterBtn.classList.toggle("active", remainingOnly);
        dunFilterBtn.textContent = remainingOnly ? (STR.dunAll || "Show all") : (STR.dunRemaining || "Remaining only");
        renderDungeonPanel();
      });
    }

    if (tagBtn) {
      tagBtn.addEventListener("click", function (ev) {
        ev.stopPropagation();
        tagMode = !tagMode;
        applyBodyModes();
      });
    }
    if (redBtn) {
      redBtn.addEventListener("click", function (ev) {
        ev.stopPropagation();
        hideRed = !hideRed;
        scheduleSave();
        applyBodyModes();
      });
    }
    if (viewBtn) {
      viewBtn.addEventListener("click", function (ev) {
        ev.stopPropagation();
        emoMode = !emoMode;
        if (!emoMode && typeof window.updateLayout === "function") {
          try { window.updateLayout(); } catch (e) {}
        }
        scheduleSave();
        renderAll();
      });
    }
    if (resetBtn) {
      resetBtn.addEventListener("click", function (ev) {
        ev.stopPropagation();
        resetPersistedState();
      });
    }

    if (tagClearBtn) {
      tagClearBtn.addEventListener("click", function () {
        var obj = getTargetObj(activeTagTarget);
        if (obj) {
          obj.content = "";
          syncTaggedMapIcons();
          scheduleSave();
        }
        closeTagPicker();
      });
    }
    if (tagCloseBtn) tagCloseBtn.addEventListener("click", closeTagPicker);
    if (tagBackdrop) {
      tagBackdrop.addEventListener("click", function (ev) {
        if (ev.target === tagBackdrop) closeTagPicker();
      });
    }

    if (bossDefeatBtn) {
      bossDefeatBtn.addEventListener("click", function () {
        if (activeBossDungeonIdx >= 0 && typeof window.toggle === "function") {
          window.toggle("boss" + activeBossDungeonIdx);
          scheduleSave();
          renderAll();
          renderBossModal();
        }
      });
    }
    if (bossCloseBtn) bossCloseBtn.addEventListener("click", closeBossModal);
    if (bossBackdrop) {
      bossBackdrop.addEventListener("click", function (ev) {
        if (ev.target === bossBackdrop) closeBossModal();
      });
    }

    if (zoomCloseBtn) zoomCloseBtn.addEventListener("click", closeRoomZoom);
    if (zoomDoneBtn) zoomDoneBtn.addEventListener("click", closeRoomZoom);
    if (zoomPrevBtn) zoomPrevBtn.addEventListener("click", function () { stepRoomZoom(-1); });
    if (zoomNextBtn) zoomNextBtn.addEventListener("click", function () { stepRoomZoom(1); });
    if (zoomBackdrop) {
      zoomBackdrop.addEventListener("click", function (ev) {
        if (ev.target === zoomBackdrop) closeRoomZoom();
      });
    }
    document.addEventListener("keydown", function (ev) {
      if (!zoomBackdrop || !zoomBackdrop.classList.contains("open")) return;
      if (ev.key === "Escape") closeRoomZoom();
      else if (ev.key === "ArrowLeft") stepRoomZoom(-1);
      else if (ev.key === "ArrowRight") stepRoomZoom(1);
    });

    installHooks();
    applyBodyModes();

    // Wait briefly for Dunka's start() to finish initializing items/chests/dungeons, then restore state
    setTimeout(function () {
      installHooks();
      restorePersistedState();
      renderAll();
    }, 250);

    setInterval(function () {
      installHooks();
      if (typeof window.__alttprDungeonByte === "number") {
        var det = findDungeonByByte(window.__alttprDungeonByte);
        if (det !== liveDungeonId) {
          liveDungeonId = det;
          if (autoFollow && det) selectedDunId = det;
        }
      }
      if (typeof window.__alttprCurrentRoom === "number") {
        currentRoomId = window.__alttprCurrentRoom;
      }
      renderAll();
      if (stateLoaded) performSave();
    }, 700);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
