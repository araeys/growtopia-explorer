// Growtopia Explorer by Raey (@araeys)
let isDataReady = false;
let allItems = [];
let itemsById = new Map();
let filteredItems = [];
let allSheets = [];
let allAudio = [];
let wearableManifest = { meta: {}, items: [] };
let wearableById = new Map();
let wearablesBySlot = window.GTWearableCatalog.groupWearablesBySlot([]);
let wearableAnimMap = {};
let avatarAnimTimer = null;
let avatarPositionState = window.AvatarPositioning.load(window.localStorage);
let wearableSequenceState = window.GTWearableSequence.loadState(
  window.localStorage
);

let activeTab = "items";
let activeCategory = "ALL";
let activeAudioCategory = "ALL";
let currentPage = 1;
const itemsPerPage = 80;
let searchQuery = "";
let sheetSearchQuery = "";
let audioSearchQuery = "";
let currentSort = "id-desc";


// Image & Audio Caches
const textureImageCache = {};
const textureImagePromises = {};
const avatarTextureFailures = new Set();
const avatarSequenceFailures = new Set();

// Item Animation State
let activeModalItem = null;
let currentFrameIndex = 0;
let totalFrames = 1;
let animTimer = null;
const FRAME_DELAY_MS = 150;

// Raw Tilesheet Zoom & Sequence State
const SHEET_ZOOMS = [0.1, 0.25, 0.5, 0.75, 1, 1.5, 2, 3, 4, 6, 8, 12, 16];
const MAX_SHEET_FRAMES = 256;
let currentSheetZoom = 1;
let activeModalSheet = null;
let activeSheetImage = null;
let seqFrameIndex = 0;
let seqTotalFrames = 1;
let seqFrameSize = 64;
let seqAnimTimer = null;

let sceneAvatarCanvas = null;

// GT Set Planner Avatar Engine State
const plannerState = {
  skinTone: "White",
  skinColorHex: "#f0f0f0",
  expression: 0,
  isNakedBody: false,
  setName: "",
  equipped: {
    Back: null,
    Artifact: null,
    Feet: null,
    Pants: null,
    Shirt: null,
    Chest: null,
    Face: null,
    Hair: null,
    Hat: null,
    Hand: null
  }
};

const avatarInventoryState = {
  query: "",
  slot: "All",
  animatedOnly: false,
  newGroup: null,
  visibleLimit: 0,
  activeTarget: null,
  inspectorTab: "item",
  workspaceTab: "wearables",
  setMenuOpen: false
};
let avatarInventoryObserver = null;

/* Slots in the order the planner shows them, each with the well-known item
   that stands in as its icon. */
const SLOT_ICON_ITEMS = {
  Hat: 46,
  Hair: 10084,
  Face: 7926,
  Shirt: 14974,
  Chest: 2570,
  Hand: 7956,
  Back: 362,
  Pants: 48,
  Feet: 40,
  Artifact: 7166
};

/* What the "New items" menu lists: everything drawn from the game's own wear
   recipes, and the Ancestrals. */
const NEW_ITEM_GROUPS = [
  { key: "all", label: "All new", accept: () => true },
  {
    key: "ancestral",
    label: "Ancestral",
    accept: item => item.name.startsWith("Ancestral ")
  },
  {
    key: "moving",
    label: "Moving",
    accept: (item, recipe) => recipe.frames > 1
  },
  {
    key: "punch",
    label: "Own punch",
    accept: (item, recipe) => Boolean(recipe.punch)
  },
  { key: "mount", label: "Mounts", accept: (item, recipe) => recipe.mount }
];

const AVATAR_BASE_TEXTURE_PATHS = {
  body: "character_base_assets/gtsetplanner/player_idle_body.png",
  head: "tilesheets/player_head.png",
  expression: "character_base_assets/gtsetplanner/player_eyes.png",
  frontLeftHand:
    "character_base_assets/gtsetplanner/player_front_left_hand.png",
  bodyNaked: "Base Set GT/Body Naked.png",
  bodyDefault: "Base Set GT/Body.png",
  bolaMata: "Base Set GT/Bola Mata.png",
  headBolong: "Base Set GT/Head Bolong.png",
  headUtuh: "Base Set GT/Head utuh.png",
  kakiKanan: "Base Set GT/Kaki Kanan.png",
  kakiKiri: "Base Set GT/Kaki Kiri.png",
  mulut: "Base Set GT/Mulut.png",
  pupil: "Base Set GT/Pupil.png",
  tanganKanan: "Base Set GT/Tangan Kanan.png",
  tanganKiri: "Base Set GT/Tangan Kiri.png",
  tutupMata: "Base Set GT/Tutup Mata.png",
  sleeve: "tilesheets/player_sleeve.png",
  fist: "tilesheets/player_puncharm.png"
};
const AVATAR_LOGICAL_SIZE = 96;
const AVATAR_SCALE = 4;
const SEQUENCE_EXPORT_SCALE = 2;
const PLAY_ICON = "play";
const PAUSE_ICON = "pause";
const AVATAR_ANIMATION_POLL_MS = 33; // about 30 drawings a second
const PLAYER_ORIGIN = Object.freeze({ x: 32, y: 32 });
/* A bare punch, measured from an in-game recording: the far arm turns into a
   fist that shoots out and grows, five times a second. At its biggest it hits
   the block right in front of the player. */
const FIST = Object.freeze({
  width: 20,
  height: 48,
  skinCell: 9,
  loopMs: 200,
  minScale: 0.2,
  maxScale: 0.83
});
const PUNCH_FRONT_ARM_ANGLE = 18; // the near arm is held back meanwhile
const PUNCH_EXPRESSION = 7;
let avatarBaseLoadPromise = null;

const SKIN_TONES = [
  { name: "White", color: "#f0f0f0" },
  { name: "Tone 8", color: "#ffe9c8" },
  { name: "Tone 7", color: "#ffceb4" },
  { name: "Tone 6", color: "#ffc3aa" },
  { name: "Tone 5", color: "#e1ac96" },
  { name: "Tone 4", color: "#c39582" },
  { name: "Tone 3", color: "#b48a78" },
  { name: "Tone 2", color: "#967264" },
  { name: "Tone 1", color: "#785c50" },
  { name: "Light Green", color: "#b1dda3" },
  { name: "Aqua", color: "#41c2c5" },
  { name: "Red", color: "#d74b2b" },
  { name: "Green", color: "#418a2a" },
  { name: "Purple", color: "#a951d5" },
  { name: "Blue", color: "#397dce" },
  { name: "Light Blue", color: "#afc6ed" },
  { name: "Orange", color: "#ff920b" }
];

const EXPRESSIONS = [
  { id: 0, name: "Normal" },
  { id: 1, name: "Happy" },
  { id: 2, name: "Angry" },
  { id: 3, name: "Surprised" },
  { id: 4, name: "Wink" },
  { id: 5, name: "Sleeping" },
  { id: 6, name: "Derp" }
];

// DOM Elements - Pages
const navTabs = Array.from(document.querySelectorAll(".nav-tab[data-tab]"));
const pageViews = new Map(
  navTabs.map(tab => [
    tab.dataset.tab,
    document.getElementById(`view-${tab.dataset.tab}`)
  ])
);

// DOM Elements - Items Explorer
const searchInput = document.getElementById("search-input");
const clearSearchBtn = document.getElementById("clear-search");
const categoryPillsContainer = document.getElementById("category-pills");
const sortSelect = document.getElementById("sort-select");
const itemsGrid = document.getElementById("items-grid");
const emptyState = document.getElementById("empty-state");

const activeCountBadge = document.getElementById("active-count-badge");
const paginationInfo = document.getElementById("pagination-info");
const pageNumSpan = document.getElementById("page-num");
const prevPageBtn = document.getElementById("prev-page");
const nextPageBtn = document.getElementById("next-page");
const pagerBottom = document.getElementById("pager-bottom");
const batchZipBtn = document.getElementById("batch-zip-btn");

// DOM Elements - Mentahan Sheets View
const sheetSearchInput = document.getElementById("sheet-search-input");
const sheetClearSearchBtn = document.getElementById("sheet-clear-search");
const sheetSequenceOnly = document.getElementById("sheet-sequence-only");
const sheetsGrid = document.getElementById("sheets-grid");
const sheetEmptyState = document.getElementById("sheet-empty-state");
const sheetInfoText = document.getElementById("sheet-info-text");
const totalSheetsNavCount = document.getElementById("total-sheets-nav-count");

// DOM Elements - Audio View
const audioSearchInput = document.getElementById("audio-search-input");
const audioClearSearchBtn = document.getElementById("audio-clear-search");
const audioCategoryPills = document.getElementById("audio-category-pills");
const audioGrid = document.getElementById("audio-grid");
const audioEmptyState = document.getElementById("audio-empty-state");
const audioInfoText = document.getElementById("audio-info-text");

// DOM Elements - Avatar Planner
const avatarCanvas = document.getElementById("avatar-canvas");
const avatarCanvasBox = document.getElementById("avatar-canvas-box");
const avatarMovedNote = document.getElementById("avatar-moved-note");
const avatarToast = document.getElementById("avatar-toast");
const avatarSetNameInput = document.getElementById("set-name-input");
const avatarSavedSetsToggle = document.getElementById(
  "avatar-saved-sets-toggle"
);
const avatarSavedSetsPanel = document.getElementById("saved-sets-panel");
const avatarDownloadPngBtn = document.getElementById("avatar-download-png");
const avatarRandomizeBtn = document.getElementById("avatar-randomize");
const avatarResetBtn = document.getElementById("avatar-reset");
const avatarCatalogStatus = document.getElementById("avatar-catalog-status");
const avatarResetAllPositionsBtn = document.getElementById(
  "avatar-reset-all-positions"
);
const avatarActiveTarget = document.getElementById("avatar-active-target");
const avatarActivePositionControls = document.getElementById(
  "avatar-active-position-controls"
);
const avatarActiveSequenceControls = document.getElementById(
  "avatar-active-sequence-controls"
);
const avatarInventoryQuery = document.getElementById("avatar-inventory-query");
const avatarInventorySlot = document.getElementById("avatar-inventory-slot");
const avatarInventoryClear = document.getElementById("avatar-inventory-clear");
const avatarInventoryAnimated = document.getElementById(
  "avatar-inventory-animated"
);
const avatarNewToggle = document.getElementById("avatar-new-toggle");
const avatarNewGroups = document.getElementById("avatar-new-groups");
const avatarPunchToggle = document.getElementById("avatar-punch-toggle");
const avatarInventoryGrid = document.getElementById("avatar-inventory-grid");
const avatarInventoryCount = document.getElementById("avatar-inventory-count");
const avatarInventorySentinel = document.getElementById(
  "avatar-inventory-sentinel"
);
const avatarDownloadLayersBtn = document.getElementById(
  "avatar-download-layers"
);
const avatarDownloadSelectedSequenceBtn = document.getElementById(
  "avatar-download-selected-sequence"
);
const avatarDownloadAllSequencesBtn = document.getElementById(
  "avatar-download-all-sequences"
);
const avatarExportStatus = document.getElementById("avatar-export-status");
const avatarExportSetBtn = document.getElementById("avatar-export-set");
const avatarImportSetBtn = document.getElementById("avatar-import-set");
const avatarImportFileInput = document.getElementById("avatar-import-file");
const avatarExportScaleSelect = document.getElementById("avatar-export-scale");
const avatarInspectorTabs = Array.from(
  document.querySelectorAll("[data-inspector-tab]")
);
const avatarInspectorPanels = Array.from(
  document.querySelectorAll("[data-inspector-panel]")
);
const avatarWorkspaceTabs = Array.from(
  document.querySelectorAll("[data-workspace-tab]")
);
const avatarInventoryPane = document.getElementById("avatar-inventory-pane");
const avatarInspectorPane = document.getElementById("avatar-inspector-pane");
const avatarSetMenuToggle = document.getElementById("avatar-set-menu-toggle");
const avatarSetMenu = document.getElementById("avatar-set-menu");

// Modal Elements - Item Inspector
const modalOverlay = document.getElementById("modal-overlay");
const modalCloseBtn = document.getElementById("modal-close");
const modalPrevBtn = document.getElementById("modal-prev");
const modalNextBtn = document.getElementById("modal-next");
const modalCatBadge = document.getElementById("modal-cat-badge");
const modalTitle = document.getElementById("modal-title");
const modalIdTag = document.getElementById("modal-id-tag");
const modalCanvas = document.getElementById("modal-canvas");
const modalTexture = document.getElementById("modal-texture");
const modalCoords = document.getElementById("modal-coords");
const modalAction = document.getElementById("modal-action");
const modalAnimStatus = document.getElementById("modal-anim-status");
const modalFrameIndicator = document.getElementById("modal-frame-indicator");

// Animation Controls Elements
const animControlsContainer = document.querySelector(".anim-controls");
const modalFrameCountRow = document.getElementById("modal-frame-count-row");
const animPlayBtn = document.getElementById("anim-play-btn");
const frameCountSelect = document.getElementById("frame-count-select");
const frameSlider = document.getElementById("frame-slider");

// Action Buttons - Item
const modalDownloadBtn = document.getElementById("modal-download-btn");
const modalGifBtn = document.getElementById("modal-gif-btn");
const modalExtractFramesBtn = document.getElementById("modal-extract-frames-btn");
const modalPlannerBtn = document.getElementById("modal-planner-btn");
const modalCopyBtn = document.getElementById("modal-copy-btn");

// Modal Elements - Raw Tilesheet Full Preview & Sequence GIF Player
const sheetModalOverlay = document.getElementById("sheet-modal-overlay");
const sheetModalCloseBtn = document.getElementById("sheet-modal-close");
const sheetModalFilename = document.getElementById("sheet-modal-filename");
const sheetModalMeta = document.getElementById("sheet-modal-meta");
const sheetAnimBadge = document.getElementById("sheet-anim-badge");

const modeFullSheetBtn = document.getElementById("mode-full-sheet");
const modeSequenceAnimBtn = document.getElementById("mode-sequence-anim");
const viewportFullSheet = document.getElementById("viewport-full-sheet");
const viewportSequenceAnim = document.getElementById("viewport-sequence-anim");

const sheetModalImg = document.getElementById("sheet-modal-img");
const sheetZoomIn = document.getElementById("sheet-zoom-in");
const sheetZoomOut = document.getElementById("sheet-zoom-out");
const sheetZoomReset = document.getElementById("sheet-zoom-reset");
const sheetZoomLevel = document.getElementById("sheet-zoom-level");
const zoomControlsBar = document.getElementById("zoom-controls-bar");

const sequenceCanvas = document.getElementById("sequence-canvas");
const sequenceFrameLabel = document.getElementById("sequence-frame-label");
const seqPlayBtn = document.getElementById("seq-play-btn");
const seqFrameSizeSelect = document.getElementById("seq-frame-size");
const seqFrameCountInput = document.getElementById("seq-frame-count");

const sheetModalDownloadBtn = document.getElementById("sheet-modal-download-btn");
const sheetModalGifBtn = document.getElementById("sheet-modal-gif-btn");
const sheetModalExtractBtn = document.getElementById("sheet-modal-extract-btn");

// Initialize Application
async function initApp() {
  setupEventListeners();
  switchTab(getTabFromHash(), { updateHash: false });

  const loadJson = async file => {
    const response = await fetch(file);
    if (!response.ok) throw new Error(`${file}: HTTP ${response.status}`);
    return response.json();
  };
  const [items, sheets, audio] = await Promise.allSettled([
    loadJson("items_db.json"),
    loadJson("tilesheets_info.json"),
    loadJson("audio_db.json")
  ]);
  [items, sheets, audio].forEach(result => {
    if (result.status === "rejected") console.error("Gagal memuat data:", result.reason);
  });
  allItems = items.value || [];
  allSheets = sheets.value || [];
  allAudio = audio.value || [];
  itemsById = new Map(allItems.map(item => [item.id, item]));
  if (totalSheetsNavCount && allSheets.length) {
    totalSheetsNavCount.textContent = allSheets.length.toLocaleString("en-US");
  }

  await loadWearableManifest();

  isDataReady = true;
  if (allItems.length) refreshCategoryCounts();
  applyFilters();
  populateAudioCategories();
  try {
    initAvatarPlanner();
  } catch (err) {
    console.error("Error initializing avatar planner:", err);
  }
  openPage(activeTab);
}

async function loadWearableManifest() {
  try {
    const response = await fetch("wearables_manifest.json");
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    wearableManifest = await response.json();
    wearablesBySlot = window.GTWearableCatalog.groupWearablesBySlot(
      wearableManifest.items
    );

    try {
      const animRes = await fetch(
        "wearables_anim_map.json?v=wearable-sequence-v3"
      );
      if (animRes.ok) {
        wearableAnimMap = await animRes.json();
      }
    } catch {}

    try {
      const recipeRes = await fetch("wearable_recipes.json");
      if (recipeRes.ok) window.GTItemRenderer.setRecipes(await recipeRes.json());
    } catch {}

    wearableById = new Map(
      wearableManifest.items.map(item => [Number(item.id), item])
    );
    allItems.forEach(item => {
      const descriptor = getSheetDescriptor(item);
      item.frames = descriptor
        ? window.GTWearableSequence.getFrameCount(descriptor)
        : 1;
      item.has_anim = item.frames > 1;
    });

    if (avatarCatalogStatus) {
      avatarCatalogStatus.classList.remove("error");
      const animCount = wearableManifest.items
        .filter(item => getWearableFrameCount(item) > 1).length;
      avatarCatalogStatus.textContent =
        `${wearableManifest.items.length.toLocaleString()} item, ${animCount} animasi`;
    }
  } catch (error) {
    wearableManifest = { meta: {}, items: [] };
    wearablesBySlot = window.GTWearableCatalog.groupWearablesBySlot([]);
    if (avatarCatalogStatus) {
      avatarCatalogStatus.classList.add("error");
      avatarCatalogStatus.textContent =
        "Katalog wearable gagal dimuat; karakter dasar tetap tersedia.";
    }
    console.error("Gagal memuat wearable manifest:", error);
  }
}

function getWearableFrameCount(item) {
  const descriptor = getWearableDescriptor(item);
  return descriptor
    ? window.GTWearableSequence.getFrameCount(descriptor)
    : 1;
}

function getWornRecipe(item) {
  return window.GTItemRenderer.getRecipe(item);
}

/* The same item can move differently in a punch, so each pose keeps its own
   pause button and speed. */
function getPlaybackKey(item) {
  const recipe = getWornRecipe(item);
  return recipe && recipe !== window.GTItemRenderer.getRecipe(item, "stand")
    ? `${item.id}:punch`
    : String(item.id);
}

/* How an item moves while it is worn. */
function getWearableDescriptor(item) {
  const recipe = getWornRecipe(item);
  return recipe
    ? window.GTItemRenderer.getDescriptor(recipe)
    : getSheetDescriptor(item);
}

/* The frames an item has next to its own cell on the sheet. */
function getSheetDescriptor(item) {
  if (!item || item.id === undefined || item.id === null) return null;
  const value = wearableAnimMap[String(item.id)];
  if (!value) return null;
  try {
    return window.GTWearableSequence.normalizeDescriptor(value);
  } catch (error) {
    if (!avatarSequenceFailures.has(Number(item.id))) {
      avatarSequenceFailures.add(Number(item.id));
      console.warn(`Wearable #${item.id} has an invalid sequence descriptor:`, error);
    }
    return null;
  }
}

function getWearablePlayback(item) {
  const playback = window.GTWearableSequence.getPlayback(
    wearableSequenceState,
    getPlaybackKey(item),
    getWearableFrameCount(item)
  );
  // Saved from before the recipes, when every item ran at the same speed
  if (playback.intervalMs === window.GTWearableSequence.DEFAULT_INTERVAL_MS) {
    playback.intervalMs = getDefaultIntervalMs(item);
  }
  return playback;
}

function getDefaultIntervalMs(item) {
  return getWornRecipe(item)?.interval ||
    window.GTWearableSequence.DEFAULT_INTERVAL_MS;
}

function getRecipeTime(item) {
  return window.GTItemRenderer.getTime(
    getWornRecipe(item),
    getWearablePlayback(item),
    getAvatarAnimationNowMs()
  );
}

function autoStartWearableAnimation(item) {
  if (!item) return;
  const frameCount = getWearableFrameCount(item);
  if (frameCount <= 1) return;
  const hasPersistedState = Boolean(
    wearableSequenceState?.items?.[getPlaybackKey(item)]
  );
  if (hasPersistedState) return;
  wearableSequenceState = window.GTWearableSequence.setPlayback(
    wearableSequenceState,
    getPlaybackKey(item),
    {
      mode: "playing",
      frame: 0,
      intervalMs: getDefaultIntervalMs(item),
      startedAtMs: getAvatarAnimationNowMs()
    },
    frameCount
  );
  window.GTWearableSequence.saveState(
    window.localStorage,
    wearableSequenceState
  );
}

let getAvatarAnimationNowMs = () => Math.round(performance.now());

function startAvatarAnimationLoop() {
  if (avatarAnimTimer) return;
  avatarAnimTimer = setInterval(() => {
    const hasEquippedAnim = isFistShown() || Object.values(plannerState.equipped).some(item =>
      item &&
      (
        (getWearableFrameCount(item) > 1 && getWearablePlayback(item).mode === "playing") ||
        Boolean(window.AncestralEffects && window.AncestralEffects.isAnimatedArtifact(item))
      )
    );
    if (hasEquippedAnim) {
      renderAvatarCanvas();
      updateActiveSequencePlaybackDisplay();
    }
  }, AVATAR_ANIMATION_POLL_MS);
}

// Event Listeners
function bindSearch(input, clearButton, onChange) {
  const apply = () => {
    clearButton.hidden = !input.value;
    onChange(input.value.trim().toLowerCase());
  };
  input.addEventListener("input", apply);
  clearButton.addEventListener("click", () => {
    input.value = "";
    apply();
    input.focus();
  });
}

function bindPills(container, onChange) {
  container.addEventListener("click", event => {
    const pill = event.target.closest(".pill");
    if (!pill) return;
    container.querySelectorAll(".pill").forEach(other => {
      other.setAttribute("aria-pressed", String(other === pill));
    });
    onChange(pill.dataset.cat);
  });
}

function setupEventListeners() {
  navTabs.forEach(tab => {
    tab.addEventListener("click", () => switchTab(tab.dataset.tab));
  });
  window.addEventListener("popstate", () => {
    switchTab(getTabFromHash(), { updateHash: false });
  });

  // Items
  bindSearch(searchInput, clearSearchBtn, query => {
    searchQuery = query;
    currentPage = 1;
    applyFilters();
  });
  bindPills(categoryPillsContainer, category => {
    activeCategory = category;
    currentPage = 1;
    applyFilters();
  });
  sortSelect.addEventListener("change", () => {
    currentSort = sortSelect.value;
    currentPage = 1;
    applyFilters();
  });
  prevPageBtn.addEventListener("click", () => stepPage(-1));
  nextPageBtn.addEventListener("click", () => stepPage(1));
  pagerBottom.addEventListener("click", event => {
    const button = event.target.closest("[data-page-step]");
    if (!button) return;
    stepPage(Number(button.dataset.pageStep));
    pageViews.get("items").querySelector(".browse-bar").scrollIntoView();
  });
  batchZipBtn.addEventListener("click", () => {
    runButtonTask(batchZipBtn, downloadPageZip);
  });

  // Sheets
  bindSearch(sheetSearchInput, sheetClearSearchBtn, query => {
    sheetSearchQuery = query;
    filterSheets();
  });
  sheetSequenceOnly.addEventListener("change", filterSheets);

  // Audio
  bindSearch(audioSearchInput, audioClearSearchBtn, query => {
    audioSearchQuery = query;
    filterAudio();
  });
  bindPills(audioCategoryPills, category => {
    activeAudioCategory = category;
    filterAudio();
  });
  setupAudioPlayer();

  // Item dialog
  setupDialog(modalOverlay, modalCloseBtn, closeModal, () => {
    pauseAnimation();
    activeModalItem = null;
  });
  modalPrevBtn.addEventListener("click", () => stepModalItem(-1));
  modalNextBtn.addEventListener("click", () => stepModalItem(1));
  modalOverlay.addEventListener("keydown", event => {
    const step = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
    if (!step || event.target.closest("input, select")) return;
    event.preventDefault();
    stepModalItem(step);
  });
  modalTexture.addEventListener("click", () => {
    const { texture } = activeModalItem;
    closeModal();
    openSheetModal(
      allSheets.find(sheet => sheet.filename === texture) || { filename: texture }
    );
  });
  animPlayBtn.addEventListener("click", toggleAnimationPlay);
  frameCountSelect.addEventListener("change", () => {
    totalFrames = Number(frameCountSelect.value);
    frameSlider.max = totalFrames - 1;
    if (currentFrameIndex >= totalFrames) currentFrameIndex = 0;
    updateModalFrameView();
  });
  frameSlider.addEventListener("input", () => {
    pauseAnimation();
    currentFrameIndex = Number(frameSlider.value);
    updateModalFrameView();
  });
  modalDownloadBtn.addEventListener("click", () => {
    runButtonTask(modalDownloadBtn, () =>
      downloadItemSprite(activeModalItem, currentFrameIndex)
    );
  });
  modalGifBtn.addEventListener("click", () => {
    runButtonTask(modalGifBtn, () =>
      convertToAnimatedGIF(activeModalItem, totalFrames)
    );
  });
  modalExtractFramesBtn.addEventListener("click", () => {
    runButtonTask(modalExtractFramesBtn, () =>
      extractAllFrames(activeModalItem, totalFrames)
    );
  });
  modalPlannerBtn.addEventListener("click", wearModalItem);
  modalCopyBtn.addEventListener("click", () => {
    runButtonTask(modalCopyBtn, async () => {
      await navigator.clipboard.writeText(
        JSON.stringify(activeModalItem, null, 2)
      );
      showAvatarToast("Data item-nya kesalin");
    });
  });

  // Sheet dialog
  sheetModalCloseBtn.addEventListener("click", closeSheetModal);
  setupDialog(sheetModalOverlay, null, closeSheetModal, () => {
    pauseSeqAnimation();
    activeModalSheet = null;
    activeSheetImage = null;
    sheetModalImg.removeAttribute("src");
  });
  modeFullSheetBtn.addEventListener("click", () => setSheetModalMode("full"));
  modeSequenceAnimBtn.addEventListener("click", () => setSheetModalMode("sequence"));
  sheetModalImg.addEventListener("load", fitSheetZoom);
  sheetZoomIn.addEventListener("click", () => changeSheetZoom(1));
  sheetZoomOut.addEventListener("click", () => changeSheetZoom(-1));
  sheetZoomReset.addEventListener("click", fitSheetZoom);
  seqPlayBtn.addEventListener("click", toggleSeqAnimationPlay);
  seqFrameSizeSelect.addEventListener("change", () => {
    seqFrameSize = Number(seqFrameSizeSelect.value);
    guessSequenceFrames();
  });
  seqFrameCountInput.addEventListener("change", () => {
    seqTotalFrames = clampNumber(
      seqFrameCountInput.value,
      1,
      Number(seqFrameCountInput.max),
      seqTotalFrames
    );
    seqFrameCountInput.value = seqTotalFrames;
    seqFrameIndex = 0;
    updateSequenceFrameView();
  });
  sheetModalGifBtn.addEventListener("click", () => {
    runButtonTask(sheetModalGifBtn, () => convertRawSheetToGIF(activeModalSheet));
  });
  sheetModalExtractBtn.addEventListener("click", () => {
    runButtonTask(sheetModalExtractBtn, () => extractRawSheetFrames(activeModalSheet));
  });
}

// Pages
const PAGE_OPENERS = {
  sheets: () => sheetsGrid.childElementCount || filterSheets(),
  avatar: () => renderAvatarCanvas(),
  audio: () => audioGrid.childElementCount || filterAudio(),
  import: () => initImportStudio(),
  challenge: () => window.GTDailyChallenge.render("daily-challenge-container"),
  surgery: () => window.GTSurgerySimulator.render("surgery-container"),
  renderworld: () => window.GTWorldRenderViewer.render("renderworld-container"),
  news: () => window.GTNewsStatus.render("gt-news-container")
};
const PAGE_LEAVERS = {
  audio: () => audioPlayer.pause(),
  import: () => pauseImportAnimation(),
  challenge: () => window.GTDailyChallenge.leave(),
  surgery: () => window.GTSurgerySimulator.leave(),
  news: () => window.GTNewsStatus.leave()
};

function getTabFromHash() {
  const name = location.hash.slice(1);
  if (pageViews.has(name)) return name;
  return name === "main" ? activeTab : "items"; // #main is the skip link
}

function switchTab(tabName, { updateHash = true } = {}) {
  if (!pageViews.has(tabName)) return;
  const changed = tabName !== activeTab;
  if (changed) PAGE_LEAVERS[activeTab]?.();
  activeTab = tabName;
  pageViews.forEach((view, name) => {
    view.classList.toggle("hidden", name !== tabName);
  });
  navTabs.forEach(tab => {
    const isCurrent = tab.dataset.tab === tabName;
    tab.classList.toggle("active", isCurrent);
    if (isCurrent) {
      tab.setAttribute("aria-current", "page");
      const rail = tab.parentElement;
      rail.scrollLeft = tab.offsetLeft - rail.offsetLeft - (rail.clientWidth - tab.offsetWidth) / 2;
    } else {
      tab.removeAttribute("aria-current");
    }
  });
  if (changed && updateHash) {
    history.pushState(null, "", `${location.pathname}#${tabName}`);
  }
  if (isDataReady) openPage(tabName);
}

function openPage(tabName) {
  paintItemSprites(pageViews.get(tabName));
  sceneAvatarCanvas = pageViews.get(tabName).querySelector(".scene-you");
  paintSceneAvatar();
  try {
    PAGE_OPENERS[tabName]?.();
  } catch (error) {
    console.error(`Halaman ${tabName} gagal dibuka:`, error);
  }
}

/* Any <canvas data-item-id> gets that item's real sprite, once. */
function paintItemSprites(root) {
  root.querySelectorAll("canvas[data-item-id]:not([data-painted])").forEach(canvas => {
    const item = itemsById.get(Number(canvas.dataset.itemId));
    if (!item) return;
    canvas.dataset.painted = "true";
    renderSpriteToCanvas(canvas, item);
  });
}

/* The character from the Set Planner also stands in the header of every page. */
function paintSceneAvatar() {
  if (!sceneAvatarCanvas) return;
  const { width, height } = sceneAvatarCanvas;
  const ctx = sceneAvatarCanvas.getContext("2d");
  ctx.imageSmoothingEnabled = false;
  ctx.clearRect(0, 0, width, height);
  const size = AVATAR_LOGICAL_SIZE * AVATAR_SCALE;
  const edge = (avatarCanvas.width - size) / 2;
  ctx.drawImage(avatarCanvas, edge, edge, size, size, 0, 0, width, height);
}

// Shared bits for the dialogs and exports
function setupDialog(dialog, closeButton, close, onClosed) {
  closeButton?.addEventListener("click", close);
  dialog.addEventListener("click", event => {
    if (event.target === dialog) close();
  });
  dialog.addEventListener("close", () => {
    if (dialog.open) return; // opened again before this event got here
    if (dialog.contains(avatarToast)) document.body.append(avatarToast);
    onClosed();
  });
}

function setPlayButton(button, isPlaying) {
  button.replaceChildren(
    createIcon(isPlaying ? PAUSE_ICON : PLAY_ICON),
    isPlaying ? "Pause" : "Play"
  );
}

async function runButtonTask(button, task) {
  if (button.getAttribute("aria-busy") === "true") return;
  button.setAttribute("aria-busy", "true");
  await new Promise(resolve => setTimeout(resolve, 30)); // let the spinner show first
  try {
    await task();
  } catch (error) {
    console.error(error);
    showAvatarToast(`Gagal: ${error.message}`, null, true);
  } finally {
    button.removeAttribute("aria-busy");
  }
}

function clampNumber(value, min, max, fallback) {
  const number = Math.round(Number(value));
  if (value === "" || !Number.isFinite(number)) return fallback;
  return Math.max(min, Math.min(max, number));
}

function toFileName(name) {
  return name.replace(/\.[^./]+$/, "").replace(/[^a-zA-Z0-9_-]+/g, "_");
}

function saveBlob(blob, filename) {
  const link = document.createElement("a");
  link.download = filename;
  link.href = URL.createObjectURL(blob);
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  showAvatarToast(`"${filename}" kesimpen`);
}

function createPixelContext(width, height = width) {
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  ctx.imageSmoothingEnabled = false;
  return ctx;
}

/* drawFrame(ctx, index) may resize the canvas on the first frame. */
function saveGif(ctx, drawFrame, count, delayMs, filename, scale = 1) {
  let encoder;
  for (let index = 0; index < count; index++) {
    drawFrame(ctx, index);
    encoder ||= new window.SimpleGIFEncoder(
      ctx.canvas.width,
      ctx.canvas.height,
      delayMs,
      scale
    );
    encoder.addFrame(ctx);
  }
  saveBlob(new Blob([encoder.build()], { type: "image/gif" }), filename);
}

async function saveFramesZip(ctx, drawFrame, count, filename) {
  const entries = [];
  for (let index = 0; index < count; index++) {
    drawFrame(ctx, index);
    entries.push({
      name: `frame_${String(index + 1).padStart(3, "0")}.png`,
      bytes: await canvasToPngBytes(ctx.canvas)
    });
  }
  saveZip(entries, filename);
}

function saveZip(entries, filename) {
  const bytes = window.AvatarLayerExporter.createStoredZip(entries);
  saveBlob(new Blob([bytes], { type: "application/zip" }), filename);
}

/* A sheet read as a grid of square frames. */
function drawSheetFrame(ctx, img, frameSize, index) {
  const { width, height } = ctx.canvas;
  const cols = Math.max(1, Math.floor(img.naturalWidth / frameSize));
  ctx.clearRect(0, 0, width, height);
  ctx.drawImage(
    img,
    (index % cols) * frameSize,
    Math.floor(index / cols) * frameSize,
    frameSize,
    frameSize,
    0,
    0,
    width,
    height
  );
}

function getSheetFrameLimit(img, frameSize) {
  return Math.max(
    1,
    Math.min(
      MAX_SHEET_FRAMES,
      Math.floor(img.naturalWidth / frameSize) * Math.floor(img.naturalHeight / frameSize)
    )
  );
}

/* The first grid whose lines cut through almost no pixels is the frame size.
   With no such grid, a strip is one row (or column) of square frames, and
   anything else gets 64px. */
function guessFrameSize(img) {
  const { naturalWidth: width, naturalHeight: height } = img;
  const short = Math.min(width, height);
  const gridSize = [32, 64].find(size => size <= short && isFrameGrid(img, size));
  if (gridSize) return gridSize;
  const isStrip = Math.max(width, height) >= short * 3;
  return Math.min(short, isStrip ? 256 : 64);
}

function isFrameGrid(img, size) {
  const { naturalWidth: width, naturalHeight: height } = img;
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  ctx.drawImage(img, 0, 0);
  const { data } = ctx.getImageData(0, 0, width, height);
  const isFilled = (x, y) => data[(y * width + x) * 4 + 3] > 0;
  let touching = 0;
  let crossing = 0;
  const compare = (before, after) => {
    if (before || after) touching++;
    if (before && after) crossing++;
  };
  for (let x = size; x < width; x += size) {
    for (let y = 0; y < height; y++) compare(isFilled(x - 1, y), isFilled(x, y));
  }
  for (let y = size; y < height; y += size) {
    for (let x = 0; x < width; x++) compare(isFilled(x, y - 1), isFilled(x, y));
  }
  return crossing <= touching * 0.15;
}

/* Empty cells at the end of a sheet are padding, not frames. */
function countSheetFrames(img, frameSize) {
  const ctx = createPixelContext(frameSize);
  let count = getSheetFrameLimit(img, frameSize);
  while (count > 1) {
    drawSheetFrame(ctx, img, frameSize, count - 1);
    const { data } = ctx.getImageData(0, 0, frameSize, frameSize);
    if (data.some((value, index) => index % 4 === 3 && value > 0)) break;
    count--;
  }
  return count;
}

/* Long lists grow while they are scrolled, so a page opens right away. */
const LIST_BATCH = 60;
const listObservers = new Map();

function renderLongList(grid, entries, createCard) {
  listObservers.get(grid)?.disconnect();
  const sentinel = document.createElement("div");
  sentinel.className = "list-sentinel";
  let shown = 0;
  const grow = () => {
    sentinel.before(...entries.slice(shown, shown + LIST_BATCH).map(createCard));
    shown += LIST_BATCH;
    observer.disconnect();
    if (shown < entries.length) observer.observe(sentinel);
    else sentinel.remove();
  };
  const observer = new IntersectionObserver(
    ([entry]) => entry.isIntersecting && grow(),
    { rootMargin: "600px" }
  );
  listObservers.set(grid, observer);
  grid.replaceChildren(sentinel);
  grow();
}

// Filter and Sort Items
function isInCategory(item, category) {
  if (category === "ALL") return true;
  if (category === "ANIMATED") return item.has_anim === true;
  if (category === "STATIC") return item.has_anim !== true;
  return item.category === category;
}

function refreshCategoryCounts() {
  document.getElementById("total-items-badge").textContent =
    allItems.length.toLocaleString("en-US");
  categoryPillsContainer.querySelectorAll("[data-cat]").forEach(pill => {
    pill.querySelector(".cat-count").textContent = allItems
      .filter(item => isInCategory(item, pill.dataset.cat))
      .length.toLocaleString("en-US");
  });
}

const ITEM_SORTERS = {
  "id-desc": (a, b) => b.id - a.id,
  "id-asc": (a, b) => a.id - b.id,
  "name-asc": (a, b) => a.name.localeCompare(b.name),
  "name-desc": (a, b) => b.name.localeCompare(a.name)
};

function applyFilters() {
  if (!isDataReady) return;
  const queryId = searchQuery.replace("#", "");
  filteredItems = allItems
    .filter(item =>
      isInCategory(item, activeCategory) &&
      (!searchQuery ||
        item.name.toLowerCase().includes(searchQuery) ||
        String(item.id) === queryId)
    )
    .sort(ITEM_SORTERS[currentSort]);
  activeCountBadge.textContent = filteredItems.length.toLocaleString("en-US");
  renderGrid();
}

// Render Grid Cards (Items)
function getPageItems() {
  const start = (currentPage - 1) * itemsPerPage;
  return filteredItems.slice(start, start + itemsPerPage);
}

function getPageCount() {
  return Math.max(1, Math.ceil(filteredItems.length / itemsPerPage));
}

function stepPage(step) {
  currentPage = Math.max(1, Math.min(getPageCount(), currentPage + step));
  renderGrid();
}

function renderGrid() {
  const pageCount = getPageCount();
  currentPage = Math.min(currentPage, pageCount);
  const pageItems = getPageItems();
  const isEmpty = pageItems.length === 0;
  const start = (currentPage - 1) * itemsPerPage;

  emptyState.classList.toggle("hidden", !isEmpty);
  pagerBottom.classList.toggle("hidden", pageCount === 1);
  batchZipBtn.disabled = isEmpty;
  paginationInfo.textContent = isEmpty
    ? ""
    : `${(start + 1).toLocaleString("en-US")} sampe ${(start + pageItems.length).toLocaleString("en-US")}`;

  const pageLabel = `${currentPage} / ${pageCount}`;
  pageNumSpan.textContent = pageLabel;
  pagerBottom.querySelector(".page-num").textContent = pageLabel;
  prevPageBtn.disabled = currentPage === 1;
  nextPageBtn.disabled = currentPage === pageCount;
  pagerBottom.querySelector('[data-page-step="-1"]').disabled = currentPage === 1;
  pagerBottom.querySelector('[data-page-step="1"]').disabled = currentPage === pageCount;

  itemsGrid.replaceChildren(...pageItems.map(createItemCard));
  paintItemSprites(itemsGrid);
}

function createItemCard(item) {
  const card = document.createElement("button");
  card.type = "button";
  card.className = "item-card";
  card.innerHTML = `
    <canvas width="32" height="32" data-item-id="${item.id}"></canvas>
    <strong>${escapeHtml(item.name)}</strong>
    <small>#${item.id}</small>
    ${item.has_anim ? '<i class="ico ico-film" title="Ada animasinya"></i>' : ""}
    ${item.category === "Seeds" ? '<img class="item-seed gt-sprite" src="scenes/seed.png" alt="" title="Seed" width="16" height="16">' : ""}
  `;
  card.addEventListener("click", () => openModal(item));
  return card;
}

async function downloadPageZip() {
  const pageItems = getPageItems().filter(item => !wearableById.get(item.id)?.no_sprite);
  const ctx = createPixelContext(32);
  const entries = [];
  for (const item of pageItems) {
    const img = await loadTextureImage(`tilesheets/${item.texture}`);
    drawItemSprite(ctx, img, item);
    entries.push({
      name: `${item.id}_${toFileName(item.name)}.png`,
      bytes: await canvasToPngBytes(ctx.canvas)
    });
  }
  if (!entries.length) throw new Error("item di halaman ini nggak punya sprite");
  saveZip(entries, `gt_items_page${currentPage}.zip`);
}

// Audio
const audioPlayer = new Audio();
let playingAudioPath = null;

function setupAudioPlayer() {
  ["play", "pause", "ended", "timeupdate"].forEach(type => {
    audioPlayer.addEventListener(type, refreshPlayingCard);
  });
  audioGrid.addEventListener("click", event => {
    const button = event.target.closest(".audio-play");
    if (button) togglePlaySound(button.closest(".audio-card").dataset.path);
  });
}

function togglePlaySound(path) {
  if (path === playingAudioPath && !audioPlayer.paused) {
    audioPlayer.pause();
    return;
  }
  if (path !== playingAudioPath) {
    playingAudioPath = path;
    audioPlayer.src = path;
  }
  audioPlayer.play().catch(error => {
    if (error.name === "AbortError") return; // another sound was picked first
    console.error("Audio playback error:", error);
    showAvatarToast("Suaranya nggak bisa diputer di browser ini", null, true);
  });
}

function refreshPlayingCard() {
  audioGrid.querySelectorAll(".audio-card").forEach(card => {
    const isPlaying = card.dataset.path === playingAudioPath && !audioPlayer.paused;
    if (isPlaying !== card.classList.contains("is-playing")) {
      setAudioCardPlaying(card, isPlaying);
    }
    if (card.dataset.path === playingAudioPath) {
      const progress = audioPlayer.ended ? 0 : audioPlayer.currentTime / audioPlayer.duration || 0;
      card.querySelector(".audio-progress").style.transform = `scaleX(${progress})`;
    } else {
      card.querySelector(".audio-progress").style.transform = "";
    }
  });
}

function setAudioCardPlaying(card, isPlaying) {
  const button = card.querySelector(".audio-play");
  card.classList.toggle("is-playing", isPlaying);
  button.replaceChildren(createIcon(isPlaying ? PAUSE_ICON : PLAY_ICON));
  button.setAttribute(
    "aria-label",
    `${isPlaying ? "Pause" : "Play"} ${card.querySelector("strong").textContent}`
  );
}

function populateAudioCategories() {
  const counts = new Map([["ALL", allAudio.length]]);
  allAudio.forEach(({ category }) => {
    counts.set(category, (counts.get(category) || 0) + 1);
  });
  audioCategoryPills.replaceChildren(
    ...[...counts].sort((a, b) => b[1] - a[1]).map(([category, count]) => {
      const pill = document.createElement("button");
      pill.type = "button";
      pill.className = "pill";
      pill.dataset.cat = category;
      pill.setAttribute("aria-pressed", String(category === activeAudioCategory));
      pill.innerHTML = `${escapeHtml(category === "ALL" ? "Semua" : category)}<span class="cat-count">${count}</span>`;
      return pill;
    })
  );
}

function filterAudio() {
  if (!isDataReady) return;
  const filteredAudio = allAudio.filter(sound =>
    (activeAudioCategory === "ALL" || sound.category === activeAudioCategory) &&
    sound.original_name.toLowerCase().includes(audioSearchQuery)
  );
  audioEmptyState.classList.toggle("hidden", filteredAudio.length > 0);
  audioInfoText.innerHTML = `<strong>${filteredAudio.length}</strong> suara`;
  renderLongList(audioGrid, filteredAudio, createAudioCard);
}

function createAudioCard(sound) {
  const card = document.createElement("article");
  card.className = "audio-card";
  card.dataset.path = sound.path;
  const name = escapeHtml(sound.original_name.replace(/\.[^.]+$/, ""));
  card.innerHTML = `
    <button class="audio-play" type="button"></button>
    <div class="audio-text">
      <strong title="${name}">${name}</strong>
      <small>${escapeHtml(sound.category)}, ${sound.type}</small>
    </div>
    <a class="icon-btn" href="${escapeHtml(sound.path)}" download="${escapeHtml(sound.original_name)}" aria-label="Simpen ${name}" title="Simpen"><i class="ico ico-download"></i></a>
    <span class="audio-progress"></span>
  `;
  setAudioCardPlaying(card, sound.path === playingAudioPath && !audioPlayer.paused);
  return card;
}

// GT Set Planner Avatar Engine
function initAvatarPlanner() {
  const skinGrid = document.getElementById("skin-tones-grid");
  SKIN_TONES.forEach(tone => {
    const swatch = document.createElement("button");
    swatch.type = "button";
    swatch.className = "skin-color-box";
    swatch.style.backgroundColor = tone.color;
    swatch.dataset.tone = tone.name;
    swatch.title = tone.name;
    swatch.setAttribute("aria-label", `${tone.name} skin`);
    swatch.addEventListener("click", () => {
      plannerState.skinTone = tone.name;
      plannerState.skinColorHex = tone.color;
      refreshAvatarLook();
    });
    skinGrid.appendChild(swatch);
  });

  const exprGrid = document.getElementById("expressions-grid");
  EXPRESSIONS.forEach(exp => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "expr-btn";
    btn.dataset.expressionId = exp.id.toString();
    btn.setAttribute("aria-label", `Use ${exp.name} expression`);

    const preview = document.createElement("img");
    preview.className = "expr-preview";
    preview.width = 64;
    preview.height = 32;
    preview.src = createExpressionPreviewPng(exp.id);
    preview.alt = `${exp.name} expression preview`;

    const label = document.createElement("span");
    label.className = "expr-label";
    label.textContent = exp.name;

    btn.append(preview, label);
    btn.addEventListener("click", () => {
      plannerState.expression = exp.id;
      refreshAvatarLook();
    });
    exprGrid.appendChild(btn);
  });

  document.getElementById("naked-body-toggle").addEventListener("click", () => {
    plannerState.isNakedBody = !plannerState.isNakedBody;
    refreshAvatarLook();
  });

  avatarRandomizeBtn.addEventListener("click", randomizeAvatarOutfit);
  avatarResetBtn.addEventListener("click", resetAvatarOutfit);
  avatarDownloadPngBtn.addEventListener("click", () => {
    withFistHeldOut(downloadAvatarPNG);
  });
  avatarDownloadLayersBtn.addEventListener(
    "click",
    downloadAvatarLayersZip
  );
  avatarDownloadSelectedSequenceBtn.addEventListener(
    "click",
    downloadSelectedWearableSequenceZip
  );
  avatarDownloadAllSequencesBtn.addEventListener(
    "click",
    downloadAllEquippedWearableSequencesZip
  );
  avatarExportSetBtn.addEventListener("click", exportSetJSON);
  document
    .getElementById("avatar-export-set-card-btn")
    .addEventListener("click", exportSetJSON);
  avatarImportSetBtn.addEventListener("click", () => avatarImportFileInput.click());
  avatarImportFileInput.addEventListener("change", importSetJSON);

  avatarSetNameInput.addEventListener("input", () => {
    plannerState.setName = avatarSetNameInput.value;
    saveDraftSet();
  });
  document
    .getElementById("avatar-save-set")
    .addEventListener("click", saveSetToCache);
  avatarSavedSetsToggle.addEventListener("click", () => {
    setSavedSetsOpen(avatarSavedSetsPanel.hidden);
  });
  renderSavedSetsPanel();

  let searchTimer = null;
  avatarInventoryQuery.addEventListener("input", event => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(
      () => setAvatarInventoryFilter({ query: event.target.value }),
      120
    );
  });
  avatarInventorySlot.addEventListener("change", event => {
    setAvatarInventoryFilter({ slot: event.target.value });
  });
  avatarInventoryAnimated.addEventListener("change", () => {
    setAvatarInventoryFilter({ animatedOnly: avatarInventoryAnimated.checked });
  });
  avatarInventoryClear.addEventListener("click", () => {
    clearTimeout(searchTimer);
    avatarInventoryQuery.value = "";
    setAvatarInventoryFilter({
      query: "", slot: "All", animatedOnly: false, newGroup: null
    });
    avatarInventoryQuery.focus();
  });
  avatarInventorySentinel.addEventListener(
    "click",
    loadMoreAvatarInventory
  );
  setupAvatarInventoryObserver();
  avatarNewToggle.addEventListener("click", () => {
    setAvatarInventoryFilter({
      newGroup: avatarInventoryState.newGroup ? null : "all"
    });
  });
  avatarNewGroups.addEventListener("click", event => {
    const pill = event.target.closest(".pill");
    if (!pill) return;
    // These only show what is new about them in a punch
    if (pill.dataset.group === "punch") setAvatarPose("punch");
    setAvatarInventoryFilter({ newGroup: pill.dataset.group });
  });
  avatarPunchToggle.addEventListener("click", () => {
    setAvatarPose(isPunching ? "stand" : "punch");
  });

  const bindTabKeyboard = (tabs, setTab, key) => {
    tabs.forEach((button, index) => {
      button.addEventListener("click", () => setTab(button.dataset[key]));
      button.addEventListener("keydown", event => {
        const nextIndex = {
          ArrowRight: index + 1,
          ArrowLeft: index - 1,
          Home: 0,
          End: tabs.length - 1
        }[event.key];
        if (nextIndex === undefined) return;
        event.preventDefault();
        const next = tabs[(nextIndex + tabs.length) % tabs.length];
        setTab(next.dataset[key], { focus: true });
      });
    });
  };
  bindTabKeyboard(avatarInspectorTabs, setAvatarInspectorTab, "inspectorTab");
  bindTabKeyboard(avatarWorkspaceTabs, setAvatarWorkspaceTab, "workspaceTab");

  avatarSetMenuToggle.addEventListener("click", () => {
    setAvatarSetMenuOpen(!avatarInventoryState.setMenuOpen);
  });
  avatarSetMenu.querySelectorAll(".avatar-menu-action").forEach(button => {
    button.addEventListener("click", () => setAvatarSetMenuOpen(false));
  });
  document.addEventListener("pointerdown", event => {
    const isOutside = (...elements) =>
      elements.every(element => !element.contains(event.target));
    if (isOutside(avatarSetMenu, avatarSetMenuToggle)) {
      setAvatarSetMenuOpen(false);
    }
    if (isOutside(avatarSavedSetsPanel, avatarSavedSetsToggle, avatarToast)) {
      setSavedSetsOpen(false);
    }
  });
  document.addEventListener("keydown", event => {
    if (event.key === "Escape" && avatarInventoryState.setMenuOpen) {
      setAvatarSetMenuOpen(false, { restoreFocus: true });
    } else if (event.key === "Escape" && !avatarSavedSetsPanel.hidden) {
      setSavedSetsOpen(false);
      avatarSavedSetsToggle.focus();
    }
  });
  window.addEventListener("resize", () => {
    setAvatarWorkspaceTab(avatarInventoryState.workspaceTab);
  });
  setAvatarInspectorTab(avatarInventoryState.inspectorTab);
  setAvatarWorkspaceTab(avatarInventoryState.workspaceTab);
  avatarResetAllPositionsBtn.addEventListener("click", () => {
    const previous = avatarPositionState;
    commitAvatarPositions(
      window.AvatarPositioning.resetAll(avatarPositionState)
    );
    showAvatarToast("Semua posisi item dibalikin", () => {
      commitAvatarPositions(previous);
    });
  });

  populateAvatarInventorySlots();
  populateNewItemGroups();
  setupAvatarStage();
  setupCanvasDrag();
  restoreDraftSet();
  startAvatarAnimationLoop();

  renderAvatarInventory();
  renderAvatarCanvas();
}

function populateAvatarInventorySlots() {
  const addSlot = (key, label, iconItemId) => {
    const pill = document.createElement("label");
    pill.className = "avatar-slot-pill";
    pill.title = label;
    const radio = document.createElement("input");
    radio.type = "radio";
    radio.name = "avatar-inventory-slot";
    radio.value = key;
    radio.checked = key === avatarInventoryState.slot;
    const text = document.createElement("span");
    text.textContent = key;
    const icon = iconItemId
      ? createWearableIconCanvas(56, wearableById.get(iconItemId))
      : createIcon("grid");
    pill.append(radio, icon, text);
    avatarInventorySlot.appendChild(pill);
  };
  addSlot("All", "All slots");
  Object.entries(SLOT_ICON_ITEMS).forEach(([key, iconItemId]) => {
    const slot = window.GTWearableCatalog.SLOT_CONFIG.find(
      entry => entry.key === key
    );
    addSlot(key, slot.label, iconItemId);
  });
}

function setAvatarInventoryFilter(change) {
  Object.assign(avatarInventoryState, change);
  avatarInventorySlot.querySelectorAll("input").forEach(radio => {
    radio.checked = radio.value === avatarInventoryState.slot;
  });
  avatarInventoryAnimated.checked = avatarInventoryState.animatedOnly;
  avatarInventoryClear.hidden = !(
    avatarInventoryState.query ||
    avatarInventoryState.slot !== "All" ||
    avatarInventoryState.animatedOnly ||
    avatarInventoryState.newGroup
  );
  avatarNewToggle.setAttribute(
    "aria-expanded",
    String(Boolean(avatarInventoryState.newGroup))
  );
  avatarNewGroups.hidden = !avatarInventoryState.newGroup;
  avatarNewGroups.querySelectorAll(".pill").forEach(pill => {
    pill.setAttribute(
      "aria-pressed",
      String(pill.dataset.group === avatarInventoryState.newGroup)
    );
  });
  renderAvatarInventory();
}

function isInNewGroup(item, key) {
  const recipe = window.GTItemRenderer.getRecipe(item, "stand");
  return Boolean(recipe) &&
    NEW_ITEM_GROUPS.find(group => group.key === key).accept(item, recipe);
}

function populateNewItemGroups() {
  const count = key =>
    wearableManifest.items.filter(item => isInNewGroup(item, key)).length;
  avatarNewToggle.parentElement.hidden = !count("all");
  avatarNewToggle.querySelector(".sp-count").textContent = count("all");
  avatarNewGroups.replaceChildren(...NEW_ITEM_GROUPS.map(({ key, label }) => {
    const pill = document.createElement("button");
    pill.type = "button";
    pill.className = "pill";
    pill.dataset.group = key;
    pill.setAttribute("aria-pressed", "false");
    const total = document.createElement("span");
    total.className = "sp-count";
    total.textContent = count(key);
    pill.append(label, total);
    return pill;
  }));
}

function getAvatarInventoryMatches() {
  const { query, slot, animatedOnly, newGroup } = avatarInventoryState;
  return window.AvatarInventory.filterItems(wearableManifest.items, {
    query,
    slot,
    accept: item =>
      (!animatedOnly || getWearableFrameCount(item) > 1) &&
      (!newGroup || isInNewGroup(item, newGroup))
  });
}

function renderAvatarInventory() {
  if (!avatarInventoryGrid) return;
  const matches = getAvatarInventoryMatches();
  avatarInventoryState.visibleLimit = 0;
  avatarInventoryGrid.replaceChildren();
  avatarInventoryGrid.parentElement.scrollTop = 0;
  if (!matches.length) {
    const empty = document.createElement("div");
    empty.className = "avatar-inventory-empty";
    empty.textContent = "Nggak ada item yang cocok. Coba kata lain atau clear filternya.";
    avatarInventoryGrid.appendChild(empty);
  }
  appendAvatarInventoryCards(matches);
}

function appendAvatarInventoryCards(matches) {
  const start = avatarInventoryState.visibleLimit;
  const end = window.AvatarInventory.nextVisibleLimit(start, matches.length);
  avatarInventoryState.visibleLimit = end;
  const fragment = document.createDocumentFragment();
  matches.slice(start, end).forEach(item => {
    const card = document.createElement("button");
    card.type = "button";
    card.className = "avatar-item-card";
    card.dataset.itemId = item.id;
    card.title = `#${item.id} ${item.name}`;
    card.setAttribute("aria-pressed", String(
      window.AvatarInventory.isEquipped(plannerState.equipped, item)
    ));

    const preview = document.createElement("span");
    preview.className = "avatar-item-preview";
    const canvas = document.createElement("canvas");
    canvas.width = 72;
    canvas.height = 72;
    drawAvatarInventoryPreview(canvas, item);
    preview.appendChild(canvas);

    const frameCount = getWearableFrameCount(item);
    const ancestralInfo = window.AncestralEffects
      ? window.AncestralEffects.parseAncestral(item)
      : null;
    if (frameCount > 1) {
      const animBadge = document.createElement("span");
      animBadge.className = "item-anim-badge";
      animBadge.title = `Animated, ${frameCount} frames`;
      animBadge.append(createIcon("film"), String(frameCount));
      preview.appendChild(animBadge);
    } else if (ancestralInfo) {
      const fxBadge = document.createElement("span");
      fxBadge.className = "item-fx-badge";
      fxBadge.title = `Animated ${ancestralInfo.label} aura preview`;
      fxBadge.textContent = "FX";
      fxBadge.style.background = ancestralInfo.theme.badgeBg;
      fxBadge.style.color = ancestralInfo.theme.badgeColor;
      preview.appendChild(fxBadge);
    }
    if (ancestralInfo && ancestralInfo.level >= 2) {
      const lvlBadge = document.createElement("span");
      lvlBadge.className = "item-lvl-badge";
      lvlBadge.title = `Upgrade Level ${ancestralInfo.level}`;
      lvlBadge.textContent = `LVL ${ancestralInfo.level}`;
      lvlBadge.style.borderColor = ancestralInfo.theme.primary;
      lvlBadge.style.color = ancestralInfo.theme.badgeColor;
      preview.appendChild(lvlBadge);
    }

    const name = document.createElement("span");
    name.className = "avatar-item-name";
    name.textContent = item.name;
    const meta = document.createElement("span");
    meta.className = "avatar-item-meta";
    meta.textContent = `#${item.id}`;

    card.append(preview, name, meta);
    card.addEventListener("click", () => equipAvatarInventoryItem(item));
    fragment.appendChild(card);
  });
  avatarInventoryGrid.appendChild(fragment);
  avatarInventoryCount.textContent =
    `${end.toLocaleString()} of ${matches.length.toLocaleString()} items`;
  avatarInventorySentinel.hidden = end >= matches.length;
}

function syncAvatarInventorySelection() {
  const equippedIds = new Set(
    Object.values(plannerState.equipped).map(item => item && String(item.id))
  );
  avatarInventoryGrid.querySelectorAll(".avatar-item-card").forEach(card => {
    card.setAttribute(
      "aria-pressed",
      String(equippedIds.has(card.dataset.itemId))
    );
  });
}

function loadMoreAvatarInventory() {
  const matches = getAvatarInventoryMatches();
  if (avatarInventoryState.visibleLimit < matches.length) {
    appendAvatarInventoryCards(matches);
  }
}

function setupAvatarInventoryObserver() {
  if (!("IntersectionObserver" in window)) return;
  avatarInventoryObserver = new IntersectionObserver(entries => {
    if (entries.some(entry => entry.isIntersecting)) {
      loadMoreAvatarInventory();
    }
  }, {
    rootMargin: "240px 0px",
    scrollMargin: "240px 0px"
  });
  avatarInventoryObserver.observe(avatarInventorySentinel);
}

function createIcon(name) {
  const icon = document.createElement("i");
  icon.className = `ico ico-${name}`;
  return icon;
}

function createWearableIconCanvas(size, item) {
  const canvas = document.createElement("canvas");
  canvas.className = "chip-preview";
  canvas.width = size;
  canvas.height = size;
  if (item) drawAvatarInventoryPreview(canvas, item);
  return canvas;
}

function drawAvatarInventoryPreview(canvas, item) {
  const context = canvas.getContext("2d");
  context.imageSmoothingEnabled = false;
  context.clearRect(0, 0, canvas.width, canvas.height);
  if (item.no_sprite) {
    drawNoSpriteState(context, canvas.width, canvas.height);
    return;
  }
  loadTextureImage(`tilesheets/${item.texture}`)
    .then(image => drawTrimmedWearable(context, image, item))
    .catch(() => drawNoSpriteState(context, canvas.width, canvas.height));
}

/* Small items sit in a corner of their cell. Cut the empty space away and zoom
   by whole pixels, so every card shows its item big and centred. */
const ICON_PROBE_SIZE = 96;
let iconProbe = null;

function drawTrimmedWearable(ctx, img, item) {
  if (!iconProbe) {
    const probe = document.createElement("canvas");
    probe.width = ICON_PROBE_SIZE;
    probe.height = ICON_PROBE_SIZE;
    iconProbe = probe.getContext("2d", { willReadFrequently: true });
  }
  const parts = window.GTWearableCatalog.getIconParts(item, ICON_PROBE_SIZE);
  const originX = Math.min(...parts.map(part => part.dx));
  const originY = Math.min(...parts.map(part => part.dy));
  iconProbe.clearRect(0, 0, ICON_PROBE_SIZE, ICON_PROBE_SIZE);
  parts.forEach(part => {
    drawWearablePart(
      iconProbe,
      img,
      item,
      part,
      part.dx - originX,
      part.dy - originY,
      part.sw,
      part.sh
    );
  });

  const { data } = iconProbe.getImageData(0, 0, ICON_PROBE_SIZE, ICON_PROBE_SIZE);
  let left = ICON_PROBE_SIZE;
  let top = ICON_PROBE_SIZE;
  let right = 0;
  let bottom = 0;
  for (let pixel = 0; pixel < data.length / 4; pixel += 1) {
    if (data[pixel * 4 + 3] < 8) continue;
    const x = pixel % ICON_PROBE_SIZE;
    const y = Math.floor(pixel / ICON_PROBE_SIZE);
    left = Math.min(left, x);
    top = Math.min(top, y);
    right = Math.max(right, x + 1);
    bottom = Math.max(bottom, y + 1);
  }
  const size = ctx.canvas.width;
  if (right <= left) {
    drawNoSpriteState(ctx, size, size);
    return;
  }
  const width = right - left;
  const height = bottom - top;
  const zoom = Math.max(
    1,
    Math.min(4, Math.floor(size / Math.max(width, height)))
  );
  ctx.clearRect(0, 0, size, size);
  ctx.drawImage(
    iconProbe.canvas,
    left,
    top,
    width,
    height,
    Math.floor((size - width * zoom) / 2),
    Math.floor((size - height * zoom) / 2),
    width * zoom,
    height * zoom
  );
}

function getAvatarSlotOrder() {
  return Object.keys(SLOT_ICON_ITEMS);
}

function resolveAvatarActiveTarget() {
  avatarInventoryState.activeTarget =
    window.AvatarInventory.resolveActiveTarget(
      plannerState.equipped,
      getAvatarSlotOrder(),
      avatarInventoryState.activeTarget
    );
  return avatarInventoryState.activeTarget;
}

/* Every change to the outfit ends here, so the canvas, the lists, the
   inspector and the saved draft always show the same set. */
function commitSetChange() {
  resolveAvatarActiveTarget();
  syncAvatarInventorySelection();
  updateEquippedItemsBar();
  refreshActivePositionControls();
  settleAvatarGround();
  fitAvatarZoom();
  renderAvatarCanvas();
  saveDraftSet();
}

function equipAvatarInventoryItem(item) {
  const wasEquipped = window.AvatarInventory.isEquipped(
    plannerState.equipped,
    item
  );
  plannerState.equipped = window.AvatarInventory.equipOrToggle(
    plannerState.equipped,
    item
  );
  avatarInventoryState.activeTarget = wasEquipped
    ? null
    : { slot: item.slot, itemId: Number(item.id) };
  if (!wasEquipped) {
    autoStartWearableAnimation(item);
    setAvatarInspectorTab("item");
  }
  commitSetChange();
}

function unequipAvatarSlot(slotKey) {
  plannerState.equipped[slotKey] = null;
  commitSetChange();
}

function setAvatarInspectorTab(tab, { focus = false } = {}) {
  const allowedTabs = ["item", "look", "export"];
  const nextTab = allowedTabs.includes(tab) ? tab : "item";
  avatarInventoryState.inspectorTab = nextTab;
  avatarInspectorTabs.forEach(button => {
    const selected = button.dataset.inspectorTab === nextTab;
    button.setAttribute("aria-selected", String(selected));
    button.tabIndex = selected ? 0 : -1;
    if (selected && focus) button.focus();
  });
  avatarInspectorPanels.forEach(panel => {
    panel.hidden = panel.dataset.inspectorPanel !== nextTab;
  });
}

function setAvatarWorkspaceTab(tab, { focus = false, reveal = false } = {}) {
  const nextTab = tab === "inspector" ? "inspector" : "wearables";
  avatarInventoryState.workspaceTab = nextTab;
  avatarWorkspaceTabs.forEach(button => {
    const selected = button.dataset.workspaceTab === nextTab;
    button.setAttribute("aria-selected", String(selected));
    button.tabIndex = selected ? 0 : -1;
    if (selected && focus) button.focus();
  });
  const compactLayout = window.matchMedia("(max-width: 1279px)").matches;
  avatarInventoryPane.dataset.workspaceHidden = String(
    compactLayout && nextTab !== "wearables"
  );
  avatarInspectorPane.dataset.workspaceHidden = String(
    compactLayout && nextTab !== "inspector"
  );

  /* On a phone the list scrolls with the page, so jump back to its start. */
  if (reveal && window.matchMedia("(max-width: 899px)").matches) {
    const pane =
      nextTab === "inspector" ? avatarInspectorPane : avatarInventoryPane;
    const stage = avatarCanvasBox.parentElement.getBoundingClientRect();
    if (pane.getBoundingClientRect().top < stage.bottom) {
      pane.scrollIntoView({ block: "start" });
    }
  }
}

function setAvatarSetMenuOpen(open, { restoreFocus = false } = {}) {
  avatarInventoryState.setMenuOpen = Boolean(open);
  if (open) setSavedSetsOpen(false);
  avatarSetMenu.hidden = !avatarInventoryState.setMenuOpen;
  avatarSetMenuToggle.setAttribute(
    "aria-expanded",
    String(avatarInventoryState.setMenuOpen)
  );
  if (restoreFocus) avatarSetMenuToggle.focus();
}

function setSavedSetsOpen(open) {
  if (open) {
    setAvatarSetMenuOpen(false);
    renderSavedSetsPanel();
  }
  avatarSavedSetsPanel.hidden = !open;
  avatarSavedSetsToggle.setAttribute("aria-expanded", String(open));
}

let avatarToastTimer = null;
function showAvatarToast(message, undo = null, isError = false) {
  const [text, undoButton] = avatarToast.children;
  text.textContent = message;
  avatarToast.classList.toggle("error", isError);
  undoButton.hidden = !undo;
  undoButton.onclick = () => {
    avatarToast.hidden = true;
    undo();
  };
  // An open dialog covers the rest of the page, so the toast moves into it.
  (document.querySelector("dialog[open]") || document.body).append(avatarToast);
  avatarToast.hidden = true;
  void avatarToast.offsetWidth; // restart the entrance for back-to-back toasts
  avatarToast.hidden = false;
  clearTimeout(avatarToastTimer);
  avatarToastTimer = setTimeout(() => {
    avatarToast.hidden = true;
  }, undo || isError ? 7000 : 3500);
}

function getActiveEquippedItem() {
  const target = avatarInventoryState.activeTarget;
  return target ? plannerState.equipped[target.slot] : null;
}

function getActiveItemOffset() {
  const target = avatarInventoryState.activeTarget;
  return target
    ? window.AvatarPositioning.getOffset(
      avatarPositionState,
      target.slot,
      target.itemId
    )
    : { x: 0, y: 0 };
}

function commitAvatarPositions(nextState) {
  avatarPositionState = nextState;
  window.AvatarPositioning.save(window.localStorage, avatarPositionState);
  refreshPositionReadout();
  renderAvatarCanvas();
  saveDraftSet();
}

function resetActiveItemPosition() {
  const target = avatarInventoryState.activeTarget;
  if (!target) return;
  commitAvatarPositions(
    window.AvatarPositioning.resetOffset(
      avatarPositionState,
      target.slot,
      target.itemId
    )
  );
}

function refreshPositionReadout() {
  const item = getActiveEquippedItem();
  const offset = getActiveItemOffset();
  const isMoved = Boolean(item) && (offset.x !== 0 || offset.y !== 0);
  avatarMovedNote.hidden = !isMoved;
  if (isMoved) {
    avatarMovedNote.firstElementChild.textContent = `${item.name} digeser`;
  }
  const readout = avatarActivePositionControls.querySelector(
    ".position-readout"
  );
  if (!readout) return;
  readout.textContent = `X ${offset.x}, Y ${offset.y}`;
  avatarActivePositionControls.querySelector(
    "[data-position-reset]"
  ).disabled = !isMoved;
}

function renderActiveItemCard(target, item) {
  if (!item) {
    avatarActiveTarget.innerHTML = `
      <div class="active-item-empty">
        <h4>Belum ada item</h4>
        <p>Pilih item dari Wearables. Nanti posisi sama animasinya bisa kamu atur di sini.</p>
      </div>`;
    return;
  }
  avatarActiveTarget.innerHTML = `
    <div class="active-item">
      <div><h4></h4><p></p></div>
    </div>
    <p class="active-item-hint" hidden></p>
    <button class="sp-btn" type="button">Take off</button>`;
  avatarActiveTarget.firstElementChild.prepend(
    createWearableIconCanvas(128, item)
  );
  avatarActiveTarget.querySelector("h4").textContent = item.name;
  avatarActiveTarget.querySelector(".active-item p").textContent =
    `${target.slot}, #${item.id}`;
  const hint = avatarActiveTarget.querySelector(".active-item-hint");
  hint.hidden = !(item.no_sprite || item.faded);
  hint.textContent = item.no_sprite
    ? "Item ini nggak punya gambar di file game-nya, jadi nggak keliatan di karakter."
    : "Sheet-nya cuma nyimpen versi transparan. Di game tampilannya bisa beda.";
  avatarActiveTarget.querySelector("button").addEventListener("click", () => {
    unequipAvatarSlot(target.slot);
  });
}

function refreshActivePositionControls() {
  const target = resolveAvatarActiveTarget();
  const item = getActiveEquippedItem();
  renderActiveItemCard(target, item);
  refreshActiveSequenceControls();
  updateCanvasDragCursor();
  refreshAvatarExportAvailability();

  const isMovable = Boolean(item) && !item.no_sprite;
  avatarActivePositionControls.parentElement.hidden = !isMovable;
  avatarActivePositionControls.innerHTML = isMovable
    ? `
    <div class="slot-position-controls">
      <div class="position-pad" role="group" aria-label="Move ${target.slot}">
        <button type="button" class="position-btn position-up" data-dx="0" data-dy="-1" aria-label="Move up"><i class="ico ico-up"></i></button>
        <button type="button" class="position-btn position-left" data-dx="-1" data-dy="0" aria-label="Move left"><i class="ico ico-left"></i></button>
        <button type="button" class="position-btn position-reset" data-position-reset title="Put back" aria-label="Put back"><i class="ico ico-reset"></i></button>
        <button type="button" class="position-btn position-right" data-dx="1" data-dy="0" aria-label="Move right"><i class="ico ico-right"></i></button>
        <button type="button" class="position-btn position-down" data-dx="0" data-dy="1" aria-label="Move down"><i class="ico ico-down"></i></button>
      </div>
      <div class="position-info">
        <output class="position-readout"></output>
        Bisa juga langsung digeser di karakternya.
      </div>
    </div>`
    : "";
  avatarActivePositionControls.querySelectorAll("[data-dx]").forEach(button => {
    button.addEventListener("click", () => {
      const current = getActiveItemOffset();
      commitAvatarPositions(
        window.AvatarPositioning.setOffset(
          avatarPositionState,
          target.slot,
          item.id,
          {
            x: current.x + Number(button.dataset.dx),
            y: current.y + Number(button.dataset.dy)
          }
        )
      );
    });
  });
  avatarActivePositionControls
    .querySelector("[data-position-reset]")
    ?.addEventListener("click", resetActiveItemPosition);
  refreshPositionReadout();
}

function refreshActiveSequenceControls() {
  avatarActiveSequenceControls.innerHTML = "";
  const item = getActiveEquippedItem();
  const descriptor = getWearableDescriptor(item);
  avatarActiveSequenceControls.parentElement.hidden = !descriptor;
  if (!descriptor) return;

  const frameCount = window.GTWearableSequence.getFrameCount(descriptor);
  const getVisibleFrame = () =>
    window.GTWearableSequence.getVisibleFrameAtTime(
      getWearablePlayback(item),
      frameCount,
      getAvatarAnimationNowMs()
    );
  const commitPlayback = nextPlayback => {
    wearableSequenceState = window.GTWearableSequence.setPlayback(
      wearableSequenceState,
      getPlaybackKey(item),
      nextPlayback,
      frameCount
    );
    window.GTWearableSequence.saveState(
      window.localStorage,
      wearableSequenceState
    );
    updateActiveSequencePlaybackDisplay();
    renderAvatarCanvas();
  };
  const createIconButton = (className, icon, label) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = className;
    button.setAttribute("aria-label", label);
    button.append(createIcon(icon));
    return button;
  };
  const createStepButton = (className, icon, label, step) => {
    const button = createIconButton(`sequence-step ${className}`, icon, label);
    button.addEventListener("click", () => {
      commitPlayback(
        window.GTWearableSequence.stepPlayback(
          getWearablePlayback(item),
          step,
          getVisibleFrame(),
          frameCount
        )
      );
    });
    return button;
  };

  const controls = document.createElement("div");
  controls.className = "wearable-sequence-controls";

  const toggle = document.createElement("button");
  toggle.type = "button";
  toggle.className = "sequence-playback-toggle";
  toggle.append(createIcon(PLAY_ICON));
  toggle.addEventListener("click", () => {
    commitPlayback(
      window.GTWearableSequence.togglePlayback(
        getWearablePlayback(item),
        getVisibleFrame(),
        frameCount,
        getAvatarAnimationNowMs()
      )
    );
  });
  const previous = createStepButton(
    "sequence-previous", "left", "Previous frame", -1
  );
  const next = createStepButton("sequence-next", "right", "Next frame", 1);

  const slider = document.createElement("input");
  slider.type = "range";
  slider.className = "sequence-frame-slider";
  slider.min = "0";
  slider.max = String(frameCount - 1);
  slider.step = "1";
  slider.setAttribute("aria-label", "Select frame");
  slider.addEventListener("input", () => {
    commitPlayback(
      window.GTWearableSequence.selectFrame(
        getWearablePlayback(item),
        Number(slider.value),
        frameCount
      )
    );
  });

  const counter = document.createElement("output");
  counter.className = "sequence-frame-counter";

  const speed = document.createElement("div");
  speed.className = "sequence-speed-control";
  const speedInput = document.createElement("input");
  speedInput.type = "number";
  speedInput.className = "sequence-speed-input";
  speedInput.min = String(window.GTWearableSequence.MIN_INTERVAL_MS);
  speedInput.max = String(window.GTWearableSequence.MAX_INTERVAL_MS);
  speedInput.step = String(window.GTWearableSequence.INTERVAL_STEP_MS);
  speedInput.setAttribute("aria-label", "Milliseconds per frame");
  const speedUnit = document.createElement("span");
  speedUnit.className = "sequence-speed-unit";
  speedUnit.textContent = "ms";

  const commitInterval = value => {
    commitPlayback(
      window.GTWearableSequence.changeIntervalForVisibleFrame(
        getWearablePlayback(item),
        value,
        getVisibleFrame(),
        frameCount,
        getAvatarAnimationNowMs()
      )
    );
  };
  const commitTypedInterval = () => {
    if (speedInput.value !== "") commitInterval(Number(speedInput.value));
    speedInput.value = String(getWearablePlayback(item).intervalMs);
  };
  const createSpeedButton = (icon, label, step) => {
    const button = createIconButton("sequence-speed-step", icon, label);
    button.addEventListener("click", () => {
      commitInterval(getWearablePlayback(item).intervalMs + step);
    });
    return button;
  };
  speedInput.addEventListener("change", commitTypedInterval);
  speed.append(
    createSpeedButton(
      "minus", "Faster", -window.GTWearableSequence.INTERVAL_STEP_MS
    ),
    speedInput,
    speedUnit,
    createSpeedButton(
      "plus", "Slower", window.GTWearableSequence.INTERVAL_STEP_MS
    )
  );

  controls.append(toggle, previous, slider, next, counter, speed);
  avatarActiveSequenceControls.appendChild(controls);
  updateActiveSequencePlaybackDisplay();
}

function updateActiveSequencePlaybackDisplay() {
  const item = getActiveEquippedItem();
  const descriptor = getWearableDescriptor(item);
  const toggle = avatarActiveSequenceControls.querySelector(
    ".sequence-playback-toggle"
  );
  if (!descriptor || !toggle) return;
  const frameCount = window.GTWearableSequence.getFrameCount(descriptor);
  const playback = getWearablePlayback(item);
  const isPlaying = playback.mode === "playing";
  const visibleFrame = window.GTWearableSequence.getVisibleFrameAtTime(
    playback,
    frameCount,
    getAvatarAnimationNowMs()
  );
  toggle.firstElementChild.className =
    `ico ico-${isPlaying ? PAUSE_ICON : PLAY_ICON}`;
  toggle.setAttribute("aria-label", isPlaying ? "Pause" : "Play");
  avatarActiveSequenceControls.querySelector(".sequence-frame-slider").value =
    String(visibleFrame);
  avatarActiveSequenceControls.querySelector(
    ".sequence-frame-counter"
  ).textContent = `${visibleFrame + 1} / ${frameCount}`;
  const speedInput = avatarActiveSequenceControls.querySelector(
    ".sequence-speed-input"
  );
  if (document.activeElement !== speedInput) {
    speedInput.value = String(playback.intervalMs);
  }
}

function updateEquippedItemsBar() {
  const bar = document.getElementById("equipped-items-bar");
  const activeSlot = avatarInventoryState.activeTarget?.slot;
  const focusedSlot = document.activeElement?.closest(".equipped-slot")
    ?.dataset.slot;
  const slotKeys = getAvatarSlotOrder();

  bar.replaceChildren(...slotKeys.map(slotKey => {
    const item = plannerState.equipped[slotKey];
    const tile = document.createElement("div");
    tile.className = "equipped-slot";
    tile.classList.toggle("is-filled", Boolean(item));
    tile.classList.toggle("is-active", slotKey === activeSlot);
    tile.dataset.slot = slotKey;

    const main = document.createElement("button");
    main.type = "button";
    main.className = "equipped-slot-main";
    main.title = item ? `${slotKey}: ${item.name}` : `Pilih ${slotKey}`;
    const label = document.createElement("span");
    label.textContent = item ? item.name : slotKey;
    main.append(
      createWearableIconCanvas(
        88,
        item || wearableById.get(SLOT_ICON_ITEMS[slotKey])
      ),
      label
    );
    main.addEventListener("click", () => {
      if (item) {
        avatarInventoryState.activeTarget = {
          slot: slotKey,
          itemId: Number(item.id)
        };
        setAvatarInspectorTab("item");
        setAvatarWorkspaceTab("inspector", { reveal: true });
        updateEquippedItemsBar();
        refreshActivePositionControls();
      } else {
        setAvatarInventoryFilter({ slot: slotKey });
        setAvatarWorkspaceTab("wearables", { reveal: true });
      }
    });
    tile.append(main);

    if (item) {
      const removeBtn = document.createElement("button");
      removeBtn.type = "button";
      removeBtn.className = "chip-remove";
      removeBtn.setAttribute("aria-label", `Take off ${item.name}`);
      removeBtn.append(createIcon("x"));
      removeBtn.addEventListener("click", () => unequipAvatarSlot(slotKey));
      tile.append(removeBtn);
    }
    return tile;
  }));

  if (focusedSlot) {
    bar.querySelector(`[data-slot="${focusedSlot}"] .equipped-slot-main`)
      ?.focus({ preventScroll: true });
  }
  const equippedCount = slotKeys.filter(
    slotKey => plannerState.equipped[slotKey]
  ).length;
  document.getElementById("avatar-equipped-count").textContent =
    `${equippedCount}/${slotKeys.length}`;
}

function randomizeAvatarOutfit() {
  const undo = createSetUndo();
  window.GTWearableCatalog.SLOT_CONFIG.forEach(slot => {
    const candidates = (wearablesBySlot[slot.key] || []).filter(
      item => item.randomizable && !item.faded
    );
    if (candidates.length) {
      const item = candidates[Math.floor(Math.random() * candidates.length)];
      plannerState.equipped[slot.key] = item;
      autoStartWearableAnimation(item);
    }
  });
  avatarInventoryState.activeTarget = null;
  commitSetChange();
  showAvatarToast("Set diacak", undo);
}

function resetAvatarOutfit() {
  const undo = createSetUndo();
  window.GTWearableCatalog.SLOT_CONFIG.forEach(slot => {
    plannerState.equipped[slot.key] = null;
  });
  plannerState.skinTone = "White";
  plannerState.skinColorHex = "#f0f0f0";
  plannerState.expression = 0;
  plannerState.isNakedBody = false;
  avatarInventoryState.activeTarget = null;
  refreshAvatarLook();
  commitSetChange();
  showAvatarToast("Set dikosongin", undo);
}

function refreshAvatarLook() {
  document.querySelectorAll(".skin-color-box").forEach(swatch => {
    const selected = swatch.dataset.tone === plannerState.skinTone;
    swatch.classList.toggle("selected", selected);
    swatch.setAttribute("aria-pressed", String(selected));
  });
  document.querySelectorAll(".expr-btn").forEach(button => {
    const selected =
      Number(button.dataset.expressionId) === plannerState.expression;
    button.classList.toggle("active", selected);
    button.setAttribute("aria-pressed", String(selected));
  });
  document
    .getElementById("naked-body-toggle")
    .setAttribute("aria-pressed", String(plannerState.isNakedBody));
  refreshExpressionPreviews();
  renderAvatarCanvas();
  saveDraftSet();
}

// PERFECT CANVAS COMPOSITE ENGINE FOR GROWTOPIA CHARACTER
function renderAvatarCanvas() {
  if (!avatarCanvas) return;
  const ctx = avatarCanvas.getContext("2d");
  if (!ensureAvatarBaseTextures()) return;
  resizeAvatarCanvas();
  renderAvatarCompositeToContext(ctx);
  paintSceneAvatar();
}

/* Wide wings and long mounts from the recipes get a bigger canvas. */
function getAvatarMargin() {
  return window.GTItemRenderer.getFrameMargin(Object.values(plannerState.equipped));
}

function getAvatarFrameSize() {
  return AVATAR_LOGICAL_SIZE + 2 * getAvatarMargin();
}

function resizeAvatarCanvas() {
  const size = getAvatarFrameSize() * AVATAR_SCALE;
  if (avatarCanvas.width === size) return;
  avatarCanvas.width = size;
  avatarCanvas.height = size;
  Object.assign(avatarCanvas.style, {
    width: `${size}px`,
    height: `${size}px`,
    top: `calc(50% - ${size / 2}px)`,
    left: `calc(50% - ${size / 2}px)`
  });
}

function hasWornRecipe(flag) {
  return Object.values(plannerState.equipped)
    .some(item => Boolean(getWornRecipe(item)?.[flag]));
}

/* The item in the hand decides how the arms are held, then anything else that
   does, like a bike with handlebars. */
function getArmAngle(arm) {
  const { equipped } = plannerState;
  const holder = [equipped.Hand, ...Object.values(equipped)]
    .find(item => getWornRecipe(item)?.arms?.[arm] !== undefined);
  if (!holder) return isPunching && arm === "front" ? PUNCH_FRONT_ARM_ANGLE : 0;
  return window.GTItemRenderer.getArmAngle(
    getWornRecipe(holder), arm, getRecipeTime(holder)
  );
}

function drawWithArm(ctx, arm, origin, scale, draw) {
  const angle = arm ? getArmAngle(arm) : 0;
  if (!angle) {
    draw();
    return;
  }
  const shoulder = window.GTItemRenderer.SHOULDERS[arm];
  const x = (origin.x + shoulder.x) * scale;
  const y = (origin.y + shoulder.y) * scale;
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(angle * Math.PI / 180);
  ctx.translate(-x, -y);
  draw();
  ctx.restore();
}

function renderAvatarCompositeToContext(ctx) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.imageSmoothingEnabled = false;
  ctx.clearRect(0, 0, ctx.canvas.width, ctx.canvas.height);
  const margin = getAvatarMargin() * AVATAR_SCALE;
  ctx.translate(margin, margin);
  const backArmInFront = hasWornRecipe("backArmInFront");
  const frontArmInFront = hasWornRecipe("frontArmInFront");

  drawEquippedLayers(ctx, "behind-base");

  if (!backArmInFront) drawBackArm(ctx, plannerState.skinColorHex);
  drawBasePlayerSkin(ctx, plannerState.skinColorHex);
  drawEquippedLayers(ctx, "pre-expression");
  drawPlayerFacialExpression(ctx, getShownExpression(), plannerState.skinColorHex);

  drawEquippedLayers(ctx, "wearable");
  if (backArmInFront) drawBackArm(ctx, plannerState.skinColorHex);
  if (frontArmInFront) drawEquippedLayers(ctx, "hand");
  drawFrontLeftHand(ctx, plannerState.skinColorHex);
  drawEquippedLayers(ctx, "front-arm");
  if (!frontArmInFront) drawEquippedLayers(ctx, "hand");
  drawEquippedLayers(ctx, "front");
  drawEquippedLayers(ctx, "front-fx");
}

function drawEquippedLayers(ctx, phase) {
  const ancestralFx = window.AncestralEffects;
  const nowMs = getAvatarAnimationNowMs();

  if (phase === "front-fx") {
    const artifact = plannerState.equipped.Artifact;
    // An Ancestral with a recipe is already drawn like in the game
    if (
      artifact && !getWornRecipe(artifact)
      && ancestralFx && ancestralFx.parseAncestral(artifact)
    ) {
      const customOffset = window.AvatarPositioning.getOffset(
        avatarPositionState,
        "Artifact",
        artifact.id
      );
      const origin = {
        x: PLAYER_ORIGIN.x + customOffset.x,
        y: PLAYER_ORIGIN.y + customOffset.y
      };
      ancestralFx.drawAncestralFrontLayer(ctx, artifact, origin, AVATAR_SCALE, nowMs);
    }
    return;
  }

  const layers = window.GTWearableCatalog.getRenderLayers(
    plannerState.equipped,
    getWornRecipe
  );
  layers.forEach(slot => {
    if (slot.phase !== phase) return;
    const item = plannerState.equipped[slot.key];
    if (item) {
      const customOffset = window.AvatarPositioning.getOffset(
        avatarPositionState,
        slot.key,
        item.id
      );
      if (getWornRecipe(item)) {
        const origin = {
          x: PLAYER_ORIGIN.x + customOffset.x,
          y: PLAYER_ORIGIN.y + customOffset.y
        };
        drawRecipeLayers(ctx, item, origin, AVATAR_SCALE, { place: slot.part });
        return;
      }
      const isArtifact = slot.key === "Artifact" && ancestralFx;
      if (isArtifact && ancestralFx.parseAncestral(item)) {
        const origin = {
          x: PLAYER_ORIGIN.x + customOffset.x,
          y: PLAYER_ORIGIN.y + customOffset.y
        };
        ancestralFx.drawAncestralBackLayer(ctx, item, origin, AVATAR_SCALE, nowMs);
        return;
      }
      const bobY = isArtifact ? ancestralFx.getArtifactBobOffsetY(nowMs) : 0;
      const origin = {
        x: PLAYER_ORIGIN.x + customOffset.x,
        y: PLAYER_ORIGIN.y + customOffset.y + bobY
      };
      drawLayerItemTile(ctx, item, origin, slot.part);
    }
  });
}

function ensureAvatarBaseTextures() {
  const paths = Object.values(AVATAR_BASE_TEXTURE_PATHS);
  const allReady = paths.every(path => {
    const image = textureImageCache[path];
    return image && image.complete && image.naturalWidth > 0;
  });
  if (allReady) return true;

  if (!avatarBaseLoadPromise) {
    avatarBaseLoadPromise = Promise.all(paths.map(loadTextureImage))
      .then(() => {
        avatarBaseLoadPromise = null;
        renderAvatarCanvas();
        refreshExpressionPreviews();
      })
      .catch(error => {
        avatarBaseLoadPromise = null;
        paths.forEach(path => {
          delete textureImageCache[path];
          delete textureImagePromises[path];
        });
        console.error("Gagal memuat base character:", error);
      });
  }
  return false;
}

function hexToRgb(hex) {
  let c = hex.replace("#", "");
  if (c.length === 3) c = c.split("").map(x => x + x).join("");
  const num = parseInt(c, 16);
  return { r: (num >> 16) & 255, g: (num >> 8) & 255, b: num & 255 };
}

function tintTile(img, sx, sy, sw, sh, colorHex, flatShade) {
  const tempCanvas = document.createElement("canvas");
  tempCanvas.width = sw;
  tempCanvas.height = sh;
  const tCtx = tempCanvas.getContext("2d", { willReadFrequently: true });
  tCtx.imageSmoothingEnabled = false;

  tCtx.drawImage(img, sx, sy, sw, sh, 0, 0, sw, sh);
  const imgData = tCtx.getImageData(0, 0, sw, sh);
  const data = imgData.data;
  const rgb = hexToRgb(colorHex);

  for (let i = 0; i < data.length; i += 4) {
    if (data[i + 3] > 0) {
      if (flatShade) data[i] = data[i + 1] = data[i + 2] = flatShade;
      // Multiply blend mode: (base / 255) * target
      data[i]     = Math.min(255, Math.floor((data[i] / 255.0) * rgb.r));
      data[i + 1] = Math.min(255, Math.floor((data[i + 1] / 255.0) * rgb.g));
      data[i + 2] = Math.min(255, Math.floor((data[i + 2] / 255.0) * rgb.b));
    }
  }
  tCtx.putImageData(imgData, 0, 0);
  return tempCanvas;
}

function createExpressionPreviewPng(expressionId) {
  const preview = document.createElement("canvas");
  preview.width = 32;
  preview.height = 16; // the head only
  const head = textureImageCache[AVATAR_BASE_TEXTURE_PATHS.headUtuh];
  const face = textureImageCache[AVATAR_BASE_TEXTURE_PATHS.expression];
  if (head?.naturalWidth && face?.naturalWidth) {
    const context = preview.getContext("2d");
    const coord = getAvatarExpressionCoord(expressionId);
    const colorHex = plannerState.skinColorHex;
    context.drawImage(tintTile(head, 0, 0, 32, 32, colorHex), 0, 0);
    context.drawImage(
      window.AvatarTint.createFaceTile(face, coord.x, coord.y, colorHex),
      0,
      0
    );
  }
  return preview.toDataURL("image/png");
}

function refreshExpressionPreviews() {
  document.querySelectorAll(".expr-btn").forEach(button => {
    const id = Number(button.dataset.expressionId);
    const preview = button.querySelector(".expr-preview");
    if (preview) preview.src = createExpressionPreviewPng(id);
  });
}

// The worn shirt's sleeve lies on the arm itself, so it moves with the arm.
function createArmTile(image, colorHex, arm) {
  const tile = tintTile(image, 0, 0, 32, 32, colorHex);
  const context = tile.getContext("2d");
  const sheet = textureImageCache[AVATAR_BASE_TEXTURE_PATHS.sleeve];
  window.ShirtSleeves.getSleeveLayers(plannerState.equipped.Shirt, arm)
    .forEach(({ sx, sy, dx, dy, color }) => {
      context.drawImage(tintTile(sheet, sx, sy, 32, 32, color), dx, dy);
    });
  return tile;
}

// Punch pose
let isPunching = false;
let isFistHeldOut = false; // still pictures show the fist at its biggest

function setAvatarPose(pose) {
  isPunching = pose === "punch";
  window.GTItemRenderer.setPose(pose);
  avatarPunchToggle.setAttribute("aria-pressed", String(isPunching));
  Object.values(plannerState.equipped).forEach(autoStartWearableAnimation);
  refreshActivePositionControls();
  fitAvatarZoom();
  renderAvatarCanvas();
}

function isFistShown() {
  return isPunching &&
    !Object.values(plannerState.equipped).some(window.GTItemRenderer.hasOwnPunch);
}

/* An expression the user picked stays, only the normal face changes. */
function getShownExpression() {
  return isPunching && plannerState.expression === 0
    ? PUNCH_EXPRESSION
    : plannerState.expression;
}

function drawFist(ctx, colorHex) {
  const image = textureImageCache[AVATAR_BASE_TEXTURE_PATHS.fist];
  const { width, height, skinCell, loopMs, minScale, maxScale } = FIST;
  const progress = isFistHeldOut ? 1 : (getAvatarAnimationNowMs() % loopMs) / loopMs;
  const scale = AVATAR_SCALE * (minScale + (maxScale - minScale) * progress);
  const shoulder = window.GTItemRenderer.SHOULDERS.back;
  ctx.save();
  ctx.translate(
    (PLAYER_ORIGIN.x + shoulder.x) * AVATAR_SCALE,
    (PLAYER_ORIGIN.y + shoulder.y) * AVATAR_SCALE
  );
  ctx.rotate(-Math.PI / 2); // the arm hangs down on the sheet
  [
    { cell: skinCell, color: colorHex },
    ...window.ShirtSleeves.getFistSleeveLayers(plannerState.equipped.Shirt)
  ].forEach(({ cell, color }) => {
    ctx.drawImage(
      tintTile(image, cell * width, 0, width, height, color),
      -width / 2 * scale, 0, width * scale, height * scale
    );
  });
  ctx.restore();
}

function withFistHeldOut(draw) {
  isFistHeldOut = true;
  renderAvatarCanvas();
  try {
    return draw();
  } finally {
    isFistHeldOut = false;
    renderAvatarCanvas();
  }
}

// 1. Tangan Kanan (back hand), with what it holds
function drawBackArm(ctx, colorHex) {
  const tanganKananImg = textureImageCache[AVATAR_BASE_TEXTURE_PATHS.tanganKanan];
  if (isFistShown()) {
    drawFist(ctx, colorHex);
  } else if (tanganKananImg) {
    const tinted = createArmTile(tanganKananImg, colorHex, "back");
    const size = 32 * AVATAR_SCALE;
    drawWithArm(ctx, "back", PLAYER_ORIGIN, AVATAR_SCALE, () => {
      ctx.drawImage(
        tinted,
        0,
        0,
        32,
        32,
        PLAYER_ORIGIN.x * AVATAR_SCALE,
        PLAYER_ORIGIN.y * AVATAR_SCALE,
        size,
        size
      );
    });
  }
  drawEquippedLayers(ctx, "behind-body");
}

function drawBasePlayerSkin(ctx, colorHex) {
  const dx = PLAYER_ORIGIN.x * AVATAR_SCALE;
  const dy = PLAYER_ORIGIN.y * AVATAR_SCALE;
  const size = 32 * AVATAR_SCALE;
  const hasLegs = !hasWornRecipe("hideLegs"); // some mounts and tails replace them

  // 2. Kaki Kiri
  const kakiKiriImg = textureImageCache[AVATAR_BASE_TEXTURE_PATHS.kakiKiri];
  if (hasLegs && kakiKiriImg) {
    const tinted = tintTile(kakiKiriImg, 0, 0, 32, 32, colorHex);
    ctx.drawImage(tinted, 0, 0, 32, 32, dx, dy, size, size);
  }

  // 3. Kaki Kanan
  const kakiKananImg = textureImageCache[AVATAR_BASE_TEXTURE_PATHS.kakiKanan];
  if (hasLegs && kakiKananImg) {
    const tinted = tintTile(kakiKananImg, 0, 0, 32, 32, colorHex);
    ctx.drawImage(tinted, 0, 0, 32, 32, dx, dy, size, size);
  }

  // 4. Body (Naked Body or Default Body)
  const bodyPath = plannerState.isNakedBody
    ? AVATAR_BASE_TEXTURE_PATHS.bodyNaked
    : AVATAR_BASE_TEXTURE_PATHS.bodyDefault;
  const bodyImage = textureImageCache[bodyPath] || textureImageCache[AVATAR_BASE_TEXTURE_PATHS.body];
  if (bodyImage) {
    const tintedBody = tintTile(bodyImage, 0, 0, 32, 32, colorHex);
    ctx.drawImage(tintedBody, 0, 0, 32, 32, dx, dy, size, size);
  }

  // 5. Head. The face goes on later: drawPlayerFacialExpression
  const headImage =
    textureImageCache[AVATAR_BASE_TEXTURE_PATHS.headUtuh] ||
    textureImageCache[AVATAR_BASE_TEXTURE_PATHS.head];
  if (headImage) {
    const tintedHead = tintTile(headImage, 0, 0, 32, 32, colorHex);
    ctx.drawImage(tintedHead, 0, 0, 32, 32, dx, dy, size, size);
  }
}

function drawFrontLeftHand(ctx, colorHex) {
  const handImage =
    textureImageCache[AVATAR_BASE_TEXTURE_PATHS.tanganKiri] ||
    textureImageCache[AVATAR_BASE_TEXTURE_PATHS.frontLeftHand];
  if (handImage) {
    const tintedHand = createArmTile(handImage, colorHex, "front");
    drawWithArm(ctx, "front", PLAYER_ORIGIN, AVATAR_SCALE, () => {
      ctx.drawImage(
        tintedHand,
        0,
        0,
        32,
        32,
        PLAYER_ORIGIN.x * AVATAR_SCALE,
        PLAYER_ORIGIN.y * AVATAR_SCALE,
        32 * AVATAR_SCALE,
        32 * AVATAR_SCALE
      );
    });
  }
}

function drawPlayerFacialExpression(ctx, expId, colorHex) {
  const img = textureImageCache[AVATAR_BASE_TEXTURE_PATHS.expression];
  const coord = getAvatarExpressionCoord(expId);
  const tintedExpression = window.AvatarTint.createFaceTile(
    img, coord.x, coord.y, colorHex
  );
  ctx.drawImage(
    tintedExpression,
    0,
    0,
    32,
    32,
    PLAYER_ORIGIN.x * AVATAR_SCALE,
    PLAYER_ORIGIN.y * AVATAR_SCALE,
    32 * AVATAR_SCALE,
    32 * AVATAR_SCALE
  );
}

function getAvatarExpressionCoord(expId) {
  const eyeMap = [
    { x: 0, y: 0 },    // Normal
    { x: 0, y: 32 },   // Happy / Smile
    { x: 128, y: 32 }, // Angry / Mad
    { x: 96, y: 32 },  // Surprised / OMG
    { x: 128, y: 64 }, // Wink
    { x: 64, y: 64 },  // Sleeping
    { x: 192, y: 64 }, // Derp / Troll
    { x: 128, y: 0 }   // Punching, only in the punch pose
  ];

  return eyeMap[expId] || { x: 0, y: 0 };
}

function getRecipeSheetPaths(recipe) {
  return window.GTItemRenderer.getSheets(recipe)
    .map(name => `tilesheets/${name}.png`);
}

/* Draws an item by its game recipe. Waits for all of its sheets, so half an
   item never shows. */
function drawRecipeLayers(
  ctx,
  item,
  origin,
  scale,
  { place, time = getRecipeTime(item), arms } = {}
) {
  const recipe = getWornRecipe(item);
  const paths = getRecipeSheetPaths(recipe);
  if (paths.some(path => !textureImageCache[path]?.naturalWidth)) {
    Promise.all(paths.map(loadTextureImage))
      .then(() => renderAvatarCanvas())
      .catch(() => {});
    return;
  }
  window.GTItemRenderer.drawLayers(
    ctx,
    recipe.layers.filter(layer => !place || layer.at === place),
    {
      origin,
      scale,
      time,
      arms: arms || { front: getArmAngle("front"), back: getArmAngle("back") },
      getSprite: getRecipeSprite
    }
  );
}

/* Cut out first: a turned sprite would pick up its neighbours on the sheet. */
function getRecipeSprite(layer, [x, y]) {
  const image = textureImageCache[`tilesheets/${layer.sheet}.png`];
  const [width, height] = layer.size;
  const color = layer.tint ? getRecipeColor(layer.tint) : "";
  const key = `${layer.sheet}:${x}:${y}:${width}x${height}:${color}`;
  if (!dyedTileCache.has(key)) {
    dyedTileCache.set(key, color
      ? tintTile(image, x, y, width, height, color)
      : cropTile(image, x, y, width, height));
  }
  return dyedTileCache.get(key);
}

function cropTile(image, x, y, width, height) {
  const tile = document.createElement("canvas");
  tile.width = width;
  tile.height = height;
  tile.getContext("2d")
    .drawImage(image, x, y, width, height, 0, 0, width, height);
  return tile;
}

function getRecipeColor(tint) {
  if (Array.isArray(tint)) {
    return `#${tint.slice(0, 3)
      .map(value => value.toString(16).padStart(2, "0")).join("")}`;
  }
  const pantsColor = tint === "SKIN"
    ? null
    : plannerState.equipped.Pants?.tints?.[0];
  return pantsColor || plannerState.skinColorHex;
}

function drawLayerItemTile(ctx, item, origin, layerPart) {
  if (!item || !item.texture) return;
  const texturePath = `tilesheets/${item.texture}`;
  const img = textureImageCache[texturePath];

  if (!img || !img.complete || img.naturalWidth === 0) {
    loadTextureImage(texturePath)
      .then(() => renderAvatarCanvas())
      .catch(() => {});
    return;
  }

  try {
    getCurrentDrawPlan(item).forEach(frame => {
      drawWearableParts(ctx, img, item, origin, AVATAR_SCALE, frame, layerPart);
    });
  } catch (error) {
    if (!avatarSequenceFailures.has(Number(item.id))) {
      avatarSequenceFailures.add(Number(item.id));
      console.warn(`Wearable #${item.id} sequence skipped safely:`, error);
    }
  }
}

function getCurrentDrawPlan(item) {
  const descriptor = getWearableDescriptor(item);
  if (!descriptor) return [{ dx: 0, dy: 0, role: "static" }];
  const playback = getWearablePlayback(item);
  const visibleFrame = window.GTWearableSequence.getVisibleFrameAtTime(
    playback,
    window.GTWearableSequence.getFrameCount(descriptor),
    getAvatarAnimationNowMs()
  );
  return window.GTWearableSequence.resolveDrawPlan(
    descriptor,
    { ...playback, mode: "paused", frame: visibleFrame },
    0
  );
}

/* Preview, layer export and sequence export all draw through here, so an item
   sits in the same place in every one of them. */
function drawWearableParts(ctx, img, item, origin, scale, frame, layerPart) {
  window.GTWearableCatalog.getWearableParts(item, frame).forEach(part => {
    if (layerPart && part.back !== (layerPart === "back")) return;
    const arm = item.slot === "Hand" ? (part.back ? "back" : "front") : null;
    drawWithArm(ctx, arm, origin, scale, () => {
      drawWearablePart(
        ctx,
        img,
        item,
        part,
        (origin.x + part.dx) * scale,
        (origin.y + part.dy) * scale,
        part.sw * scale,
        part.sh * scale
      );
    });
  });
}

function drawWearableIcon(ctx, img, item, drawPlan = [{ dx: 0, dy: 0 }]) {
  const size = ctx.canvas.width;
  ctx.clearRect(0, 0, size, size);
  drawPlan.forEach(frame => {
    window.GTWearableCatalog.getIconParts(item, size, frame).forEach(part => {
      drawWearablePart(ctx, img, item, part, part.x, part.y, part.w, part.h);
    });
  });
}

const dyedTileCache = new Map();

function drawWearablePart(ctx, img, item, part, dx, dy, dw, dh) {
  const { sx, sy, sw, sh, tint } = part;
  assertWearableSourceRect(img, sx, sy, sw, sh, item.id);
  if (!tint) {
    ctx.drawImage(img, sx, sy, sw, sh, dx, dy, dw, dh);
    return;
  }
  const key = `${item.texture}:${sx}:${sy}:${tint}`;
  if (!dyedTileCache.has(key)) {
    dyedTileCache.set(key, tintTile(img, sx, sy, sw, sh, tint));
  }
  ctx.drawImage(dyedTileCache.get(key), 0, 0, sw, sh, dx, dy, dw, dh);
}

function assertWearableSourceRect(img, sx, sy, sw, sh, itemId) {
  if (
    sx < 0 ||
    sy < 0 ||
    sx + sw > img.naturalWidth ||
    sy + sh > img.naturalHeight
  ) {
    throw new RangeError(`Wearable #${itemId} source frame is outside texture bounds`);
  }
}

// Live Preview Stage: zoom, backdrop and ground
const MIN_AVATAR_ZOOM = 0.5;
const MAX_AVATAR_ZOOM = 3;
const MAX_AVATAR_FIT_ZOOM = 1.75;
const AVATAR_ZOOM_STEP = 0.25; // whole screen pixels per sprite pixel
const BACKDROP_STORAGE_KEY = "gt-set-planner:backdrop";
let avatarZoomLevel = 1;
let isAvatarZoomFitted = true;

function setAvatarZoom(level) {
  avatarZoomLevel = Math.max(
    MIN_AVATAR_ZOOM,
    Math.min(MAX_AVATAR_ZOOM, level)
  );
  avatarCanvasBox.style.setProperty("--zoom", avatarZoomLevel);
  document.getElementById("avatar-zoom-out").disabled =
    avatarZoomLevel === MIN_AVATAR_ZOOM;
  document.getElementById("avatar-zoom-in").disabled =
    avatarZoomLevel === MAX_AVATAR_ZOOM;
}

function getWornBoxes(item) {
  const recipe = getWornRecipe(item);
  if (recipe) return [recipe.box];
  return window.GTWearableCatalog.getWearableParts(item)
    .map(({ dx, dy, sw, sh }) => [dx, dy, dx + sw, dy + sh]);
}

/* Biggest zoom that still shows the whole set, until the user picks their own. */
function fitAvatarZoom() {
  const { clientWidth, clientHeight } = avatarCanvasBox;
  if (!isAvatarZoomFitted || !clientWidth) return;
  const center = AVATAR_LOGICAL_SIZE / 2;
  let reachX = 22;
  let reachY = 22;
  Object.entries(plannerState.equipped).forEach(([slotKey, item]) => {
    if (!item || item.no_sprite) return;
    const offset = window.AvatarPositioning.getOffset(
      avatarPositionState,
      slotKey,
      item.id
    );
    getWornBoxes(item).forEach(([x0, y0, x1, y1]) => {
      const left = PLAYER_ORIGIN.x + offset.x - center;
      const top = PLAYER_ORIGIN.y + offset.y - center;
      reachX = Math.max(reachX, -left - x0, left + x1);
      reachY = Math.max(reachY, -top - y0, top + y1);
    });
  });
  if (isFistShown()) {
    reachX = Math.max(
      reachX,
      PLAYER_ORIGIN.x + window.GTItemRenderer.SHOULDERS.back.x +
        FIST.height * FIST.maxScale - center
    );
  }
  const zoom = Math.min(
    clientWidth / 2 / reachX / AVATAR_SCALE,
    clientHeight / 2 / reachY / AVATAR_SCALE,
    MAX_AVATAR_FIT_ZOOM
  );
  setAvatarZoom(Math.floor(zoom / AVATAR_ZOOM_STEP) * AVATAR_ZOOM_STEP);
}

/* Mounts reach below the soles of the character. */
function settleAvatarGround() {
  const item = plannerState.equipped.Feet;
  const recipe = getWornRecipe(item);
  const boxes = item && !item.no_sprite && !recipe ? getWornBoxes(item) : [];
  avatarCanvasBox.style.setProperty(
    "--ground-drop",
    Math.max(0, recipe?.lift || 0, ...boxes.map(([, , , bottom]) => bottom - 32))
  );
}

function setAvatarBackdrop(name) {
  avatarCanvasBox.dataset.backdrop = name;
  avatarCanvasBox.querySelectorAll("[data-backdrop]").forEach(button => {
    button.setAttribute(
      "aria-pressed",
      String(button.dataset.backdrop === name)
    );
  });
}

function setupAvatarStage() {
  const zoomBy = step => {
    isAvatarZoomFitted = false;
    setAvatarZoom(avatarZoomLevel + step);
  };
  document
    .getElementById("avatar-zoom-in")
    .addEventListener("click", () => zoomBy(AVATAR_ZOOM_STEP));
  document
    .getElementById("avatar-zoom-out")
    .addEventListener("click", () => zoomBy(-AVATAR_ZOOM_STEP));
  document.getElementById("avatar-zoom-reset").addEventListener("click", () => {
    isAvatarZoomFitted = true;
    fitAvatarZoom();
  });
  let wheelTravel = 0;
  avatarCanvasBox.addEventListener(
    "wheel",
    event => {
      event.preventDefault();
      wheelTravel += event.deltaY;
      if (Math.abs(wheelTravel) < 50) return;
      zoomBy(wheelTravel < 0 ? AVATAR_ZOOM_STEP : -AVATAR_ZOOM_STEP);
      wheelTravel = 0;
    },
    { passive: false }
  );
  new ResizeObserver(fitAvatarZoom).observe(avatarCanvasBox);

  const backdropButtons = Array.from(
    avatarCanvasBox.querySelectorAll("[data-backdrop]")
  );
  backdropButtons.forEach(button => {
    button.addEventListener("click", () => {
      setAvatarBackdrop(button.dataset.backdrop);
      try {
        localStorage.setItem(BACKDROP_STORAGE_KEY, button.dataset.backdrop);
      } catch {}
    });
  });
  let savedBackdrop = null;
  try {
    savedBackdrop = localStorage.getItem(BACKDROP_STORAGE_KEY);
  } catch {}
  setAvatarBackdrop(
    backdropButtons.some(button => button.dataset.backdrop === savedBackdrop)
      ? savedBackdrop
      : "night"
  );

  loadTextureImage("tilesheets/tiles_switch1.png").then(image => {
    [["--ground-top", 32], ["--ground-fill", 0]].forEach(([name, sx]) => {
      const tile = document.createElement("canvas");
      tile.width = 32;
      tile.height = 32;
      tile.getContext("2d").drawImage(image, sx, 0, 32, 32, 0, 0, 32, 32);
      document.documentElement.style.setProperty(
        name,
        `url("${tile.toDataURL()}")`
      );
    });
  }).catch(() => {});

  avatarMovedNote
    .querySelector("button")
    .addEventListener("click", resetActiveItemPosition);
}

// Canvas Drag-to-Position System
const DRAG_DEAD_ZONE_PX = 4;

function updateCanvasDragCursor() {
  const item = getActiveEquippedItem();
  avatarCanvas.classList.toggle("drag-ready", Boolean(item) && !item.no_sprite);
}

function setupCanvasDrag() {
  let drag = null;

  avatarCanvas.addEventListener("pointerdown", event => {
    if (
      event.button !== 0 ||
      !avatarCanvas.classList.contains("drag-ready")
    ) {
      return;
    }
    avatarCanvas.setPointerCapture(event.pointerId);
    drag = {
      x: event.clientX,
      y: event.clientY,
      target: avatarInventoryState.activeTarget,
      offset: getActiveItemOffset(),
      hasMoved: false
    };
  });

  avatarCanvas.addEventListener("pointermove", event => {
    if (!drag) return;
    const deltaX = event.clientX - drag.x;
    const deltaY = event.clientY - drag.y;
    if (!drag.hasMoved && Math.hypot(deltaX, deltaY) < DRAG_DEAD_ZONE_PX) {
      return;
    }
    drag.hasMoved = true;
    avatarCanvas.classList.add("drag-active");
    avatarCanvasBox.classList.add("canvas-dragging");
    const pixelSize = AVATAR_SCALE * avatarZoomLevel;
    avatarPositionState = window.AvatarPositioning.setOffset(
      avatarPositionState,
      drag.target.slot,
      drag.target.itemId,
      {
        x: drag.offset.x + Math.round(deltaX / pixelSize),
        y: drag.offset.y + Math.round(deltaY / pixelSize)
      }
    );
    refreshPositionReadout();
    renderAvatarCanvas();
  });

  const endDrag = () => {
    if (!drag) return;
    const { hasMoved } = drag;
    drag = null;
    avatarCanvas.classList.remove("drag-active");
    avatarCanvasBox.classList.remove("canvas-dragging");
    if (hasMoved) commitAvatarPositions(avatarPositionState);
  };
  avatarCanvas.addEventListener("pointerup", endDrag);
  avatarCanvas.addEventListener("pointercancel", endDrag);
}

function getExportScaleFactor() {
  const val = avatarExportScaleSelect ? avatarExportScaleSelect.value : "1";
  return Math.max(1, parseInt(val, 10) || 1);
}

function downloadAvatarPNG() {
  const scaleFactor = getExportScaleFactor();
  let sourceCanvas = avatarCanvas;
  if (scaleFactor > 1) {
    const upscaled = document.createElement("canvas");
    upscaled.width = avatarCanvas.width * scaleFactor;
    upscaled.height = avatarCanvas.height * scaleFactor;
    const ctx = upscaled.getContext("2d");
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(avatarCanvas, 0, 0, upscaled.width, upscaled.height);
    sourceCanvas = upscaled;
  }
  const link = document.createElement("a");
  const pngScale = scaleFactor > 1 ? ` ${scaleFactor}x` : "";
  link.download = `${getExportName()}${pngScale}.png`;
  link.href = sourceCanvas.toDataURL("image/png");
  document.body.appendChild(link);
  link.click();
  setTimeout(() => {
    if (link.parentNode) link.parentNode.removeChild(link);
  }, 1000);
  if (avatarExportStatus) {
    avatarExportStatus.classList.remove("error");
    avatarExportStatus.textContent = `Set PNG exported (${sourceCanvas.width}×${sourceCanvas.height} px, ${scaleFactor}x Scale).`;
  }
}

// ─── Export Name Helper ─────────────────────────────────────────────────────
function getExportName() {
  const raw = (plannerState.setName || "").trim();
  return raw.length > 0 ? raw : "Avatar Set";
}

// ─── Set data: saved sets, set files, undo and the draft all share this ─────
const SAVED_SETS_KEY = "gt-saved-sets";
const SAVED_SETS_MAX = 20;
const DRAFT_SET_KEY = "gt-set-planner:draft:v1";

function snapshotSet() {
  const equipped = {};
  Object.entries(plannerState.equipped).forEach(([slotKey, item]) => {
    if (!item) return;
    equipped[slotKey] = { id: Number(item.id), name: String(item.name) };
    const position = window.AvatarPositioning.getOffset(
      avatarPositionState,
      slotKey,
      item.id
    );
    if (position.x || position.y) equipped[slotKey].position = position;
  });
  return {
    name: plannerState.setName,
    skinTone: plannerState.skinTone,
    skinColorHex: plannerState.skinColorHex,
    expression: plannerState.expression,
    isNakedBody: plannerState.isNakedBody,
    equipped
  };
}

/* Puts a set on the character. Returns the items that no longer exist. */
function applySet(set) {
  const notFound = [];
  if (set.skinTone && /^#[0-9a-f]{6}$/i.test(set.skinColorHex)) {
    plannerState.skinTone = String(set.skinTone);
    plannerState.skinColorHex = set.skinColorHex;
  }
  plannerState.expression = EXPRESSIONS.some(({ id }) => id === set.expression)
    ? set.expression
    : 0;
  plannerState.isNakedBody = set.isNakedBody === true;
  plannerState.setName = String(set.name || "").slice(0, 48);
  avatarSetNameInput.value = plannerState.setName;

  window.GTWearableCatalog.SLOT_CONFIG.forEach(({ key }) => {
    const saved = set.equipped?.[key];
    const item = saved?.id ? wearableById.get(Number(saved.id)) : null;
    plannerState.equipped[key] = item?.slot === key ? item : null;
    if (!plannerState.equipped[key]) {
      if (saved?.id) notFound.push(String(saved.name || `#${saved.id}`));
      return;
    }
    autoStartWearableAnimation(item);
    avatarPositionState = saved.position
      ? window.AvatarPositioning.setOffset(
        avatarPositionState,
        key,
        item.id,
        saved.position
      )
      : window.AvatarPositioning.resetOffset(avatarPositionState, key, item.id);
  });
  window.AvatarPositioning.save(window.localStorage, avatarPositionState);

  avatarInventoryState.activeTarget = null;
  refreshAvatarLook();
  commitSetChange();
  return notFound;
}

function createSetUndo() {
  const set = snapshotSet();
  const positions = avatarPositionState;
  return () => {
    avatarPositionState = positions;
    applySet(set);
  };
}

/* The set on screen survives a reload. Skipped while the catalog is missing,
   otherwise a failed download would wipe the draft. */
function saveDraftSet() {
  if (!wearableById.size) return;
  try {
    localStorage.setItem(DRAFT_SET_KEY, JSON.stringify(snapshotSet()));
  } catch {}
}

function restoreDraftSet() {
  let draft = null;
  try {
    draft = JSON.parse(localStorage.getItem(DRAFT_SET_KEY));
  } catch {}
  applySet(wearableById.size && draft ? draft : snapshotSet());
}

/* The middle 64 × 64 pixels of the set at their real size. */
function captureAvatarThumbnail() {
  const thumbnail = document.createElement("canvas");
  thumbnail.width = 64;
  thumbnail.height = 64;
  const context = thumbnail.getContext("2d");
  context.imageSmoothingEnabled = false;
  const edge = (avatarCanvas.width - 256) / 2;
  context.drawImage(avatarCanvas, edge, edge, 256, 256, 0, 0, 64, 64);
  return thumbnail.toDataURL("image/png");
}

function loadSavedSetsFromStorage() {
  try {
    const sets = JSON.parse(localStorage.getItem(SAVED_SETS_KEY) || "[]");
    return Array.isArray(sets) ? sets : [];
  } catch {
    return [];
  }
}

function writeSavedSetsToStorage(sets) {
  try {
    localStorage.setItem(SAVED_SETS_KEY, JSON.stringify(sets));
  } catch {
    showAvatarToast("Gagal nyimpen, storage browser-nya penuh", null, true);
    return false;
  }
  renderSavedSetsPanel();
  return true;
}

function saveSetToCache() {
  const previous = loadSavedSetsFromStorage();
  const entry = {
    ...snapshotSet(),
    id: `${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
    name: getExportName(),
    thumbnail: withFistHeldOut(captureAvatarThumbnail),
    savedAt: new Date().toISOString()
  };
  const sets = [entry, ...previous];
  const dropped = sets.splice(SAVED_SETS_MAX);
  if (!writeSavedSetsToStorage(sets)) return;
  if (dropped.length) {
    showAvatarToast(
      `"${entry.name}" kesimpen. Maksimal ${SAVED_SETS_MAX}, jadi "${dropped[0].name}" kehapus`,
      () => writeSavedSetsToStorage(previous)
    );
  } else {
    showAvatarToast(`"${entry.name}" kesimpen`);
  }
}

function deleteSavedSet(entry) {
  const previous = loadSavedSetsFromStorage();
  writeSavedSetsToStorage(previous.filter(({ id }) => id !== entry.id));
  showAvatarToast(`"${entry.name}" dihapus`, () => {
    writeSavedSetsToStorage(previous);
  });
}

function loadSetFromCache(entry) {
  const undo = createSetUndo();
  const notFound = applySet(entry);
  setSavedSetsOpen(false);
  showAvatarToast(describeLoadedSet(entry.name, notFound), undo);
}

function describeLoadedSet(name, notFound) {
  const opened = name ? `"${name}" kebuka` : "Set kebuka";
  return notFound.length
    ? `${opened}, tapi ini nggak ketemu: ${notFound.join(", ")}`
    : opened;
}

function renderSavedSetsPanel() {
  const sets = loadSavedSetsFromStorage();
  const list = document.getElementById("saved-sets-list");
  document.getElementById("saved-sets-count").textContent = sets.length;
  if (!sets.length) {
    list.innerHTML =
      '<p class="saved-sets-empty">Belum ada set yang disimpen. Pencet Save buat nyimpen yang lagi kamu bikin.</p>';
    return;
  }
  list.replaceChildren(...sets.map(entry => {
    const row = document.createElement("div");
    row.className = "saved-set-entry";
    row.innerHTML = `
      <button type="button" class="saved-set-load"><img alt="" width="64" height="64"><span><strong></strong><small></small></span></button>
      <button type="button" class="saved-set-delete"><i class="ico ico-trash"></i></button>`;
    const savedAt = new Date(entry.savedAt).toLocaleString("id-ID", {
      day: "numeric",
      month: "short",
      hour: "2-digit",
      minute: "2-digit"
    });
    const itemCount = Object.keys(entry.equipped || {}).length;
    if (entry.thumbnail) row.querySelector("img").src = entry.thumbnail;
    row.querySelector("strong").textContent = entry.name;
    row.querySelector("small").textContent = `${itemCount} item, ${savedAt}`;
    const [loadButton, deleteButton] = row.children;
    loadButton.addEventListener("click", () => loadSetFromCache(entry));
    deleteButton.setAttribute("aria-label", `Delete ${entry.name}`);
    deleteButton.addEventListener("click", () => deleteSavedSet(entry));
    return row;
  }));
}

function exportSetJSON() {
  const json = JSON.stringify({ version: 1, ...snapshotSet() }, null, 2) + "\n";
  const url = URL.createObjectURL(
    new Blob([json], { type: "application/json" })
  );
  const link = document.createElement("a");
  link.href = url;
  link.download = `${getExportName()}.json`;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 0);
  showAvatarToast(`"${link.download}" ke-download`);
}

async function importSetJSON(event) {
  const file = event.target.files?.[0];
  if (!file) return;
  try {
    const set = JSON.parse(await file.text());
    if (!set || set.version !== 1) throw new Error("Unsupported set file");
    const undo = createSetUndo();
    showAvatarToast(describeLoadedSet(set.name, applySet(set)), undo);
  } catch (error) {
    console.error("Set import failed:", error);
    showAvatarToast(
      "File-nya nggak kebaca. Pake file JSON hasil Export set ya",
      null,
      true
    );
  } finally {
    avatarImportFileInput.value = "";
  }
}

function createAvatarExportCanvas() {
  const canvas = document.createElement("canvas");
  canvas.width = getAvatarFrameSize() * AVATAR_SCALE;
  canvas.height = getAvatarFrameSize() * AVATAR_SCALE;
  const context = canvas.getContext("2d");
  context.imageSmoothingEnabled = false;
  return canvas;
}

function getExportBasePart(key) {
  const paths = AVATAR_BASE_TEXTURE_PATHS;
  const color = plannerState.skinColorHex;
  return {
    "tangan-kanan": { path: paths.tanganKanan, color, arm: "back" },
    "kaki-kiri": { path: paths.kakiKiri, color },
    "kaki-kanan": { path: paths.kakiKanan, color },
    body: {
      path: plannerState.isNakedBody ? paths.bodyNaked : paths.bodyDefault,
      color
    },
    "bola-mata": { path: paths.bolaMata, color: "#ffffff" },
    pupil: { path: paths.pupil, color: "#ffffff" },
    "head-bolong": { path: paths.headBolong, color },
    "head-utuh": { path: paths.headUtuh, color },
    // Same shades as the game's own face, so the layers add up to the preview
    "tutup-mata": { path: paths.tutupMata, color, flatShade: 230 },
    mulut: { path: paths.mulut, color, flatShade: 120 },
    "tangan-kiri": { path: paths.tanganKiri, color, arm: "front" }
  }[key];
}

async function renderExportLayerCanvas(descriptor) {
  const canvas = createAvatarExportCanvas();
  const context = canvas.getContext("2d");
  const dx = PLAYER_ORIGIN.x * AVATAR_SCALE;
  const dy = PLAYER_ORIGIN.y * AVATAR_SCALE;
  const destinationSize = 32 * AVATAR_SCALE;
  const margin = getAvatarMargin() * AVATAR_SCALE;
  context.translate(margin, margin);

  if (descriptor.kind === "wearable") {
    const item = descriptor.item;
    const texturePath = `tilesheets/${item.texture}`;
    const image = await loadTextureImage(texturePath);
    const origin = {
      x: PLAYER_ORIGIN.x + descriptor.userOffset.x,
      y: PLAYER_ORIGIN.y + descriptor.userOffset.y
    };
    if (getWornRecipe(item)) {
      drawRecipeLayers(context, item, origin, AVATAR_SCALE, {
        place: descriptor.part
      });
      return canvas;
    }
    getCurrentDrawPlan(item).forEach(frame => {
      drawWearableParts(
        context,
        image,
        item,
        origin,
        AVATAR_SCALE,
        frame,
        descriptor.part
      );
    });
    return canvas;
  }

  if (descriptor.key === "tangan-kanan" && isFistShown()) {
    drawFist(context, plannerState.skinColorHex);
    return canvas;
  }

  const part = getExportBasePart(descriptor.key);
  if (part) {
    const image = textureImageCache[part.path];
    if (image) {
      const tinted = part.arm
        ? createArmTile(image, part.color, part.arm)
        : tintTile(image, 0, 0, 32, 32, part.color, part.flatShade);
      drawWithArm(context, part.arm, PLAYER_ORIGIN, AVATAR_SCALE, () => {
        context.drawImage(tinted, 0, 0, 32, 32, dx, dy, destinationSize, destinationSize);
      });
    }
    return canvas;
  }

  if (descriptor.key === "expression") {
    const expression =
      textureImageCache[AVATAR_BASE_TEXTURE_PATHS.expression];
    const coord = getAvatarExpressionCoord(getShownExpression());
    const tintedExpression = window.AvatarTint.createFaceTile(
      expression, coord.x, coord.y, plannerState.skinColorHex
    );
    context.drawImage(
      tintedExpression,
      0,
      0,
      32,
      32,
      dx,
      dy,
      destinationSize,
      destinationSize
    );
    return canvas;
  }

  throw new Error(`Unsupported export layer: ${descriptor.key}`);
}

function buildCompositeFromLayers(layerCanvases) {
  const reconstruction = createAvatarExportCanvas();
  const reconstructionContext = reconstruction.getContext("2d");
  layerCanvases.forEach(canvas => {
    reconstructionContext.drawImage(canvas, 0, 0);
  });
  return reconstruction;
}

async function canvasToPngBytes(canvas) {
  const blob = await new Promise((resolve, reject) => {
    canvas.toBlob(
      value => value
        ? resolve(value)
        : reject(new Error("PNG encoding failed")),
      "image/png"
    );
  });
  return new Uint8Array(await blob.arrayBuffer());
}

async function downloadAvatarLayersZip() {
  avatarDownloadLayersBtn.disabled = true;
  avatarExportStatus.classList.remove("error");
  avatarExportStatus.textContent = "Preparing separate 192×192 layers…";

  /* Freeze animation time so all layers and the composite verification
     render the same frame — prevents RGBA mismatch from frame drift. */
  const frozenMs = getAvatarAnimationNowMs();
  const originalGetNowMs = getAvatarAnimationNowMs;
  getAvatarAnimationNowMs = () => frozenMs;
  isFistHeldOut = true;

  try {
    const margin = getAvatarMargin();
    const plan = window.AvatarLayerExporter.buildExportPlan({
      canvas: {
        width: getAvatarFrameSize() * AVATAR_SCALE,
        height: getAvatarFrameSize() * AVATAR_SCALE
      },
      playerOrigin: {
        x: PLAYER_ORIGIN.x + margin,
        y: PLAYER_ORIGIN.y + margin
      },
      hideLegs: hasWornRecipe("hideLegs"),
      backArmInFront: hasWornRecipe("backArmInFront"),
      frontArmInFront: hasWornRecipe("frontArmInFront"),
      scale: AVATAR_SCALE,
      skinTone: plannerState.skinTone,
      expressionId: getShownExpression(),
      manifestVersion:
        wearableManifest.meta.items_dat_version ??
        wearableManifest.meta.version ??
        null,
      slotConfig: window.GTWearableCatalog.getRenderLayers(
        plannerState.equipped,
        getWornRecipe
      ),
      equipped: plannerState.equipped,
      getUserOffset: (slot, itemId) =>
        window.AvatarPositioning.getOffset(
          avatarPositionState,
          slot,
          itemId
        )
    });

    const texturePaths = new Set(Object.values(AVATAR_BASE_TEXTURE_PATHS));
    plan.layers.forEach(layer => {
      if (layer.kind === "wearable") {
        texturePaths.add(`tilesheets/${layer.item.texture}`);
        const recipe = getWornRecipe(layer.item);
        if (recipe) {
          getRecipeSheetPaths(recipe).forEach(path => texturePaths.add(path));
        }
      }
    });
    await Promise.all([...texturePaths].map(loadTextureImage));

    const layerCanvases = [];
    for (const descriptor of plan.layers) {
      avatarExportStatus.textContent =
        `Rendering ${descriptor.filename}…`;
      layerCanvases.push(
        await renderExportLayerCanvas(descriptor)
      );
    }

    avatarExportStatus.textContent = "Building composite preview…";
    const compositeCanvas = buildCompositeFromLayers(layerCanvases);
    const root = `${getExportName()} Layers`;
    const entries = [];
    for (let index = 0; index < plan.layers.length; index += 1) {
      entries.push({
        name: `${root}/${plan.layers[index].filename}`,
        bytes: await canvasToPngBytes(layerCanvases[index])
      });
    }
    entries.push({
      name: `${root}/composite-preview.png`,
      bytes: await canvasToPngBytes(compositeCanvas)
    });
    entries.push({
      name: `${root}/layers.json`,
      bytes: new TextEncoder().encode(
        window.AvatarLayerExporter.buildLayersMetadata(plan)
      )
    });

    const zipBytes = window.AvatarLayerExporter.createStoredZip(entries);
    const zipBlob = new Blob([zipBytes], { type: "application/zip" });
    const downloadUrl = URL.createObjectURL(zipBlob);
    const link = document.createElement("a");
    link.download = `${getExportName()} Layers.zip`;
    link.href = downloadUrl;
    link.click();
    setTimeout(() => URL.revokeObjectURL(downloadUrl), 0);
    avatarExportStatus.textContent =
      `Exported ${plan.layers.length} separate layers plus metadata.`;
  } catch (error) {
    avatarExportStatus.classList.add("error");
    avatarExportStatus.textContent = `Export aborted: ${error.message}`;
    console.error("Separate avatar layer export failed:", error);
  } finally {
    getAvatarAnimationNowMs = originalGetNowMs;
    isFistHeldOut = false;
    avatarDownloadLayersBtn.disabled = false;
  }
}

function getEquippedWearableSequenceEntries(selectedOnly = false) {
  const target = avatarInventoryState.activeTarget;
  const entries = [];
  window.GTWearableCatalog.SLOT_CONFIG.forEach(slot => {
    if (selectedOnly && (!target || target.slot !== slot.key)) return;
    const item = plannerState.equipped[slot.key];
    const descriptor = getWearableDescriptor(item);
    if (!item || !descriptor) return;
    const userOffset = window.AvatarPositioning.getOffset(
      avatarPositionState,
      slot.key,
      item.id
    );
    const anchor = getWornRecipe(item)
      ? { x: 0, y: 0 }
      : window.GTWearableCatalog.getPlacement(item);
    const margin = getAvatarMargin();
    const origin = {
      x: PLAYER_ORIGIN.x + userOffset.x,
      y: PLAYER_ORIGIN.y + userOffset.y,
    };
    entries.push({
      item,
      slot: slot.key,
      descriptor,
      origin,
      finalLogicalOrigin: {
        x: origin.x + anchor.x + margin,
        y: origin.y + anchor.y + margin,
      },
    });
  });
  return entries;
}

function refreshAvatarExportAvailability() {
  if (!avatarDownloadSelectedSequenceBtn || !avatarDownloadAllSequencesBtn) {
    return;
  }
  const selectedEntries = getEquippedWearableSequenceEntries(true);
  const allEntries = getEquippedWearableSequenceEntries(false);
  avatarDownloadSelectedSequenceBtn.disabled = selectedEntries.length === 0;
  avatarDownloadAllSequencesBtn.disabled = allEntries.length === 0;
}

async function renderWearableSequenceFrameCanvas(entry, { index, drawPlan }) {
  const canvas = document.createElement("canvas");
  canvas.width = getAvatarFrameSize() * SEQUENCE_EXPORT_SCALE;
  canvas.height = getAvatarFrameSize() * SEQUENCE_EXPORT_SCALE;
  const context = canvas.getContext("2d");
  context.imageSmoothingEnabled = false;
  const margin = getAvatarMargin() * SEQUENCE_EXPORT_SCALE;
  context.translate(margin, margin);
  const item = entry.item;
  const recipe = getWornRecipe(item);
  if (recipe) {
    const time = index * recipe.interval;
    await Promise.all(getRecipeSheetPaths(recipe).map(loadTextureImage));
    ["behind", "back", "backarm", "main", "frontarm", "front"].forEach(place => {
      drawRecipeLayers(context, item, entry.origin, SEQUENCE_EXPORT_SCALE, {
        place,
        time,
        arms: {
          front: window.GTItemRenderer.getArmAngle(recipe, "front", time),
          back: window.GTItemRenderer.getArmAngle(recipe, "back", time)
        }
      });
    });
    return canvas;
  }
  const image = await loadTextureImage(`tilesheets/${item.texture}`);
  drawPlan.forEach(frame => {
    drawWearableParts(
      context,
      image,
      item,
      entry.origin,
      SEQUENCE_EXPORT_SCALE,
      frame
    );
  });
  return canvas;
}

async function downloadWearableSequenceZip(entries, label) {
  if (!entries.length) {
    throw new Error(
      label === "selected"
        ? "Select an equipped animated wearable first."
        : "No equipped animated wearables to export."
    );
  }
  const manifest = window.GTWearableSequence.buildSequenceExportManifest({
    canvas: {
      width: getAvatarFrameSize() * SEQUENCE_EXPORT_SCALE,
      height: getAvatarFrameSize() * SEQUENCE_EXPORT_SCALE,
    },
    items: entries,
  });
  const root = "growtopia-wearable-sequences";
  const zipEntries = [{
    name: `${root}/sequence.json`,
    bytes: new TextEncoder().encode(JSON.stringify(manifest, null, 2) + "\n"),
  }];
  for (const itemManifest of manifest.items) {
    const entry = entries.find(value => Number(value.item.id) === itemManifest.id);
    for (const frame of itemManifest.frames) {
      avatarExportStatus.textContent =
        `Rendering #${itemManifest.id} frame ${frame.index + 1}…`;
      const canvas = await renderWearableSequenceFrameCanvas(entry, frame);
      zipEntries.push({
        name: `${root}/${frame.filename}`,
        bytes: await canvasToPngBytes(canvas),
      });
    }
  }
  const bytes = window.AvatarLayerExporter.createStoredZip(zipEntries);
  const url = URL.createObjectURL(new Blob([bytes], { type: "application/zip" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = `${getExportName()} Sequence ${label}.zip`;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 0);
  avatarExportStatus.textContent =
    `Exported ${manifest.items.length} wearable sequence folder(s).`;
}

async function runWearableSequenceExport(entries, label) {
  avatarDownloadSelectedSequenceBtn.disabled = true;
  avatarDownloadAllSequencesBtn.disabled = true;
  avatarExportStatus.classList.remove("error");
  avatarExportStatus.textContent = "Preparing positioned sequence frames…";
  try {
    await downloadWearableSequenceZip(entries, label);
  } catch (error) {
    avatarExportStatus.classList.add("error");
    avatarExportStatus.textContent = `Sequence export aborted: ${error.message}`;
    console.error("Wearable sequence export failed:", error);
  } finally {
    refreshAvatarExportAvailability();
  }
}

async function downloadSelectedWearableSequenceZip() {
  await runWearableSequenceExport(
    getEquippedWearableSequenceEntries(true),
    "selected"
  );
}

async function downloadAllEquippedWearableSequencesZip() {
  await runWearableSequenceExport(
    getEquippedWearableSequenceEntries(false),
    "all-equipped"
  );
}

/* Sheets named like the game names its frame strips. A guess, so any sheet can
   still be played as a sequence from its dialog. */
function isSequenceAnimationSheet(filename) {
  return /^(pets\/|bt_mov|blogox|pet_|p_|wn_|sf_|st_caura|transmografication)|_(mov|anim|walk)\.png$/i
    .test(filename);
}

function isSequenceSheet(sheet) {
  return isSequenceAnimationSheet(sheet.filename) &&
    Math.max(sheet.width, sheet.height) > 32;
}

function filterSheets() {
  if (!isDataReady) return;
  const filteredSheets = allSheets.filter(sheet =>
    sheet.filename.toLowerCase().includes(sheetSearchQuery) &&
    (!sheetSequenceOnly.checked || isSequenceSheet(sheet))
  );
  sheetEmptyState.classList.toggle("hidden", filteredSheets.length > 0);
  sheetInfoText.innerHTML =
    `<strong>${filteredSheets.length.toLocaleString("en-US")}</strong> file`;
  renderLongList(sheetsGrid, filteredSheets, createSheetCard);
}

function describeSheet({ width, height, item_count: count }) {
  const size = width ? `${width} x ${height} px` : "";
  return [size, count ? `${count.toLocaleString("en-US")} item` : ""]
    .filter(Boolean)
    .join(", ");
}

function createSheetCard(sheet) {
  const card = document.createElement("article");
  card.className = "sheet-card";
  const name = escapeHtml(sheet.filename);
  card.innerHTML = `
    <button class="sheet-open" type="button">
      <span class="sheet-thumb"><img src="tilesheets/${name}" alt="" loading="lazy" decoding="async"></span>
      <span class="sheet-text"><strong title="${name}">${name}</strong><small>${describeSheet(sheet)}</small></span>
    </button>
    ${isSequenceSheet(sheet) ? '<span class="sheet-seq"><i class="ico ico-film"></i>Sequence</span>' : ""}
    <a class="icon-btn" href="tilesheets/${name}" download="${name}" aria-label="Simpen ${name}" title="Simpen PNG"><i class="ico ico-download"></i></a>
  `;
  card.querySelector(".sheet-open").addEventListener("click", () => openSheetModal(sheet));
  return card;
}

function openSheetModal(sheet) {
  activeModalSheet = sheet;
  const path = `tilesheets/${sheet.filename}`;
  sheetModalFilename.textContent = sheet.filename;
  sheetModalMeta.textContent = describeSheet(sheet);
  sheetAnimBadge.classList.toggle("hidden", !isSequenceSheet(sheet));
  sheetModalDownloadBtn.href = path;
  sheetModalDownloadBtn.download = sheet.filename;
  sheetModalImg.src = path;
  sheetModalOverlay.showModal();
  setSheetModalMode("full");
}

function closeSheetModal() {
  sheetModalOverlay.close();
}

function setSheetModalMode(mode) {
  const isFull = mode === "full";
  pauseSeqAnimation();
  modeFullSheetBtn.setAttribute("aria-pressed", String(isFull));
  modeSequenceAnimBtn.setAttribute("aria-pressed", String(!isFull));
  viewportFullSheet.classList.toggle("hidden", !isFull);
  viewportSequenceAnim.classList.toggle("hidden", isFull);
  zoomControlsBar.classList.toggle("hidden", !isFull);
  sheetModalGifBtn.classList.toggle("hidden", isFull);
  sheetModalExtractBtn.classList.toggle("hidden", isFull);
  if (isFull) {
    fitSheetZoom();
    return;
  }
  const sheet = activeModalSheet;
  loadTextureImage(`tilesheets/${sheet.filename}`).then(img => {
    if (activeModalSheet !== sheet) return;
    activeSheetImage = img;
    const guess = guessFrameSize(img);
    if (![...seqFrameSizeSelect.options].some(option => Number(option.value) === guess)) {
      seqFrameSizeSelect.add(new Option(`${guess} px`, guess));
    }
    seqFrameSize = guess;
    seqFrameSizeSelect.value = guess;
    guessSequenceFrames();
    playSeqAnimation();
  }).catch(() => {
    showAvatarToast("Gambarnya gagal kebuka", null, true);
  });
}

function guessSequenceFrames() {
  if (!activeSheetImage) return;
  seqTotalFrames = countSheetFrames(activeSheetImage, seqFrameSize);
  seqFrameCountInput.max = getSheetFrameLimit(activeSheetImage, seqFrameSize);
  seqFrameCountInput.value = seqTotalFrames;
  seqFrameIndex = 0;
  sequenceCanvas.width = seqFrameSize;
  sequenceCanvas.height = seqFrameSize;
  updateSequenceFrameView();
}

/* Zoom changes the real width of the image, so the box around it scrolls. */
function changeSheetZoom(direction) {
  const next = direction > 0
    ? SHEET_ZOOMS.find(zoom => zoom > currentSheetZoom + 0.001)
    : SHEET_ZOOMS.findLast(zoom => zoom < currentSheetZoom - 0.001);
  if (next) setSheetZoom(next);
}

function setSheetZoom(zoomVal) {
  currentSheetZoom = zoomVal;
  sheetModalImg.style.width = `${sheetModalImg.naturalWidth * zoomVal}px`;
  sheetModalImg.style.imageRendering = zoomVal < 1 ? "auto" : "";
  sheetZoomLevel.textContent = `${Math.round(zoomVal * 100)}%`;
  sheetZoomOut.disabled = zoomVal <= SHEET_ZOOMS[0];
  sheetZoomIn.disabled = zoomVal >= SHEET_ZOOMS.at(-1);
}

function fitSheetZoom() {
  const { naturalWidth, naturalHeight } = sheetModalImg;
  if (!naturalWidth || !viewportFullSheet.clientWidth) return;
  const fit = Math.min(
    (viewportFullSheet.clientWidth - 32) / naturalWidth,
    (viewportFullSheet.clientHeight - 32) / naturalHeight
  );
  setSheetZoom(fit < 1 ? Math.max(fit, SHEET_ZOOMS[0]) : Math.min(Math.floor(fit), 8));
}

function updateSequenceFrameView() {
  if (!activeSheetImage) return;
  const ctx = sequenceCanvas.getContext("2d");
  ctx.imageSmoothingEnabled = false;
  drawSheetFrame(ctx, activeSheetImage, seqFrameSize, seqFrameIndex);
  sequenceFrameLabel.textContent = `Frame ${seqFrameIndex + 1} dari ${seqTotalFrames}`;
}

function toggleSeqAnimationPlay() {
  if (seqAnimTimer) pauseSeqAnimation();
  else playSeqAnimation();
}

function playSeqAnimation() {
  if (!activeSheetImage || seqTotalFrames < 2) return;
  clearInterval(seqAnimTimer);
  seqAnimTimer = setInterval(() => {
    seqFrameIndex = (seqFrameIndex + 1) % seqTotalFrames;
    updateSequenceFrameView();
  }, FRAME_DELAY_MS);
  setPlayButton(seqPlayBtn, true);
}

function pauseSeqAnimation() {
  clearInterval(seqAnimTimer);
  seqAnimTimer = null;
  setPlayButton(seqPlayBtn, false);
}

function convertRawSheetToGIF(sheet) {
  saveGif(
    createPixelContext(seqFrameSize),
    (ctx, index) => drawSheetFrame(ctx, activeSheetImage, seqFrameSize, index),
    seqTotalFrames,
    FRAME_DELAY_MS,
    `${toFileName(sheet.filename)}.gif`
  );
}

function extractRawSheetFrames(sheet) {
  return saveFramesZip(
    createPixelContext(seqFrameSize),
    (ctx, index) => drawSheetFrame(ctx, activeSheetImage, seqFrameSize, index),
    seqTotalFrames,
    `${toFileName(sheet.filename)}_frames.zip`
  );
}

function renderSpriteToCanvas(canvas, item, frameOffset = 0) {
  const ctx = canvas.getContext("2d");
  ctx.imageSmoothingEnabled = false;
  if (!item.texture) {
    drawNoSpriteState(ctx, 32, 32);
    return;
  }
  const texturePath = `tilesheets/${item.texture}`;
  loadTextureImage(texturePath)
    .then(img => {
      if (canvas.isConnected) drawItemSprite(ctx, img, item, frameOffset);
    })
    .catch(() => {
      if (canvas.isConnected) drawNoSpriteState(ctx, 32, 32);
    });
}

function loadTextureImage(texturePath) {
  const cached = textureImageCache[texturePath];
  if (cached && cached.complete && cached.naturalWidth > 0) {
    return Promise.resolve(cached);
  }
  if (textureImagePromises[texturePath]) {
    return textureImagePromises[texturePath];
  }

  const promise = new Promise((resolve, reject) => {
    const img = new Image();
    img.crossOrigin = "anonymous";
    // Only once it is complete: a sheet has a width long before it has all of
    // its pixels, and whatever is cut out of it then stays blank
    img.onload = () => {
      if (img.naturalWidth > 0) {
        textureImageCache[texturePath] = img;
        resolve(img);
      } else {
        delete textureImagePromises[texturePath];
        reject(new Error(`Texture kosong: ${texturePath}`));
      }
    };
    img.onerror = () => {
      delete textureImagePromises[texturePath];
      reject(new Error(`Gagal memuat: ${texturePath}`));
    };
    img.src = texturePath;
  });

  textureImagePromises[texturePath] = promise;
  return promise;
}

function drawNoSpriteState(ctx, width, height) {
  ctx.clearRect(0, 0, width, height);
  const cell = Math.max(4, Math.floor(width / 8));
  for (let y = 0; y < height; y += cell) {
    for (let x = 0; x < width; x += cell) {
      ctx.fillStyle = ((x / cell + y / cell) % 2 === 0)
        ? "rgba(100,116,139,0.18)"
        : "rgba(15,23,42,0.28)";
      ctx.fillRect(x, y, cell, cell);
    }
  }
  ctx.strokeStyle = "rgba(148,163,184,0.65)";
  ctx.lineWidth = Math.max(1, width / 32);
  ctx.strokeRect(1, 1, width - 2, height - 2);
  ctx.beginPath();
  ctx.moveTo(width * 0.22, height * 0.72);
  ctx.lineTo(width * 0.44, height * 0.46);
  ctx.lineTo(width * 0.58, height * 0.6);
  ctx.lineTo(width * 0.76, height * 0.36);
  ctx.stroke();
}

/* Explorer sprites. A wearable is drawn from its own cells and its own frame
   list; the next cell on the sheet usually belongs to another item. */
function drawItemSprite(ctx, img, item, frameIndex = 0) {
  // A seed shows the item it grows into, which has the ID right before it.
  const wearable = wearableById.get(Number(item.id) - (item.category === "Seeds" ? 1 : 0));
  if (!wearable) {
    setSpriteCanvasSize(ctx, 32);
    // A connecting block's first cell is a middle piece (a lamp's bare pole), so show the one it has on its own.
    const { offsetX, offsetY } = window.GTAutotile.getTileOffset(item, 0);
    drawCrop(ctx, img, item.tx + offsetX, item.ty + offsetY);
    return;
  }
  const isLarge = window.GTWearableCatalog.getIconParts(wearable, 32)
    .some(part => part.x < 0 || part.y < 0);
  setSpriteCanvasSize(ctx, isLarge ? 64 : 32);
  if (wearable.no_sprite) {
    drawNoSpriteState(ctx, ctx.canvas.width, ctx.canvas.height);
    return;
  }
  const descriptor = getSheetDescriptor(wearable);
  drawWearableIcon(
    ctx,
    img,
    wearable,
    descriptor
      ? window.GTWearableSequence.resolveDrawPlan(
          descriptor,
          { mode: "paused", frame: frameIndex },
          0
        )
      : undefined
  );
}

function setSpriteCanvasSize(ctx, size) {
  if (ctx.canvas.width === size) return;
  ctx.canvas.width = size;
  ctx.canvas.height = size;
  ctx.imageSmoothingEnabled = false;
}

function drawCrop(ctx, img, tx, ty) {
  ctx.clearRect(0, 0, 32, 32);
  const sx = tx * 32;
  const sy = ty * 32;

  if (sx + 32 <= img.naturalWidth && sy + 32 <= img.naturalHeight) {
    ctx.drawImage(img, sx, sy, 32, 32, 0, 0, 32, 32);
  } else {
    drawNoSpriteState(ctx, 32, 32);
  }
}

function openModal(item) {
  activeModalItem = item;
  currentFrameIndex = 0;
  totalFrames = item.has_anim ? item.frames : 1;
  const wearable = wearableById.get(item.id);

  modalTitle.textContent = item.name;
  modalIdTag.textContent = `#${item.id}`;
  modalCatBadge.textContent = item.category;
  modalTexture.textContent = item.texture || "Nggak ada";
  modalTexture.disabled = !item.texture;
  modalCoords.textContent = `Kolom ${item.tx}, baris ${item.ty} (${getItemGridLabel(item)} px)`;
  modalAction.textContent = item.action ?? "Nggak ada";
  modalAnimStatus.textContent = item.has_anim ? `${item.frames} frame` : "Statis";

  [animControlsContainer, modalGifBtn, modalExtractFramesBtn, modalFrameCountRow]
    .forEach(element => element.classList.toggle("hidden", !item.has_anim));
  modalPlannerBtn.classList.toggle("hidden", !wearable || Boolean(wearable.no_sprite));
  modalDownloadBtn.disabled = !item.texture || Boolean(wearable?.no_sprite);
  frameCountSelect.replaceChildren(
    ...Array.from({ length: totalFrames }, (_, index) =>
      new Option(String(index + 1), String(index + 1))
    )
  );
  frameCountSelect.value = String(totalFrames);
  frameSlider.max = totalFrames - 1;

  const position = filteredItems.indexOf(item);
  modalPrevBtn.disabled = position < 1;
  modalNextBtn.disabled = position < 0 || position === filteredItems.length - 1;

  pauseAnimation();
  updateModalFrameView();
  if (!modalOverlay.open) modalOverlay.showModal();
  if (item.has_anim && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
    playAnimation();
  }
}

function closeModal() {
  modalOverlay.close();
}

function stepModalItem(step) {
  const position = filteredItems.indexOf(activeModalItem);
  const next = position < 0 ? null : filteredItems[position + step];
  if (next) openModal(next);
}

function wearModalItem() {
  const wearable = wearableById.get(activeModalItem.id);
  closeModal();
  if (window.AvatarInventory.isEquipped(plannerState.equipped, wearable)) {
    avatarInventoryState.activeTarget = { slot: wearable.slot, itemId: Number(wearable.id) };
    setAvatarInspectorTab("item");
    updateEquippedItemsBar();
    refreshActivePositionControls();
  } else {
    equipAvatarInventoryItem(wearable);
  }
  switchTab("avatar");
  showAvatarToast(`${wearable.name} udah kepake`);
}

function getItemGridLabel(item) {
  const wearable = wearableById.get(Number(item.id));
  const { sourceWidth, sourceHeight } =
    window.GTWearableCatalog.getRenderProfile(wearable?.render_profile);
  return `${sourceWidth} x ${sourceHeight}`;
}

function updateModalFrameView() {
  modalFrameIndicator.textContent = `Frame ${currentFrameIndex + 1} dari ${totalFrames}`;
  frameSlider.value = currentFrameIndex;
  const item = activeModalItem;
  const frame = currentFrameIndex;
  const ctx = modalCanvas.getContext("2d");
  if (!item.texture) {
    drawNoSpriteState(ctx, modalCanvas.width, modalCanvas.height);
    return;
  }
  loadTextureImage(`tilesheets/${item.texture}`)
    .then(img => {
      if (activeModalItem === item && currentFrameIndex === frame) {
        ctx.imageSmoothingEnabled = false;
        drawItemSprite(ctx, img, item, frame);
      }
    })
    .catch(() => {
      if (activeModalItem === item) {
        drawNoSpriteState(ctx, modalCanvas.width, modalCanvas.height);
      }
    });
}

function toggleAnimationPlay() {
  if (animTimer) pauseAnimation();
  else playAnimation();
}

function playAnimation() {
  clearInterval(animTimer);
  animTimer = setInterval(() => {
    currentFrameIndex = (currentFrameIndex + 1) % totalFrames;
    updateModalFrameView();
  }, FRAME_DELAY_MS);
  setPlayButton(animPlayBtn, true);
}

function pauseAnimation() {
  clearInterval(animTimer);
  animTimer = null;
  setPlayButton(animPlayBtn, false);
}

function getItemFileName(item) {
  return `${item.id}_${toFileName(item.name)}`;
}

async function downloadItemSprite(item, frame) {
  const img = await loadTextureImage(`tilesheets/${item.texture}`);
  const ctx = createPixelContext(32);
  drawItemSprite(ctx, img, item, frame);
  const suffix = item.has_anim ? `_frame${frame + 1}` : "";
  saveBlob(
    new Blob([await canvasToPngBytes(ctx.canvas)], { type: "image/png" }),
    `${getItemFileName(item)}${suffix}.png`
  );
}

async function convertToAnimatedGIF(item, frameCount) {
  const img = await loadTextureImage(`tilesheets/${item.texture}`);
  saveGif(
    createPixelContext(32),
    (ctx, index) => drawItemSprite(ctx, img, item, index),
    frameCount,
    FRAME_DELAY_MS,
    `${getItemFileName(item)}.gif`
  );
}

async function extractAllFrames(item, frameCount) {
  const img = await loadTextureImage(`tilesheets/${item.texture}`);
  await saveFramesZip(
    createPixelContext(32),
    (ctx, index) => drawItemSprite(ctx, img, item, index),
    frameCount,
    `${getItemFileName(item)}_frames.zip`
  );
}

function escapeHtml(str) {
  return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

// Import Studio
const MAX_IMPORT_OUTPUT_PX = 2048;
const MAX_IMPORT_TOTAL_PIXELS = 1e8;
let importedImage = null;
let importAnimTimer = null;
let pauseImportAnimation = () => {};

function initImportStudio() {
  const byId = id => document.getElementById(id);
  const dropzone = byId("upload-dropzone");
  if (dropzone.dataset.initialized) return;
  dropzone.dataset.initialized = "true";

  const fileInput = byId("import-file-input");
  const browseButton = byId("btn-browse-file");
  const workspace = byId("import-workspace");
  const fileName = byId("import-filename-tag");
  const sheetCanvas = byId("import-preview-canvas");
  const sheetWrap = byId("import-canvas-wrap");
  const animCanvas = byId("import-anim-canvas");
  const scaleSlider = byId("import-scale-slider");
  const scaleChips = Array.from(document.querySelectorAll(".btn-scale-chip"));
  const frameSizeInput = byId("import-frame-size");
  const frameCountInput = byId("import-frame-count");
  const delayInput = byId("import-delay-ms");
  const exportScaleInput = byId("import-export-scale");
  const playButton = byId("import-play-btn");
  const gifButton = byId("import-convert-gif-btn");
  const zipButton = byId("import-convert-png-seq-btn");
  let frameIndex = 0;

  /* Typed values are only read through here, so a half-typed or silly number
     never reaches the canvas. */
  const readSettings = () => {
    const shortSide = Math.min(importedImage.naturalWidth, importedImage.naturalHeight);
    const frameSize = clampNumber(frameSizeInput.value, 1, shortSide, Math.min(32, shortSide));
    const limit = getSheetFrameLimit(importedImage, frameSize);
    const count = clampNumber(frameCountInput.value, 1, limit, limit);
    const maxScale = Math.floor(Math.min(
      16,
      MAX_IMPORT_OUTPUT_PX / frameSize,
      Math.sqrt(MAX_IMPORT_TOTAL_PIXELS / count) / frameSize
    ));
    return {
      frameSize,
      count,
      delay: clampNumber(delayInput.value, 10, 3000, FRAME_DELAY_MS),
      scale: clampNumber(exportScaleInput.value, 1, Math.max(1, maxScale), 1)
    };
  };

  const refreshPreview = () => {
    const { frameSize, count, scale } = readSettings();
    frameIndex %= count;
    if (animCanvas.width !== frameSize) {
      animCanvas.width = frameSize;
      animCanvas.height = frameSize;
    }
    const ctx = animCanvas.getContext("2d");
    ctx.imageSmoothingEnabled = false;
    drawSheetFrame(ctx, importedImage, frameSize, frameIndex);

    const cols = Math.max(1, Math.floor(importedImage.naturalWidth / frameSize));
    sheetWrap.style.setProperty("--cell", frameSize);
    sheetWrap.style.setProperty("--col", frameIndex % cols);
    sheetWrap.style.setProperty("--row", Math.floor(frameIndex / cols));
    byId("import-frame-status").textContent = `Frame ${frameIndex + 1} dari ${count}`;
    byId("import-out-resolution").textContent =
      `Hasil: ${frameSize * scale} x ${frameSize * scale} px`;
  };

  const setPreviewScale = scale => {
    scaleSlider.value = scale;
    byId("import-scale-val").textContent = `${scale}x`;
    scaleChips.forEach(chip => {
      chip.classList.toggle("active", Number(chip.dataset.scale) === scale);
    });
    sheetWrap.style.setProperty("--scale", scale);
  };

  pauseImportAnimation = () => {
    clearTimeout(importAnimTimer);
    importAnimTimer = null;
    setPlayButton(playButton, false);
  };
  const playNextFrame = () => {
    importAnimTimer = setTimeout(() => {
      frameIndex++;
      refreshPreview();
      playNextFrame();
    }, readSettings().delay);
  };

  const guessFrames = frameSize => {
    frameCountInput.value = countSheetFrames(importedImage, frameSize);
    frameIndex = 0;
  };

  const openFile = async file => {
    if (!file) return;
    const img = new Image();
    img.src = URL.createObjectURL(file);
    try {
      await img.decode();
    } catch {
      showAvatarToast("File itu bukan gambar yang bisa dibuka. Coba PNG, JPEG, atau WEBP", null, true);
      return;
    } finally {
      URL.revokeObjectURL(img.src);
    }
    pauseImportAnimation();
    importedImage = img;
    fileName.textContent = file.name;
    byId("import-dim-tag").textContent = `${img.naturalWidth} x ${img.naturalHeight} px`;
    dropzone.classList.add("has-file");
    dropzone.querySelector("h3").textContent = "Mau ganti spritesheet? Taro di sini";
    browseButton.lastChild.textContent = "Ganti file";
    browseButton.classList.remove("sp-btn--primary");
    workspace.classList.remove("hidden");

    sheetCanvas.width = img.naturalWidth;
    sheetCanvas.height = img.naturalHeight;
    sheetCanvas.getContext("2d").drawImage(img, 0, 0);
    const room = sheetWrap.parentElement.clientWidth / img.naturalWidth;
    setPreviewScale(Math.max(0.5, Math.min(8, room < 1 ? 0.5 : Math.floor(room))));

    const frameSize = guessFrameSize(img);
    frameSizeInput.value = frameSize;
    guessFrames(frameSize);
    refreshPreview();
  };

  dropzone.addEventListener("click", () => fileInput.click());
  browseButton.addEventListener("click", event => {
    event.stopPropagation();
    fileInput.click();
  });
  fileInput.addEventListener("click", event => event.stopPropagation());
  fileInput.addEventListener("change", () => {
    openFile(fileInput.files[0]);
    fileInput.value = ""; // so the same file can be picked again after an edit
  });
  ["dragenter", "dragover"].forEach(type => {
    dropzone.addEventListener(type, event => {
      event.preventDefault();
      dropzone.classList.add("dragover");
    });
  });
  dropzone.addEventListener("dragleave", () => dropzone.classList.remove("dragover"));
  dropzone.addEventListener("drop", event => {
    event.preventDefault();
    dropzone.classList.remove("dragover");
    openFile(event.dataTransfer.files[0]);
  });

  scaleSlider.addEventListener("input", () => setPreviewScale(Number(scaleSlider.value)));
  scaleChips.forEach(chip => {
    chip.addEventListener("click", () => setPreviewScale(Number(chip.dataset.scale)));
  });

  frameSizeInput.addEventListener("input", () => {
    guessFrames(readSettings().frameSize);
    refreshPreview();
  });
  [frameCountInput, exportScaleInput].forEach(input => {
    input.addEventListener("input", refreshPreview);
  });
  [
    [frameSizeInput, "frameSize"],
    [frameCountInput, "count"],
    [delayInput, "delay"],
    [exportScaleInput, "scale"]
  ].forEach(([input, key]) => {
    input.addEventListener("change", () => {
      input.value = readSettings()[key];
    });
  });

  playButton.addEventListener("click", () => {
    if (importAnimTimer) {
      pauseImportAnimation();
      return;
    }
    setPlayButton(playButton, true);
    playNextFrame();
  });

  const getExportName = ({ frameSize, scale }) =>
    `${toFileName(fileName.textContent)}_${frameSize * scale}px`;
  gifButton.addEventListener("click", () => {
    runButtonTask(gifButton, () => {
      const settings = readSettings();
      const { frameSize, count, delay, scale } = settings;
      saveGif(
        createPixelContext(frameSize),
        (ctx, index) => drawSheetFrame(ctx, importedImage, frameSize, index),
        count,
        delay,
        `${getExportName(settings)}.gif`,
        scale
      );
    });
  });
  zipButton.addEventListener("click", () => {
    runButtonTask(zipButton, () => {
      const settings = readSettings();
      const { frameSize, count, scale } = settings;
      return saveFramesZip(
        createPixelContext(frameSize * scale),
        (ctx, index) => drawSheetFrame(ctx, importedImage, frameSize, index),
        count,
        `${getExportName(settings)}_frames.zip`
      );
    });
  });
}

document.addEventListener('DOMContentLoaded', initApp);
