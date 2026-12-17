"use strict";

const SCENE_WIDTH = 640;
const SCENE_HEIGHT = 360;
const STATIC_ZONE_LABEL_LIMIT = 12;
const canvas = document.getElementById("world");
const context = canvas.getContext("2d");
context.imageSmoothingEnabled = false;

const ui = {
  level: document.getElementById("level-select"),
  map: document.getElementById("map-select"),
  levelBadge: document.getElementById("level-badge"),
  cityTitle: document.getElementById("city-title"),
  citySubtitle: document.getElementById("city-subtitle"),
  sceneLabel: document.getElementById("scene-label"),
  turnLabel: document.getElementById("turn-label"),
  mapExpand: document.getElementById("map-expand-button"),
  landmarkLabel: document.getElementById("landmark-label"),
  missionPlace: document.getElementById("mission-place"),
  missionSetting: document.getElementById("mission-setting"),
  delivered: document.getElementById("delivered-stat"),
  airborne: document.getElementById("airborne-stat"),
  cargo: document.getElementById("cargo-stat"),
  checkpointRosters: document.getElementById("checkpoint-rosters"),
  fleet: document.getElementById("fleet-list"),
  play: document.getElementById("start-button"),
  step: document.getElementById("step-button"),
  reset: document.getElementById("reset-button"),
  speed: document.getElementById("speed-range"),
  speedLabel: document.getElementById("speed-label"),
  caption: document.getElementById("frame-caption"),
  deliveryMessage: document.getElementById("delivery-message"),
  deliveryMessageIcon: document.querySelector(".delivery-message-icon"),
  deliveryMessageCopy: document.querySelector(".delivery-message-copy"),
  deliveryMessageTitle: document.querySelector(".delivery-message-copy strong"),
  deliveryMessageDetail: document.querySelector(".delivery-message-copy small"),
  zoneTooltip: document.getElementById("zone-tooltip"),
  status: document.getElementById("server-status"),
  error: document.getElementById("error-banner"),
};

const state = {
  maps: [],
  mapData: null,
  frameIndex: 0,
  playing: false,
  frameStarted: 0,
  lastRenderedFrame: -1,
  projectedZones: new Map(),
  hoveredZone: null,
  scenery: null,
  rosterLayout: { entries: [], fallback: [] },
  mapExpanded: false,
};
let canvasResizeObserver = null;

const landmarks = {
  "Piódão": "Aldeia de xisto · Igreja Matriz · Serra do Açor",
  "Óbidos": "Castelo de Óbidos · muralhas medievais · Porta da Vila",
  "Évora": "Templo Romano · Sé de Évora · casas caiadas do Alentejo",
  "Alvoco da Serra": "Vale do Alvoco · aldeia serrana da Serra da Estrela",
  "Aveiro": "Canal Central · barcos moliceiros · Arte Nova",
  "Porto": "Ponte D. Luís I · Ribeira · margem do Douro",
  "Gerês": "Parque Nacional Peneda-Gerês · bosque e cascata",
  "Lisboa": "Torre de Belém · elétrico · margem do Tejo",
  "Funchal": "Sé do Funchal · baía · encostas da Madeira",
  "Figueiró dos Vinhos": "Vale do Alge · Fragas de São Simão",
};

const droneColors = [
  "#2b87a0", "#d05e48", "#557f54", "#b48735", "#6d67a7",
  "#bc6681", "#52758f", "#9d704d", "#478878", "#a24f50",
];

function setError(message) {
  ui.error.textContent = message;
  ui.error.hidden = !message;
}

function resizeCanvasDisplay() {
  const bounds = canvas.parentElement.getBoundingClientRect();
  const scale = Math.min(
    bounds.width / SCENE_WIDTH,
    bounds.height / SCENE_HEIGHT,
  );
  if (!Number.isFinite(scale) || scale <= 0) return;
  canvas.style.width = `${SCENE_WIDTH * scale}px`;
  canvas.style.height = `${SCENE_HEIGHT * scale}px`;
}

async function requestJson(url) {
  const response = await fetch(url);
  const payload = await response.json();
  if (!response.ok) {
    throw new Error(payload.error || `Request failed (${response.status})`);
  }
  return payload;
}

function populateLevels() {
  const levels = new Map();
  for (const map of state.maps) {
    levels.set(map.level, map.level_label);
  }
  ui.level.replaceChildren();
  const levelOrder = ["easy", "medium", "hard", "challenger"];
  const sortedLevels = [...levels].sort(
    ([left], [right]) => levelOrder.indexOf(left) - levelOrder.indexOf(right),
  );
  for (const [value, label] of sortedLevels) {
    const option = document.createElement("option");
    option.value = value;
    option.textContent = label;
    ui.level.append(option);
  }
}

function populateMaps() {
  const filtered = state.maps.filter((map) => map.level === ui.level.value);
  ui.map.replaceChildren();
  for (const map of filtered) {
    const option = document.createElement("option");
    option.value = map.id;
    option.textContent = `${map.title} · ${map.locality}`;
    ui.map.append(option);
  }
}

function updateButtons() {
  const ready = Boolean(state.mapData);
  const lastFrame = ready && state.frameIndex === state.mapData.frames.length - 1;
  ui.play.disabled = !ready;
  ui.step.disabled = !ready || state.playing || lastFrame;
  ui.reset.disabled = !ready || state.playing && state.frameIndex === 0;
  ui.play.innerHTML = state.playing
    ? "<span aria-hidden=\"true\">Ⅱ</span> PAUSE"
    : lastFrame
      ? "<span aria-hidden=\"true\">↻</span> PLAY AGAIN"
      : "<span aria-hidden=\"true\">▶</span> START DELIVERIES";
}

function setMapExpanded(expanded) {
  state.mapExpanded = expanded;
  document.body.classList.toggle("map-expanded", expanded);
  ui.mapExpand.setAttribute("aria-expanded", String(expanded));
  ui.mapExpand.setAttribute(
    "aria-label",
    expanded ? "Close expanded map view" : "Expand the map view",
  );
  ui.mapExpand.textContent = expanded ? "CLOSE EXPANDED MAP" : "EXPAND MAP";
  requestAnimationFrame(resizeCanvasDisplay);
}

async function loadSelectedMap() {
  state.playing = false;
  state.mapData = null;
  state.frameIndex = 0;
  state.lastRenderedFrame = -1;
  setError("");
  updateButtons();
  ui.status.textContent = "LOADING ROUTE DATA...";
  ui.caption.textContent = "Checking the map and replay-validating its schedule...";
  ui.fleet.innerHTML = "<p class=\"empty-state\">Preparing the delivery fleet...</p>";
  try {
    const mapData = await requestJson(
      `/api/maps/${encodeURIComponent(ui.map.value)}`,
    );
    state.mapData = mapData;
    state.projectedZones = buildProjection(mapData.zones);
    state.scenery = makeSceneLayout(mapData);
    state.frameIndex = 0;
    state.hoveredZone = null;
    ui.zoneTooltip.hidden = true;
    setDeliveryNotice(
      "ready",
      "READY FOR TAKEOFF",
      "Pickup and delivery updates will appear here.",
    );
    ui.cityTitle.textContent = mapData.scenario.locality;
    ui.citySubtitle.textContent =
      `${mapData.scenario.region} · ${mapData.scenario.setting}`;
    ui.levelBadge.textContent = mapData.level_label.toUpperCase();
    ui.sceneLabel.textContent =
      `${mapData.scenario.locality.toUpperCase()} · ISOMETRIC ROUTE VIEW`;
    ui.missionPlace.textContent = mapData.scenario.locality.toUpperCase();
    ui.missionSetting.textContent = mapData.scenario.setting;
    ui.landmarkLabel.textContent =
      `${landmarks[mapData.scenario.locality] || "Portuguese landscape"} · ` +
      "original pixel-art illustration";
    ui.status.textContent = "LOCAL SIMULATION READY";
    setError("");
    updateButtons();
    renderFrame(0);
  } catch (error) {
    ui.status.textContent = "ROUTE LOAD FAILED";
    ui.caption.textContent = "The selected map could not be prepared.";
    ui.fleet.innerHTML = "";
    setError(error.message);
  }
}

const sceneStyles = {
  "Piódão": {
    subtitle: "SERRA DO AÇOR · XISTO",
    ground: "#899780", stone: "#818078", wall: "#c5bca4",
    roof: "#62645c", side: "#77766d", tree: "#52775a",
    water: null, animal: "goat", urban: false, landmark: "chapel",
  },
  "Óbidos": {
    subtitle: "OESTE · VILA MEDIEVAL",
    ground: "#b7a982", stone: "#d0bb91", wall: "#f0e5c8",
    roof: "#a84f42", side: "#c8b796", tree: "#668653",
    water: null, animal: "cat", urban: true, landmark: "castle",
  },
  "Évora": {
    subtitle: "ALENTEJO · PLANÍCIE",
    ground: "#c1ad70", stone: "#c1ad70", wall: "#f1e6cc",
    roof: "#bd7655", side: "#d7c9a9", tree: "#718349",
    water: null, animal: "dog", urban: false, landmark: "temple",
  },
  "Alvoco da Serra": {
    subtitle: "SERRA DA ESTRELA · VALE DO ALVOCO",
    ground: "#82977e", stone: "#777f75", wall: "#d9d0b8",
    roof: "#79564b", side: "#a9a28d", tree: "#42694e",
    water: "#579eaa", animal: "sheep", urban: false, landmark: "mountain",
  },
  "Aveiro": {
    subtitle: "RIA DE AVEIRO · CANAIS",
    ground: "#a6ad82", stone: "#c2b797", wall: "#e9d7b5",
    roof: "#ba5949", side: "#c7b89a", tree: "#6d875a",
    water: "#4b9eae", animal: "gull", urban: true, landmark: "moliceiro",
  },
  "Porto": {
    subtitle: "PORTO · MARGEM DO DOURO",
    ground: "#b7a47f", stone: "#938d7e", wall: "#d9b786",
    roof: "#a44e42", side: "#b29a79", tree: "#537653",
    water: "#478d9b", animal: "gull", urban: true, highRise: true,
    landmark: "bridge",
  },
  "Gerês": {
    subtitle: "MINHO · PENEDA-GERÊS",
    ground: "#71896c", stone: "#738072", wall: "#c2bba3",
    roof: "#625e50", side: "#98937f", tree: "#376446",
    water: "#5e9f9e", animal: "goat", urban: false, landmark: "waterfall",
  },
  "Lisboa": {
    subtitle: "LISBOA · MARGEM DO TEJO",
    ground: "#b9a887", stone: "#c4b598", wall: "#efe2c4",
    roof: "#c16c50", side: "#cabb9d", tree: "#708653",
    water: "#468f9e", animal: "pigeon", urban: true, highRise: true,
    landmark: "tower",
  },
  "Funchal": {
    subtitle: "MADEIRA · BAÍA E ENCOSTA",
    ground: "#879778", stone: "#aaa58b", wall: "#eee2c6",
    roof: "#b65549", side: "#c8baa0", tree: "#4c7656",
    water: "#438ca2", animal: "gull", urban: true, landmark: "cathedral",
  },
  "Figueiró dos Vinhos": {
    subtitle: "PINHAL INTERIOR · VALE DO ALGE",
    ground: "#87977d", stone: "#aaa48d", wall: "#ede3ca",
    roof: "#ad5e4d", side: "#c4b79d", tree: "#527b59",
    water: null, animal: "dog", urban: false, landmark: "waterfall",
  },
  "Portugal": {
    subtitle: "CENÁRIO DEMONSTRATIVO",
    ground: "#91a17d", stone: "#aaa48d", wall: "#ede3ca",
    roof: "#ad5e4d", side: "#c4b79d", tree: "#527b59",
    water: null, animal: "dog", urban: false, landmark: "chapel",
  },
};

function buildProjection(zones) {
  const isometric = zones.map((zone) => ({
    zone,
    x: zone.x - zone.y * 0.866,
    y: (zone.x + zone.y) * 0.5,
  }));
  const minX = Math.min(...isometric.map((point) => point.x));
  const maxX = Math.max(...isometric.map((point) => point.x));
  const minY = Math.min(...isometric.map((point) => point.y));
  const maxY = Math.max(...isometric.map((point) => point.y));
  const rangeX = maxX - minX || 1;
  const rangeY = maxY - minY || 1;

  return new Map(isometric.map((point) => [
    point.zone.name,
    {
      x: Math.round(54 + ((point.x - minX) / rangeX) * 532),
      y: Math.round(58 + ((point.y - minY) / rangeY) * 254),
    },
  ]));
}

function projectZone(zone) {
  return state.projectedZones.get(zone.name);
}

function rect(ctx, x, y, width, height, color) {
  ctx.fillStyle = color;
  ctx.fillRect(Math.round(x), Math.round(y), Math.round(width), Math.round(height));
}

function polygon(ctx, points, color) {
  ctx.fillStyle = color;
  ctx.beginPath();
  ctx.moveTo(points[0][0], points[0][1]);
  for (const point of points.slice(1)) {
    ctx.lineTo(point[0], point[1]);
  }
  ctx.closePath();
  ctx.fill();
}

function routeSegments(mapData) {
  const zoneByName = new Map(mapData.zones.map((zone) => [zone.name, zone]));
  return mapData.connections.map((connection) => ({
    connection,
    from: projectZone(zoneByName.get(connection.from)),
    to: projectZone(zoneByName.get(connection.to)),
  }));
}

function distanceToSegment(point, from, to) {
  const dx = to.x - from.x;
  const dy = to.y - from.y;
  const lengthSquared = dx * dx + dy * dy;
  const fraction = lengthSquared === 0
    ? 0
    : Math.max(
      0,
      Math.min(
        1,
        ((point.x - from.x) * dx + (point.y - from.y) * dy) /
          lengthSquared,
      ),
    );
  return Math.hypot(
    point.x - (from.x + fraction * dx),
    point.y - (from.y + fraction * dy),
  );
}

function distanceFromRoutes(point, segments) {
  return Math.min(
    ...segments.map((segment) =>
      distanceToSegment(point, segment.from, segment.to),
    ),
  );
}

function addSceneBuildings(candidates, limit, style, occupied, buildings, segments) {
  while (buildings.length < limit && candidates.length) {
    let bestIndex = -1;
    let bestScore = -1;
    for (let index = 0; index < candidates.length; index += 1) {
      const { point } = candidates[index];
      const nearestBuilding = occupied.length
        ? Math.min(
          ...occupied.map(
            (item) => Math.hypot(item.x - point.x, item.y - point.y),
          ),
        )
        : Math.min(
          point.x,
          SCENE_WIDTH - point.x,
          point.y,
          SCENE_HEIGHT - point.y,
        );
      if (nearestBuilding < 34) continue;
      const score = nearestBuilding + distanceFromRoutes(point, segments) * 0.1;
      if (score > bestScore) {
        bestScore = score;
        bestIndex = index;
      }
    }
    if (bestIndex < 0) break;
    const { point, seed } = candidates.splice(bestIndex, 1)[0];
    const variant = Math.abs(seed);
    const baseWidth = style.difficulty >= 2
      ? style.highRise ? 22 : 24
      : style.difficulty === 1
        ? style.urban ? 26 : 29
        : style.urban ? 28 : 33;
    const width = baseWidth + (variant % 3) * 2;
    const highRise = style.highRise &&
      style.difficulty >= 1 &&
      variant % 4 === 0;
    const proposedHeight = highRise
      ? 54 + (variant % 4) * 17
      : 16 + (variant % 5) * (style.urban ? 8 : 5) + style.difficulty * 3;
    const shop = style.urban &&
      variant % (style.difficulty >= 2 ? 2 : 4) === 0;
    buildings.push({
      ...point,
      width,
      depth: Math.round(width * 0.58),
      height: Math.min(
        Math.max(proposedHeight, shop && !highRise ? 27 : 12),
        Math.max(12, point.y - 66),
      ),
      variant: seed,
      shop,
      highRise,
    });
    occupied.push(point);
  }
}

function overlapsPark(point, park, margin = 0) {
  return Math.abs(point.x - park.x) < park.width / 2 + margin &&
    Math.abs(point.y - park.y) < park.height / 2 + margin;
}

function makeParks(style, segments) {
  const desired = 1 + style.difficulty;
  const candidates = [];
  for (let row = 0; row < 5; row += 1) {
    for (let column = 0; column < 8; column += 1) {
      const point = {
        x: 45 + column * 78 + (row % 2) * 15,
        y: 82 + row * 64,
      };
      if (point.x > 610 || point.y > 340) continue;
      candidates.push({
        ...point,
        distance: distanceFromRoutes(point, segments),
        width: style.urban ? 58 : 66,
        height: style.urban ? 40 : 46,
      });
    }
  }
  candidates.sort((left, right) => right.distance - left.distance);

  const parks = [];
  for (const candidate of candidates) {
    if (parks.length >= desired) break;
    if (candidate.distance < Math.max(candidate.width, candidate.height) / 2 + 8) {
      continue;
    }
    if (parks.some((park) => overlapsPark(candidate, park, 16))) continue;
    parks.push(candidate);
  }
  return parks;
}

function makeSceneLayout(mapData) {
  const locality = mapData.scenario.locality;
  const difficulty = Math.max(
    0,
    ["easy", "medium", "hard", "challenger"].indexOf(mapData.level),
  );
  const style = {
    ...(sceneStyles[locality] || sceneStyles.Portugal),
    difficulty,
  };
  const segments = routeSegments(mapData);
  const parks = makeParks(style, segments);
  const buildings = [];
  const occupied = [];
  const roadClearance = mapData.zones.length > 30
    ? 20
    : mapData.zones.length > 12
      ? 19
      : 27;
  const densityPenalty = Math.min(9, Math.floor(mapData.connections.length / 12));
  const buildingLimit = Math.max(
    23,
    [27, 35, 44, 52][difficulty] +
      (style.urban ? 7 : 0) -
      densityPenalty,
  );

  const corridorCandidates = [];
  for (const [segmentIndex, segment] of segments.entries()) {
    const dx = segment.to.x - segment.from.x;
    const dy = segment.to.y - segment.from.y;
    const length = Math.hypot(dx, dy) || 1;
    const normal = { x: -dy / length, y: dx / length };
    for (const [fractionIndex, fraction] of [0.2, 0.5, 0.8].entries()) {
      for (const side of [-1, 1]) {
        const offset = roadClearance + 20 + (fractionIndex % 2) * 5;
        const point = {
          x: Math.round(
            segment.from.x + dx * fraction + normal.x * side * offset,
          ),
          y: Math.round(
            segment.from.y + dy * fraction + normal.y * side * offset,
          ),
        };
        if (
          point.x < 16 ||
          point.x > 624 ||
          point.y < 42 ||
          point.y > 348 ||
          distanceFromRoutes(point, segments) < roadClearance ||
          parks.some((park) => overlapsPark(point, park, 18))
        ) continue;
        corridorCandidates.push({
          point,
          seed: segmentIndex * 31 + fractionIndex * 7 + side * 3,
        });
      }
    }
  }
  addSceneBuildings(
    corridorCandidates,
    buildingLimit,
    style,
    occupied,
    buildings,
    segments,
  );

  const buildingCandidates = [];
  for (let row = 0; row < 11; row += 1) {
    for (let column = 0; column < 16; column += 1) {
      const seed = row * 37 + column * 19;
      const point = {
        x: 18 + column * 41 + (row % 2) * 19 + (seed % 7),
        y: 49 + row * 28 + (seed % 5),
      };
      if (
        point.x > 620 ||
        point.y > 348 ||
        distanceFromRoutes(point, segments) < roadClearance ||
        parks.some((park) => overlapsPark(point, park, 18))
      ) continue;
      buildingCandidates.push({ point, seed });
    }
  }
  addSceneBuildings(
    buildingCandidates,
    buildingLimit,
    style,
    occupied,
    buildings,
    segments,
  );

  const landmarkCandidates = [
    { x: 77, y: 75 }, { x: 559, y: 75 },
    { x: 77, y: 316 }, { x: 559, y: 316 },
    { x: 316, y: 73 }, { x: 316, y: 318 },
  ];
  landmarkCandidates.sort(
    (left, right) =>
      distanceFromRoutes(right, segments) -
      distanceFromRoutes(left, segments),
  );
  const landmark = landmarkCandidates.find(
    (point) =>
      point.y > 48 &&
      distanceFromRoutes(point, segments) > roadClearance + 12 &&
      !parks.some((park) => overlapsPark(point, park, 24)) &&
      !occupied.some(
        (item) => Math.hypot(item.x - point.x, item.y - point.y) < 45,
      ),
  ) || landmarkCandidates[0];
  occupied.push(landmark);

  const trees = [];
  const people = [];
  const animals = [];
  const lifeCandidates = [];
  for (let row = 0; row < 14 + difficulty; row += 1) {
    for (let column = 0; column < 20 + difficulty * 2; column += 1) {
      const seed = row * 29 + column * 43;
      const point = {
        x: 13 + column * 27 + (row % 2) * 12 + (seed % 5),
        y: 43 + row * 20 + (seed % 3),
      };
      if (
        point.x > 628 ||
        point.y > 353 ||
        distanceFromRoutes(point, segments) < roadClearance + 5 ||
        occupied.some(
          (item) => Math.hypot(item.x - point.x, item.y - point.y) < 23,
        )
      ) continue;
      lifeCandidates.push({ point, seed });
    }
  }
  lifeCandidates.sort(
    (left, right) =>
      (left.seed * 71 % 991) - (right.seed * 71 % 991),
  );
  const treeLimit = [11, 13, 16, 19][difficulty] +
    (style.urban ? -3 : 2);
  const peopleLimit = [3, 5, 7, 9][difficulty] +
    (style.urban ? 2 : 0);
  const animalLimit = [3, 3, 4, 5][difficulty];
  for (const candidate of lifeCandidates) {
    const { point, seed } = candidate;
    if (
      occupied.some(
        (item) => Math.hypot(item.x - point.x, item.y - point.y) < 23,
      )
    ) continue;

    if (trees.length < treeLimit && seed % 4 === 0) {
      trees.push(point);
      occupied.push(point);
    } else if (people.length < peopleLimit && seed % 5 === 1) {
      people.push(point);
      occupied.push(point);
    } else if (animals.length < animalLimit && seed % 11 === 2) {
      animals.push(point);
      occupied.push(point);
    }
  }

  return { style, segments, parks, buildings, landmark, trees, people, animals };
}

function drawGround(ctx, style) {
  rect(ctx, 0, 0, SCENE_WIDTH, SCENE_HEIGHT, style.ground);
  for (let row = -1; row < 9; row += 1) {
    for (let column = -1; column < 14; column += 1) {
      const x = column * 58 + (row % 2) * 29;
      const y = row * 43;
      if ((row * 11 + column * 7) % 4 === 0) {
        polygon(
          ctx,
          [[x, y + 9], [x + 29, y], [x + 58, y + 9], [x + 29, y + 18]],
          "rgb(255 246 217 / 8%)",
        );
      }
    }
  }

  const groundColors = [
    "rgb(244 229 185 / 17%)",
    "rgb(48 67 52 / 13%)",
    "rgb(255 249 221 / 11%)",
  ];
  for (let row = 0; row < 24; row += 1) {
    for (let column = 0; column < 43; column += 1) {
      const seed = row * 73 + column * 37;
      if (seed % 5 === 0 || seed % 11 === 1) {
        const x = column * 16 + (row % 2) * 7 + (seed % 5);
        const y = row * 15 + (seed % 7);
        rect(
          ctx,
          x,
          y,
          seed % 3 === 0 ? 4 : 2,
          seed % 4 === 0 ? 3 : 2,
          groundColors[seed % groundColors.length],
        );
      }
    }
  }

  ctx.strokeStyle = "rgb(49 67 57 / 12%)";
  ctx.lineWidth = 1;
  const textureSpacing = [64, 72, 82, 92][style.difficulty];
  for (let offset = -360; offset <= 800; offset += textureSpacing) {
    ctx.beginPath();
    ctx.moveTo(offset, 0);
    ctx.lineTo(offset + 180, SCENE_HEIGHT);
    ctx.moveTo(offset, SCENE_HEIGHT);
    ctx.lineTo(offset + 180, 0);
    ctx.stroke();
  }

  if (style.water) {
    polygon(
      ctx,
      [[0, 271], [93, 231], [151, 273], [72, 360], [0, 360]],
      style.water,
    );
    polygon(
      ctx,
      [[0, 271], [93, 231], [101, 237], [10, 282]],
      "#c5d6b1",
    );
    for (let index = 0; index < 5; index += 1) {
      rect(ctx, 12 + index * 13, 300 + index * 7, 20, 2, "rgb(211 237 218 / 50%)");
    }
    for (let index = 0; index < 12; index += 1) {
      const x = 12 + (index * 29) % 120;
      const y = 282 + (index * 17) % 69;
      rect(ctx, x, y, 5 + index % 4, 2, "rgb(222 244 222 / 36%)");
    }
  } else if (localityIsMountain(style)) {
    polygon(ctx, [[0, 0], [205, 0], [109, 91], [0, 142]], "rgb(63 92 76 / 18%)");
    polygon(ctx, [[0, 0], [71, 0], [0, 72]], "rgb(233 228 198 / 35%)");
  } else {
    polygon(ctx, [[0, 288], [92, 258], [159, 315], [105, 360], [0, 360]], style.stone);
  }
}

function drawSecondaryStreets(ctx, style) {
  if (style.difficulty === 0) return;
  const spacing = [180, 154, 132, 112][style.difficulty];
  ctx.save();
  ctx.strokeStyle = style.urban
    ? "rgb(61 69 60 / 20%)"
    : "rgb(61 69 60 / 15%)";
  ctx.lineWidth = style.urban ? 5 : 4;
  ctx.setLineDash([12, 14]);
  for (let offset = -390; offset <= 820; offset += spacing) {
    ctx.beginPath();
    ctx.moveTo(offset, 0);
    ctx.lineTo(offset + 180, SCENE_HEIGHT);
    ctx.moveTo(offset, SCENE_HEIGHT);
    ctx.lineTo(offset + 180, 0);
    ctx.stroke();
  }
  ctx.restore();
}

function drawPark(ctx, park, style, index) {
  const { x, y, width, height } = park;
  polygon(ctx, [
    [x, y - height / 2],
    [x + width / 2, y],
    [x, y + height / 2],
    [x - width / 2, y],
  ], index % 2 ? "#829c6d" : "#91a978");
  polygon(ctx, [
    [x - width * 0.3, y],
    [x, y - height * 0.3],
    [x + width * 0.3, y],
    [x, y + height * 0.3],
  ], "#d5c69c");
  rect(ctx, x + width * 0.16, y - 4, 12, 3, "#795b43");
  rect(ctx, x + width * 0.18, y - 2, 2, 5, "#66513e");
  rect(ctx, x + width * 0.3, y - 2, 2, 5, "#66513e");
  drawTree(ctx, { x: x - width * 0.23, y: y + 7 }, style, index);
  drawTree(ctx, { x: x + width * 0.27, y: y + 10 }, style, index + 1);
  const signY = y + height * 0.16;
  rect(ctx, x - width * 0.23, signY, width * 0.46, 8, "#355b47");
  ctx.fillStyle = "#fff4d7";
  ctx.textAlign = "center";
  ctx.font = "bold 5px 'Courier New', monospace";
  ctx.fillText("JARDIM", x, signY + 6);
  if (style.difficulty >= 2) {
    rect(ctx, x - 5, y + height * 0.2, 10, 4, "#d68d57");
    rect(ctx, x - 5, y + height * 0.2 + 4, 2, 5, "#755a43");
    rect(ctx, x + 3, y + height * 0.2 + 4, 2, 5, "#755a43");
  }
}

function localityIsMountain(style) {
  return style.animal === "goat" || style.animal === "sheep";
}

function drawIsometricBuilding(ctx, building, style) {
  const { x, y, width, depth, height, variant } = building;
  const halfWidth = width / 2;
  const halfDepth = depth / 2;
  const back = [x, y - halfDepth];
  const right = [x + halfWidth, y];
  const front = [x, y + halfDepth];
  const left = [x - halfWidth, y];
  const backTop = [back[0], back[1] - height];
  const rightTop = [right[0], right[1] - height];
  const frontTop = [front[0], front[1] - height];
  const leftTop = [left[0], left[1] - height];
  const wall = variant % 3 === 0 ? style.wall : style.stone;
  const roof = variant % 4 === 0 ? "#cb9c56" : style.roof;

  polygon(ctx, [
    [x - halfWidth - 5, y + 2],
    [x + 2, y - halfDepth + 3],
    [x + halfWidth + 8, y + 3],
    [x, y + halfDepth + 8],
  ], "rgb(37 48 41 / 24%)");
  polygon(ctx, [left, front, frontTop, leftTop], style.side);
  polygon(ctx, [right, front, frontTop, rightTop], wall);
  polygon(ctx, [backTop, rightTop, frontTop, leftTop], roof);

  ctx.save();
  ctx.beginPath();
  ctx.moveTo(...left);
  ctx.lineTo(...front);
  ctx.lineTo(...frontTop);
  ctx.lineTo(...leftTop);
  ctx.closePath();
  ctx.clip();
  for (let row = 0; row < height; row += 7) {
    const textureY = y - row - 4;
    const textureX = x - halfWidth + ((row + variant) % 9);
    rect(ctx, textureX, textureY, 3 + (row % 3), 2, "rgb(255 248 224 / 19%)");
    if ((row + variant) % 2 === 0) {
      rect(ctx, textureX + 9, textureY + 3, 2, 2, "rgb(54 54 46 / 13%)");
    }
  }
  ctx.restore();

  ctx.save();
  ctx.beginPath();
  ctx.moveTo(...backTop);
  ctx.lineTo(...rightTop);
  ctx.lineTo(...frontTop);
  ctx.lineTo(...leftTop);
  ctx.closePath();
  ctx.clip();
  ctx.strokeStyle = "rgb(72 56 43 / 20%)";
  ctx.lineWidth = 1;
  for (let offset = -width; offset < width + height; offset += 8) {
    ctx.beginPath();
    ctx.moveTo(x - halfWidth + offset, y - height);
    ctx.lineTo(x - halfWidth + offset - height * 0.45, y);
    ctx.stroke();
  }
  ctx.restore();

  const windowColor = "#527b83";
  const floors = Math.max(1, Math.floor((height - 4) / 10));
  for (let floor = 0; floor < floors; floor += 1) {
    const windowY = y - 7 - floor * 10;
    rect(ctx, x - halfWidth * 0.53, windowY - 5, 4, 5, windowColor);
    rect(ctx, x + halfWidth * 0.2, windowY - 5, 4, 5, windowColor);
    rect(ctx, x - halfWidth * 0.53, windowY - 5, 4, 1, "#f2db9e");
    rect(ctx, x + halfWidth * 0.2, windowY - 5, 4, 1, "#f2db9e");
  }
  if (building.shop) {
    const signWidth = Math.min(width - 4, 42);
    const signY = y - Math.min(height * 0.72, 18);
    rect(ctx, x - signWidth / 2, signY - 5, signWidth, 8, "#f1dfb6");
    for (let stripe = 0; stripe < Math.floor(signWidth / 8); stripe += 1) {
      rect(
        ctx,
        x - signWidth / 2 + stripe * 8,
        signY - 5,
        4,
        2,
        stripe % 2 ? style.roof : "#f4e9cd",
      );
    }
    ctx.save();
    ctx.beginPath();
    ctx.rect(x - signWidth / 2 + 1, signY - 3, signWidth - 2, 6);
    ctx.clip();
    ctx.fillStyle = "#493f32";
    ctx.textAlign = "center";
    ctx.font = "bold 6px 'Courier New', monospace";
    ctx.fillText(
      ["CAFÉ", "LOJA", "PADARIA", "MERCADO"][Math.abs(variant) % 4],
      x,
      signY + 2,
    );
    ctx.restore();
    rect(ctx, x - 3, y - 9, 6, 9, "#795b43");
  } else {
    rect(ctx, x - 4, y - 12, 8, 13, "#795b43");
  }
  if (building.highRise) {
    rect(ctx, x - 2, y - height - 6, 4, 6, "#77756a");
    rect(ctx, x - 1, y - height - 11, 2, 5, "#a9a28d");
  }
}

function drawTree(ctx, point, style, index) {
  const { x, y } = point;
  const shade = index % 2 ? "#3c684a" : style.tree;
  polygon(ctx, [
    [x - 12, y - 5], [x, y - 13], [x + 12, y - 5], [x, y + 2],
  ], "rgb(36 57 43 / 24%)");
  rect(ctx, x - 3, y - 14, 6, 18, "#76583f");
  polygon(ctx, [
    [x, y - 53], [x + 16, y - 30], [x + 11, y - 18],
    [x, y - 10], [x - 11, y - 18], [x - 16, y - 30],
  ], shade);
  polygon(ctx, [
    [x, y - 45], [x + 10, y - 29], [x, y - 23], [x - 9, y - 30],
  ], "#80a66b");
}

function drawPerson(ctx, point, index) {
  const { x, y } = point;
  const skinTones = ["#d9a577", "#bd7959", "#ecc498", "#94634b"];
  const clothes = ["#3e7182", "#bb5b49", "#d0a343", "#638253", "#805d8c"];
  rect(ctx, x - 5, y + 1, 12, 3, "rgb(35 48 42 / 25%)");
  rect(ctx, x - 3, y - 18, 7, 7, skinTones[index % skinTones.length]);
  rect(ctx, x - 4, y - 20, 8, 3, "#493d32");
  rect(ctx, x - 5, y - 11, 11, 8, clothes[index % clothes.length]);
  rect(ctx, x - 6, y - 10, 3, 7, skinTones[index % skinTones.length]);
  rect(ctx, x + 5, y - 10, 3, 7, skinTones[index % skinTones.length]);
  rect(ctx, x - 4, y - 3, 3, 6, "#344750");
  rect(ctx, x + 1, y - 3, 3, 6, "#344750");
  rect(ctx, x - 6, y + 2, 5, 2, "#493d32");
  rect(ctx, x + 1, y + 2, 5, 2, "#493d32");
}

function drawAnimal(ctx, point, kind, index) {
  const { x, y } = point;
  const coat = index % 2 ? "#eee2c3" : "#b98757";
  rect(ctx, x - 10, y - 3, 19, 3, "rgb(35 48 42 / 22%)");
  if (kind === "gull" || kind === "pigeon") {
    polygon(ctx, [[x - 10, y - 5], [x - 3, y - 10], [x, y - 5]], "#f1eee0");
    polygon(ctx, [[x, y - 5], [x + 5, y - 10], [x + 10, y - 5]], "#d7dfdc");
    rect(ctx, x - 2, y - 5, 6, 4, "#526d71");
    rect(ctx, x + 4, y - 5, 3, 2, "#c98943");
    return;
  }
  rect(ctx, x - 7, y - 10, 13, 7, kind === "dog" ? "#ad7951" : coat);
  rect(ctx, x + 4, y - 12, 7, 6, coat);
  rect(ctx, x + 9, y - 10, 2, 2, "#493d32");
  rect(ctx, x - 5, y - 4, 2, 5, "#554a3b");
  rect(ctx, x + 3, y - 4, 2, 5, "#554a3b");
  if (kind === "goat") {
    polygon(ctx, [[x + 5, y - 12], [x + 6, y - 17], [x + 8, y - 12]], "#e8d8ae");
    rect(ctx, x + 7, y - 16, 2, 4, "#d7c391");
  } else if (kind === "cat") {
    polygon(ctx, [[x + 4, y - 10], [x + 5, y - 15], [x + 8, y - 10]], coat);
    polygon(ctx, [[x + 8, y - 10], [x + 11, y - 15], [x + 12, y - 9]], coat);
    rect(ctx, x - 10, y - 9, 4, 2, coat);
  } else {
    rect(ctx, x - 11, y - 10, 5, 2, coat);
  }
}

function drawLandmark(ctx, point, style) {
  const { x, y } = point;
  polygon(ctx, [
    [x - 34, y], [x, y - 18], [x + 34, y], [x, y + 18],
  ], "#d5c8a4");
  if (style.landmark === "castle") {
    rect(ctx, x - 26, y - 38, 52, 32, "#ad9873");
    rect(ctx, x - 29, y - 44, 13, 9, "#89795f");
    rect(ctx, x - 6, y - 48, 14, 12, "#89795f");
    rect(ctx, x + 17, y - 44, 13, 9, "#89795f");
    rect(ctx, x - 5, y - 19, 11, 13, "#5e5142");
    for (let index = 0; index < 4; index += 1) {
      rect(ctx, x - 20 + index * 13, y - 31, 5, 7, "#61777a");
    }
  } else if (style.landmark === "temple") {
    polygon(ctx, [[x - 26, y - 38], [x, y - 52], [x + 26, y - 38]], "#c4ad78");
    rect(ctx, x - 28, y - 37, 56, 6, "#e2d2ae");
    for (let index = 0; index < 5; index += 1) {
      rect(ctx, x - 23 + index * 11, y - 32, 5, 26, "#ebdfc5");
    }
    rect(ctx, x - 32, y - 6, 64, 6, "#9d8a68");
  } else if (style.landmark === "bridge") {
    rect(ctx, x - 30, y - 30, 60, 5, "#555b58");
    polygon(ctx, [[x - 27, y - 25], [x - 15, y - 4], [x - 3, y - 25]], "#555b58");
    polygon(ctx, [[x + 3, y - 25], [x + 15, y - 4], [x + 27, y - 25]], "#555b58");
    rect(ctx, x - 34, y - 4, 68, 5, "#555b58");
    rect(ctx, x - 33, y - 33, 6, 7, "#d9b786");
    rect(ctx, x + 27, y - 33, 6, 7, "#d9b786");
  } else if (style.landmark === "tower") {
    rect(ctx, x - 23, y - 39, 46, 34, "#d6c193");
    rect(ctx, x - 28, y - 46, 56, 8, "#b9a171");
    rect(ctx, x - 13, y - 54, 26, 8, "#c7b181");
    rect(ctx, x - 16, y - 31, 7, 11, "#5d777b");
    rect(ctx, x + 9, y - 31, 7, 11, "#5d777b");
    rect(ctx, x - 5, y - 16, 10, 11, "#785a43");
  } else if (style.landmark === "moliceiro") {
    rect(ctx, x - 35, y - 13, 70, 8, style.water || "#4b9eae");
    polygon(ctx, [[x - 24, y - 18], [x + 25, y - 18], [x + 17, y - 7], [x - 31, y - 7]], "#c65f49");
    rect(ctx, x - 3, y - 33, 6, 15, "#544d42");
    polygon(ctx, [[x - 18, y - 32], [x - 4, y - 32], [x - 7, y - 20]], "#f0d071");
    rect(ctx, x - 34, y - 6, 68, 4, "#d4c199");
  } else if (style.landmark === "mountain" || style.landmark === "waterfall") {
    polygon(ctx, [[x - 35, y - 6], [x - 7, y - 49], [x + 12, y - 21], [x + 26, y - 39], [x + 40, y - 6]], "#667f71");
    polygon(ctx, [[x - 14, y - 39], [x - 7, y - 49], [x + 1, y - 36]], "#eee8d1");
    if (style.landmark === "waterfall") {
      rect(ctx, x + 8, y - 30, 5, 20, "#78bdc1");
      rect(ctx, x + 1, y - 11, 20, 4, "#d8e6d0");
    }
  } else if (style.landmark === "cathedral") {
    rect(ctx, x - 22, y - 36, 44, 30, "#e8ddc1");
    polygon(ctx, [[x - 25, y - 35], [x, y - 52], [x + 25, y - 35]], "#b85b4d");
    rect(ctx, x - 5, y - 47, 10, 11, "#c4b28b");
    rect(ctx, x - 5, y - 18, 10, 12, "#765a44");
    rect(ctx, x - 29, y - 6, 58, 5, style.water || "#438ca2");
  } else {
    rect(ctx, x - 22, y - 31, 44, 25, style.wall);
    polygon(ctx, [[x - 25, y - 31], [x, y - 45], [x + 25, y - 31]], style.roof);
    rect(ctx, x - 30, y - 41, 12, 35, style.stone);
    polygon(ctx, [[x - 32, y - 41], [x - 24, y - 52], [x - 16, y - 41]], style.roof);
    rect(ctx, x - 3, y - 20, 7, 14, "#765a44");
  }
}

function drawSceneTitle(ctx, locality, style, segments) {
  const left = [13, SCENE_WIDTH - 290].sort(
    (first, second) =>
      distanceFromRoutes(
        { x: second + 138, y: 36 },
        segments,
      ) -
      distanceFromRoutes(
        { x: first + 138, y: 36 },
        segments,
      ),
  )[0];
  rect(ctx, left, 13, 277, 47, "rgb(34 53 56 / 94%)");
  rect(ctx, left, 13, 6, 47, "#e4b54e");
  ctx.fillStyle = "#fff8e4";
  ctx.textAlign = "left";
  ctx.font = "bold 18px 'Courier New', monospace";
  ctx.fillText(locality.toLocaleUpperCase("pt-PT"), left + 17, 35);
  ctx.fillStyle = "#dfd2ad";
  ctx.font = "11px 'Courier New', monospace";
  ctx.fillText(style.subtitle, left + 17, 51);
}

function drawPixelScene(ctx, locality, layout) {
  const style = layout.style;
  drawGround(ctx, style);
  drawSecondaryStreets(ctx, style);
  for (const [index, park] of layout.parks.entries()) {
    drawPark(ctx, park, style, index);
  }

  for (const segment of layout.segments) {
    const density = state.mapData.zones.length > 30 ? 6 : 11;
    ctx.lineCap = "round";
    ctx.strokeStyle = "rgb(43 53 48 / 30%)";
    ctx.lineWidth = density + 7;
    ctx.beginPath();
    ctx.moveTo(segment.from.x, segment.from.y + 3);
    ctx.lineTo(segment.to.x, segment.to.y + 3);
    ctx.stroke();
    ctx.strokeStyle = "#6e6c60";
    ctx.lineWidth = density + 2;
    ctx.beginPath();
    ctx.moveTo(segment.from.x, segment.from.y);
    ctx.lineTo(segment.to.x, segment.to.y);
    ctx.stroke();
    ctx.strokeStyle = state.mapData.zones.length > 30 ? "#aaa38e" : "#c2b493";
    ctx.lineWidth = density;
    ctx.beginPath();
    ctx.moveTo(segment.from.x, segment.from.y);
    ctx.lineTo(segment.to.x, segment.to.y);
    ctx.stroke();
    ctx.strokeStyle = "rgb(250 244 219 / 75%)";
    ctx.lineWidth = 2;
    ctx.setLineDash([8, 9]);
    ctx.beginPath();
    ctx.moveTo(segment.from.x, segment.from.y);
    ctx.lineTo(segment.to.x, segment.to.y);
    ctx.stroke();
    ctx.setLineDash([]);
  }

  for (const building of layout.buildings) {
    drawIsometricBuilding(ctx, building, style);
  }
  for (const [index, tree] of layout.trees.entries()) {
    drawTree(ctx, tree, style, index);
  }
  for (const [index, person] of layout.people.entries()) {
    drawPerson(ctx, person, index);
  }
  for (const [index, animal] of layout.animals.entries()) {
    drawAnimal(ctx, animal, style.animal, index);
  }
  drawLandmark(ctx, layout.landmark, style);
  drawSceneTitle(ctx, locality, style, layout.segments);
}

function zoneColor(zone) {
  if (zone.role === "start_hub") return "#72c98d";
  if (zone.role === "end_hub") return "#e97f63";
  if (zone.type === "blocked") return "#6d7272";
  if (zone.type === "restricted") return "#df7669";
  if (zone.type === "priority") return "#75af79";
  const palette = {
    red: "#d9665b", green: "#4b946c", yellow: "#deb74d",
    blue: "#518abd", purple: "#8a70aa", magenta: "#b36b9c",
    cyan: "#4ba8ad", orange: "#dc8b4b", gold: "#d0a934",
    violet: "#855da7", crimson: "#b94f59", lime: "#7ea347",
  };
  return palette[(zone.color || "").toLowerCase()] || "#e8ca76";
}

function drawZoneLabel(ctx, zone, point, occupiedLabels) {
  const label = zone.name.length > 18
    ? `${zone.name.slice(0, 17)}…`
    : zone.name;
  ctx.font = "bold 14px 'Courier New', monospace";
  const width = Math.min(205, Math.ceil(ctx.measureText(label).width + 16));
  const height = 25;
  const candidates = [
    { x: point.x + 14, y: point.y - height - 12 },
    { x: point.x - width - 14, y: point.y - height - 12 },
    { x: point.x + 14, y: point.y + 13 },
    { x: point.x - width - 14, y: point.y + 13 },
  ];
  const position = candidates.find((candidate) => {
    candidate.x = Math.max(5, Math.min(SCENE_WIDTH - width - 5, candidate.x));
    candidate.y = Math.max(5, Math.min(SCENE_HEIGHT - height - 5, candidate.y));
    return !occupiedLabels.some((labelBox) =>
      candidate.x < labelBox.x + labelBox.width + 5 &&
      candidate.x + width + 5 > labelBox.x &&
      candidate.y < labelBox.y + labelBox.height + 4 &&
      candidate.y + height + 4 > labelBox.y,
    );
  });
  if (!position) return;

  rect(ctx, position.x - 2, position.y + 2, width + 4, height + 2, "rgb(28 43 45 / 30%)");
  rect(ctx, position.x, position.y, width, height, "#263c43");
  rect(ctx, position.x, position.y, 4, height, zoneColor(zone));
  ctx.fillStyle = "#fff9e8";
  ctx.font = "bold 14px 'Courier New', monospace";
  ctx.textAlign = "left";
  ctx.fillText(label, position.x + 10, position.y + 17);
  occupiedLabels.push({ ...position, width, height });
}

function drawNetwork(ctx) {
  const current = state.mapData.frames[state.frameIndex];
  const occupied = new Set(
    current.drones.filter((drone) => drone.zone).map((drone) => drone.zone),
  );
  const pickupZones = new Set(
    state.mapData.frames.flatMap((frame) =>
      frame.drones
        .filter((drone) => drone.status === "Encomenda recolhida")
        .map((drone) => drone.zone),
    ),
  );

  if (state.mapData.connections.length <= 12) {
    for (const segment of state.scenery.segments) {
      const { connection, from, to } = segment;
      const midX = Math.round((from.x + to.x) / 2);
      const midY = Math.round((from.y + to.y) / 2);
      rect(ctx, midX - 15, midY - 13, 30, 22, "#263c43");
      rect(ctx, midX - 12, midY - 10, 24, 16, "#fff5d8");
      ctx.fillStyle = "#344a4c";
      ctx.font = "bold 11px 'Courier New', monospace";
      ctx.textAlign = "center";
      ctx.fillText(`CAP ${connection.capacity}`, midX, midY + 2);
    }
  }

  const occupiedLabels = [];
  for (const zone of state.mapData.zones) {
    const point = projectZone(zone);
    const fill = zoneColor(zone);
    const radius = state.mapData.zones.length > 30
      ? zone.role === "hub" ? 4 : 7
      : zone.role === "hub" ? 9 : 12;
    const border = state.mapData.zones.length > 30 ? 2 : 3;

    ctx.beginPath();
    ctx.fillStyle = "rgb(30 45 45 / 30%)";
    ctx.arc(point.x + 2, point.y + 3, radius + border, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.fillStyle = "#263c43";
    ctx.arc(point.x, point.y, radius + border, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.fillStyle = fill;
    ctx.arc(point.x, point.y, radius, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.strokeStyle = "#fff8df";
    ctx.lineWidth = state.mapData.zones.length > 30 ? 1 : 2;
    ctx.arc(point.x, point.y, Math.max(1, radius - 3), 0, Math.PI * 2);
    ctx.stroke();

    if (zone.role === "start_hub") {
      rect(ctx, point.x - 3, point.y - 3, 6, 6, "#fff8df");
    } else if (zone.role === "end_hub") {
      rect(ctx, point.x - 3, point.y - 3, 6, 6, "#fff8df");
      rect(ctx, point.x - 1, point.y - 6, 2, 12, "#d76556");
    } else if (zone.type === "blocked") {
      ctx.strokeStyle = "#fff8df";
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.moveTo(point.x - 4, point.y - 4);
      ctx.lineTo(point.x + 4, point.y + 4);
      ctx.moveTo(point.x + 4, point.y - 4);
      ctx.lineTo(point.x - 4, point.y + 4);
      ctx.stroke();
    }

    if (occupied.has(zone.name)) {
      ctx.beginPath();
      ctx.strokeStyle = "#fff8df";
      ctx.lineWidth = state.mapData.zones.length > 30 ? 2 : 3;
      ctx.arc(point.x, point.y, radius + 6, 0, Math.PI * 2);
      ctx.stroke();
    }
    if (zone.name === state.hoveredZone) {
      ctx.beginPath();
      ctx.strokeStyle = "#fff0a8";
      ctx.lineWidth = state.mapData.zones.length > 30 ? 2 : 4;
      ctx.arc(
        point.x,
        point.y,
        radius + (state.mapData.zones.length > 30 ? 8 : 12),
        0,
        Math.PI * 2,
      );
      ctx.stroke();
    }
    if (pickupZones.has(zone.name) && zone.role === "hub") {
      rect(ctx, point.x + 7, point.y - 14, 8, 8, "#edb64d");
    }

    if (
      zone.name === state.hoveredZone ||
      (
        !occupied.has(zone.name) &&
        state.mapData.zones.length <= STATIC_ZONE_LABEL_LIMIT
      )
    ) {
      drawZoneLabel(ctx, zone, point, occupiedLabels);
    }
  }
}

function dronePoint(drone, progress) {
  const zoneByName = new Map(state.mapData.zones.map((zone) => [zone.name, zone]));
  if (drone.transit) {
    const from = projectZone(zoneByName.get(drone.transit[0]));
    const to = projectZone(zoneByName.get(drone.transit[1]));
    const fraction = progress * 0.55;
    return {
      x: from.x + (to.x - from.x) * fraction,
      y: from.y + (to.y - from.y) * fraction - Math.sin(progress * Math.PI) * 5,
    };
  }

  const previousFrame = state.mapData.frames[Math.max(state.frameIndex - 1, 0)];
  const previous = previousFrame.drones.find((item) => item.id === drone.id);
  let fromName = previous && previous.zone;
  let toName = drone.zone;
  let fraction = progress;

  if (previous && previous.transit) {
    fromName = previous.transit[0];
    toName = previous.transit[1];
    fraction = 0.55 + progress * 0.45;
  }
  if (fromName && toName && fromName !== toName) {
    const from = projectZone(zoneByName.get(fromName));
    const to = projectZone(zoneByName.get(toName));
    return {
      x: from.x + (to.x - from.x) * fraction,
      y: from.y + (to.y - from.y) * fraction - Math.sin(progress * Math.PI) * 5,
    };
  }
  if (drone.zone) return projectZone(zoneByName.get(drone.zone));
  return projectZone(state.mapData.zones[0]);
}

function droneIsMoving(drone) {
  if (drone.transit) return true;
  const previousFrame = state.mapData.frames[Math.max(state.frameIndex - 1, 0)];
  const previous = previousFrame.drones.find((item) => item.id === drone.id);
  return Boolean(
    previous &&
    (
      previous.zone !== drone.zone ||
      previous.transit && previous.transit[1] === drone.zone
    ),
  );
}

function segmentIntersectsRect(from, to, target, padding) {
  const left = target.x - padding;
  const right = target.x + target.width + padding;
  const top = target.y - padding;
  const bottom = target.y + target.height + padding;
  const dx = to.x - from.x;
  const dy = to.y - from.y;
  let minimum = 0;
  let maximum = 1;

  for (const [start, delta, lower, upper] of [
    [from.x, dx, left, right],
    [from.y, dy, top, bottom],
  ]) {
    if (delta === 0) {
      if (start < lower || start > upper) return false;
      continue;
    }
    let first = (lower - start) / delta;
    let last = (upper - start) / delta;
    if (first > last) [first, last] = [last, first];
    minimum = Math.max(minimum, first);
    maximum = Math.min(maximum, last);
    if (minimum > maximum) return false;
  }
  return true;
}

function rosterOverlaps(roster, other, padding = 0) {
  return (
    roster.x < other.x + other.width + padding &&
    roster.x + roster.width + padding > other.x &&
    roster.y < other.y + other.height + padding &&
    roster.y + roster.height + padding > other.y
  );
}

function findRosterPlacement(zone, width, height, occupiedRosters) {
  const point = projectZone(zone);
  const candidates = [];
  const seen = new Set();
  const addCandidate = (x, y) => {
    const candidate = { x, y, width, height };
    const key = `${x},${y}`;
    if (
      seen.has(key) ||
      x < 4 ||
      y < 4 ||
      x + width > SCENE_WIDTH - 4 ||
      y + height > SCENE_HEIGHT - 4 ||
      Math.hypot(x + width / 2 - point.x, y + height / 2 - point.y) > 180
    ) {
      return;
    }
    seen.add(key);
    candidates.push(candidate);
  };

  for (const direction of [
    [1, 0], [-1, 0], [0, -1], [0, 1],
    [1, -1], [-1, -1], [1, 1], [-1, 1],
  ]) {
    const [dx, dy] = direction;
    addCandidate(
      Math.round(point.x + dx * (width / 2 + 20) - width / 2),
      Math.round(point.y + dy * (height / 2 + 20) - height / 2),
    );
  }

  for (let y = 4; y <= SCENE_HEIGHT - height - 4; y += 12) {
    for (let x = 4; x <= SCENE_WIDTH - width - 4; x += 12) {
      addCandidate(x, y);
    }
  }

  candidates.sort((first, second) =>
    Math.hypot(first.x + width / 2 - point.x, first.y + height / 2 - point.y) -
    Math.hypot(second.x + width / 2 - point.x, second.y + height / 2 - point.y),
  );
  const zones = state.mapData.zones;
  return candidates.find((candidate) => {
    if (occupiedRosters.some((other) => rosterOverlaps(candidate, other, 6))) {
      return false;
    }
    if (zones.some((otherZone) => {
      const otherPoint = projectZone(otherZone);
      return (
        otherPoint.x >= candidate.x - 18 &&
        otherPoint.x <= candidate.x + candidate.width + 18 &&
        otherPoint.y >= candidate.y - 18 &&
        otherPoint.y <= candidate.y + candidate.height + 18
      );
    })) {
      return false;
    }
    return !state.scenery.segments.some((segment) =>
      segmentIntersectsRect(segment.from, segment.to, candidate, 22),
    );
  }) || null;
}

function calculateRosterLayout(frame) {
  const parkedByZone = new Map();
  const movingStartZones = new Set();
  const previousFrame = state.mapData.frames[Math.max(state.frameIndex - 1, 0)];
  const previousById = new Map(
    previousFrame.drones.map((drone) => [drone.id, drone]),
  );

  for (const drone of frame.drones) {
    if (drone.zone && !drone.transit && !droneIsMoving(drone)) {
      const parked = parkedByZone.get(drone.zone) || [];
      parked.push(drone);
      parkedByZone.set(drone.zone, parked);
    } else {
      const previous = previousById.get(drone.id);
      const origin = drone.transit
        ? drone.transit[0]
        : previous && previous.transit
          ? previous.transit[0]
          : previous && previous.zone;
      if (origin) movingStartZones.add(origin);
    }
  }

  const entries = [];
  const fallback = [];
  const occupiedRosters = [];
  for (const [zoneName, drones] of parkedByZone) {
    const zone = state.mapData.zones.find((item) => item.name === zoneName);
    if (drones.length === 1 && !movingStartZones.has(zoneName)) continue;

    const columns = drones.length >= 15 ? 3 : drones.length >= 5 ? 2 : 1;
    const rows = Math.ceil(drones.length / columns);
    const width = Math.max(76, columns * 35 + 12);
    const height = 24 + rows * 14;
    const roster = findRosterPlacement(zone, width, height, occupiedRosters);
    if (roster) occupiedRosters.push(roster);
    else fallback.push({ zone, drones });
    entries.push({ zone, drones, roster });
  }
  return { entries, fallback };
}

function drawDroneRoster(ctx, zone, drones, roster) {
  const columns = drones.length >= 15 ? 3 : drones.length >= 5 ? 2 : 1;
  const cellWidth = 35;
  const { x, y, width } = roster;

  ctx.save();
  rect(ctx, x + 3, y + 3, width, roster.height, "rgb(25 41 43 / 30%)");
  rect(ctx, x, y, width, roster.height, "#263c43");
  rect(ctx, x, y, width, 3, "#e4b54e");
  ctx.fillStyle = "#fff8e6";
  ctx.textAlign = "left";
  ctx.font = "bold 9px 'Courier New', monospace";
  ctx.fillText(zone.name, x + 6, y + 14, width - 25);
  ctx.fillStyle = "#f5cd70";
  ctx.textAlign = "right";
  ctx.fillText(String(drones.length), x + width - 5, y + 14);

  for (const [index, drone] of drones.entries()) {
    const column = index % columns;
    const row = Math.floor(index / columns);
    const tokenX = x + 6 + column * cellWidth;
    const tokenY = y + 19 + row * 14;
    rect(
      ctx,
      tokenX,
      tokenY,
      29,
      11,
      droneColors[(drone.id - 1) % droneColors.length],
    );
    ctx.fillStyle = "#fff8e6";
    ctx.textAlign = "center";
    ctx.font = "bold 8px 'Courier New', monospace";
    ctx.fillText(`D${drone.id}`, tokenX + 14.5, tokenY + 8);
  }
  ctx.restore();
}

function drawDrone(ctx, x, y, drone, timestamp, showLabel = true) {
  const bob = Math.round(Math.sin(timestamp / 150 + drone.id) * 1.5);
  const rotor = Math.floor(timestamp / 100) % 2;
  const centerY = Math.round(y + bob);
  const tint = droneColors[(drone.id - 1) % droneColors.length];

  rect(ctx, x - 13, centerY + 14, 27, 5, "rgb(31 48 44 / 30%)");
  ctx.strokeStyle = "#30424a";
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(x - 4, centerY - 4);
  ctx.lineTo(x - 12, centerY - 12);
  ctx.moveTo(x + 4, centerY - 4);
  ctx.lineTo(x + 12, centerY - 12);
  ctx.moveTo(x - 4, centerY + 4);
  ctx.lineTo(x - 12, centerY + 12);
  ctx.moveTo(x + 4, centerY + 4);
  ctx.lineTo(x + 12, centerY + 12);
  ctx.stroke();

  for (const [dx, dy] of [[-13, -13], [13, -13], [-13, 13], [13, 13]]) {
    rect(ctx, x + dx - 5, centerY + dy - 2, 11, 3, "#33474a");
    rect(
      ctx,
      x + dx - (rotor ? 3 : 5),
      centerY + dy - 4,
      rotor ? 7 : 10,
      2,
      "#e9eee2",
    );
  }
  rect(ctx, x - 7, centerY - 7, 15, 15, "#287d8e");
  rect(ctx, x - 4, centerY - 4, 9, 9, "#eef1df");
  rect(ctx, x - 7, centerY + 4, 5, 4, tint);
  rect(
    ctx,
    x - 6,
    centerY + 10,
    12,
    10,
    drone.parcel_loaded ? "#e6aa42" : "#b9c4b8",
  );
  rect(ctx, x - 4, centerY + 12, 8, 2, "#fff0bd");

  if (showLabel) {
    rect(ctx, x - 18, centerY - 30, 37, 17, "#24383b");
    rect(ctx, x - 15, centerY - 27, 31, 11, tint);
    ctx.fillStyle = "#fff8e6";
    ctx.font = "bold 11px 'Courier New', monospace";
    ctx.textAlign = "center";
    ctx.fillText(`D${drone.id}`, x, centerY - 18);
  }
}

function drawWorld(timestamp = 0, progress = 0) {
  if (!state.mapData) return;
  context.setTransform(1, 0, 0, 1, 0, 0);
  context.clearRect(0, 0, canvas.width, canvas.height);
  drawPixelScene(context, state.mapData.scenario.locality, state.scenery);
  drawNetwork(context);

  const frame = state.mapData.frames[state.frameIndex];
  const movingEntries = frame.drones.filter((drone) =>
    drone.transit || droneIsMoving(drone),
  ).map((drone) => ({
    drone,
    point: dronePoint(drone, progress),
  }));
  const rosteredZones = new Set();
  for (const { zone, drones, roster } of state.rosterLayout.entries) {
    rosteredZones.add(zone.name);
    const point = projectZone(zone);
    const overlapsMovingDrone = movingEntries.some(
      (entry) => Math.hypot(entry.point.x - point.x, entry.point.y - point.y) < 24,
    );
    if (roster) drawDroneRoster(context, zone, drones, roster);
    if (!overlapsMovingDrone) {
      drawDrone(
        context,
        point.x,
        point.y,
        drones[0],
        timestamp,
        drones.length === 1,
      );
    }
  }

  for (const drone of frame.drones) {
    if (
      drone.zone &&
      !drone.transit &&
      !droneIsMoving(drone) &&
      !rosteredZones.has(drone.zone)
    ) {
      const point = projectZone(
        state.mapData.zones.find((zone) => zone.name === drone.zone),
      );
      drawDrone(context, point.x, point.y, drone, timestamp);
    }
  }

  for (const { drone, point } of movingEntries) {
    drawDrone(context, point.x, point.y, drone, timestamp);
  }
}

function formatCapacity(drone) {
  if (drone.link_capacity !== null) {
    return {
      kind: "LINK",
      value: `${drone.link_occupancy}/${drone.link_capacity}`,
      location: drone.link || "shared connection",
    };
  }
  return {
    kind: "ZONE",
    value: `${drone.zone_occupancy}/${drone.zone_capacity === null
      ? "∞"
      : drone.zone_capacity}`,
    location: drone.zone || "in flight",
  };
}

function renderFleet(frame) {
  const delivered = frame.drones.filter((drone) => drone.delivered).length;
  const airborne = frame.drones.filter((drone) => drone.transit).length;
  const cargo = frame.drones.filter((drone) => drone.parcel_loaded).length;
  ui.delivered.textContent = `${delivered} / ${state.mapData.drone_count}`;
  ui.airborne.textContent = String(airborne);
  ui.cargo.textContent = String(cargo);

  state.rosterLayout = calculateRosterLayout(frame);
  ui.checkpointRosters.replaceChildren();
  ui.checkpointRosters.hidden = state.rosterLayout.fallback.length === 0;
  if (state.rosterLayout.fallback.length) {
    const heading = document.createElement("p");
    heading.className = "checkpoint-rosters-heading";
    heading.textContent = "ROUTE-SAFE CHECKPOINT ROSTERS";
    ui.checkpointRosters.append(heading);
  }
  for (const { zone, drones } of state.rosterLayout.fallback) {
    const group = document.createElement("section");
    group.className = "checkpoint-roster";
    const heading = document.createElement("strong");
    heading.textContent = `${zone.name} · ${drones.length}`;
    const ids = document.createElement("span");
    ids.className = "checkpoint-roster-ids";
    for (const drone of drones) {
      const token = document.createElement("span");
      token.className = "checkpoint-roster-id";
      token.textContent = `D${drone.id}`;
      token.style.backgroundColor = droneColors[(drone.id - 1) % droneColors.length];
      ids.append(token);
    }
    group.append(heading, ids);
    ui.checkpointRosters.append(group);
  }

  ui.fleet.replaceChildren();
  for (const drone of frame.drones) {
    const capacity = formatCapacity(drone);
    const card = document.createElement("div");
    card.className = "fleet-card";

    const token = document.createElement("span");
    token.className = "drone-token";
    token.textContent = `D${drone.id}`;
    token.style.backgroundColor = droneColors[(drone.id - 1) % droneColors.length];

    const description = document.createElement("span");
    description.className = "drone-description";
    const title = document.createElement("strong");
    title.textContent = drone.transit
      ? `${drone.transit[0]} → ${drone.transit[1]}`
      : drone.zone || "In flight";
    const detail = document.createElement("small");
    detail.textContent = drone.status;
    description.append(title, detail);

    const capacityValue = document.createElement("span");
    capacityValue.className = "capacity-value";
    capacityValue.textContent = capacity.value;
    const kind = document.createElement("small");
    kind.textContent = `${capacity.kind} CAP`;
    capacityValue.append(kind);

    const cargoTag = document.createElement("span");
    cargoTag.className = `cargo-tag${drone.delivered ? " delivered" : ""}`;
    cargoTag.textContent = drone.delivered
      ? "DONE"
      : drone.parcel_loaded
        ? "PARCEL"
        : "EMPTY";
    card.append(token, description, capacityValue, cargoTag);
    card.title = `${capacity.location}: ${capacity.value} ${capacity.kind.toLowerCase()} capacity`;
    ui.fleet.append(card);
  }
}

function setDeliveryNotice(kind, title, detail) {
  ui.deliveryMessage.dataset.kind = kind;
  ui.deliveryMessageIcon.textContent = kind === "delivered"
    ? "✓"
    : kind === "pickup"
      ? "↑"
      : "!";
  ui.deliveryMessageTitle.textContent = title;
  ui.deliveryMessageDetail.textContent = detail;
}

function updateDeliveryNotice(frame) {
  if (state.frameIndex === 0) return;
  const previous = state.mapData.frames[state.frameIndex - 1];
  const previousById = new Map(
    previous.drones.map((drone) => [drone.id, drone]),
  );
  const pickedUp = frame.drones.filter(
    (drone) =>
      drone.parcel_loaded &&
      !previousById.get(drone.id).parcel_loaded,
  );
  const delivered = frame.drones.filter(
    (drone) =>
      drone.delivered &&
      !previousById.get(drone.id).delivered,
  );

  if (delivered.length) {
    const ids = delivered.map((drone) => `D${drone.id}`).join(", ");
    setDeliveryNotice(
      "delivered",
      "PACKAGE DELIVERED",
      `${ids} ${delivered.length === 1 ? "delivered the parcel" : "delivered their parcels"} ` +
        `to ${delivered.map((drone) => drone.zone).join(", ")}.`,
    );
  } else if (pickedUp.length) {
    const ids = pickedUp.map((drone) => `D${drone.id}`).join(", ");
    setDeliveryNotice(
      "pickup",
      "PACKAGE PICKED UP",
      `${ids} ${pickedUp.length === 1 ? "secured a parcel" : "secured their parcels"} ` +
        `at ${pickedUp.map((drone) => drone.zone).join(", ")}.`,
    );
  }
}

function renderFrame(progress = 0, timestamp = 0) {
  if (!state.mapData) return;
  const frame = state.mapData.frames[state.frameIndex];
  if (state.lastRenderedFrame !== state.frameIndex) {
    ui.turnLabel.textContent =
      `TURN ${frame.turn} / ${state.mapData.turn_count} · ${state.frameIndex + 1}/${state.mapData.frames.length}`;
    ui.caption.textContent = frame.service
      ? `${frame.title} · visual service only; no extra simulation turn`
      : frame.title;
    updateDeliveryNotice(frame);
    renderFleet(frame);
    state.lastRenderedFrame = state.frameIndex;
    updateButtons();
  }
  drawWorld(timestamp, progress);
}

function handleCanvasPointerMove(event) {
  if (!state.mapData) return;
  const bounds = canvas.getBoundingClientRect();
  const point = {
    x: ((event.clientX - bounds.left) / bounds.width) * SCENE_WIDTH,
    y: ((event.clientY - bounds.top) / bounds.height) * SCENE_HEIGHT,
  };
  let nearest = null;
  let nearestDistance = Infinity;
  for (const zone of state.mapData.zones) {
    const zonePoint = projectZone(zone);
    const distance = Math.hypot(point.x - zonePoint.x, point.y - zonePoint.y);
    if (distance < nearestDistance) {
      nearest = zone;
      nearestDistance = distance;
    }
  }

  if (!nearest || nearestDistance > 24) {
    if (state.hoveredZone) {
      state.hoveredZone = null;
      drawWorld();
    }
    ui.zoneTooltip.hidden = true;
    return;
  }

  const changed = state.hoveredZone !== nearest.name;
  state.hoveredZone = nearest.name;
  const role = {
    start_hub: "DRONE STATION",
    hub: "WAYPOINT / PICKUP",
    end_hub: "CUSTOMER",
  }[nearest.role] || nearest.role;
  const capacity = nearest.capacity === null ? "unlimited" : nearest.capacity;
  ui.zoneTooltip.textContent =
    `${nearest.name.toUpperCase()} · ${role}\n` +
    `Map coordinate: (${nearest.x}, ${nearest.y}) · Capacity: ${capacity}`;
  ui.zoneTooltip.style.left =
    `${((event.clientX - bounds.left) / bounds.width) * 100}%`;
  ui.zoneTooltip.style.top =
    `${((event.clientY - bounds.top) / bounds.height) * 100}%`;
  ui.zoneTooltip.hidden = false;
  if (changed) drawWorld();
}

function clearCanvasHover() {
  ui.zoneTooltip.hidden = true;
  if (state.hoveredZone) {
    state.hoveredZone = null;
    drawWorld();
  }
}

function animationTick(timestamp) {
  if (!state.playing || !state.mapData) return;
  const duration = Number(ui.speed.value);
  const progress = Math.min((timestamp - state.frameStarted) / duration, 1);
  renderFrame(progress, timestamp);
  if (progress >= 1) {
    if (state.frameIndex >= state.mapData.frames.length - 1) {
      state.playing = false;
      ui.status.textContent = "ALL PARCELS DELIVERED";
      updateButtons();
      return;
    }
    state.frameIndex += 1;
    state.frameStarted = timestamp;
  }
  requestAnimationFrame(animationTick);
}

function startPlayback() {
  if (!state.mapData) return;
  if (state.playing) {
    state.playing = false;
    ui.status.textContent = "PLAYBACK PAUSED";
    updateButtons();
    renderFrame();
    return;
  }
  if (state.frameIndex >= state.mapData.frames.length - 1) {
    state.frameIndex = 0;
    setDeliveryNotice(
      "ready",
      "READY FOR TAKEOFF",
      "Pickup and delivery updates will appear here.",
    );
  }
  state.playing = true;
  state.frameStarted = performance.now();
  ui.status.textContent = "DELIVERIES IN PROGRESS";
  updateButtons();
  requestAnimationFrame(animationTick);
}

function stepFrame() {
  if (!state.mapData || state.playing) return;
  state.frameIndex = Math.min(
    state.frameIndex + 1,
    state.mapData.frames.length - 1,
  );
  renderFrame();
}

function resetPlayback() {
  if (!state.mapData) return;
  state.playing = false;
  state.frameIndex = 0;
  ui.status.textContent = "LOCAL SIMULATION READY";
  setDeliveryNotice(
    "ready",
    "READY FOR TAKEOFF",
    "Pickup and delivery updates will appear here.",
  );
  updateButtons();
  renderFrame();
}

async function initialize() {
  ui.status.textContent = "CONNECTING TO LOCAL SIMULATOR...";
  try {
    const response = await requestJson("/api/maps");
    state.maps = response.maps;
    if (!state.maps.length) {
      throw new Error("No map files were found in the maps folder.");
    }
    populateLevels();
    ui.level.value = state.maps.some((map) => map.level === "easy")
      ? "easy"
      : state.maps[0].level;
    populateMaps();
    ui.level.addEventListener("change", () => {
      populateMaps();
      loadSelectedMap();
    });
    ui.map.addEventListener("change", loadSelectedMap);
    ui.play.addEventListener("click", startPlayback);
    ui.step.addEventListener("click", stepFrame);
    ui.reset.addEventListener("click", resetPlayback);
    ui.mapExpand.addEventListener("click", () => {
      setMapExpanded(!state.mapExpanded);
    });
    canvas.addEventListener("pointermove", handleCanvasPointerMove);
    canvas.addEventListener("pointerleave", clearCanvasHover);
    window.addEventListener("resize", resizeCanvasDisplay);
    if (typeof ResizeObserver !== "undefined") {
      canvasResizeObserver = new ResizeObserver(resizeCanvasDisplay);
      canvasResizeObserver.observe(canvas.parentElement);
    }
    window.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && state.mapExpanded) {
        setMapExpanded(false);
      }
    });
    ui.speed.addEventListener("input", () => {
      const speed = 650 / Number(ui.speed.value);
      ui.speedLabel.value = `${speed.toFixed(1)}x`;
    });
    ui.speed.dispatchEvent(new Event("input"));
    await loadSelectedMap();
  } catch (error) {
    ui.status.textContent = "LOCAL SIMULATOR UNAVAILABLE";
    ui.caption.textContent = "Start the app with `make run-interactive`.";
    setError(error.message);
  }
}

initialize();
