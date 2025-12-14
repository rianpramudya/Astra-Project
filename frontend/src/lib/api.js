// frontend/src/lib/api.js
import { API_BASE } from "./config";

async function jsonFetch(endpoint, method = "GET", body = null) {
  const options = {
    method,
    // Pastikan header Content-Type selalu ada untuk POST/PUT
    headers: { "Content-Type": "application/json" },
  };
  if (body) options.body = JSON.stringify(body);

  // Melakukan request ke Backend
  const res = await fetch(`${API_BASE}${endpoint}`, options);

  // Jika response bukan 200 OK, lempar error
  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    // tampilkan detail error asli dari FastAPI
    throw new Error(
      typeof errorData.detail === "string"
        ? errorData.detail
        : JSON.stringify(errorData)
    );
  }

  // Menangani kasus jika response body kosong (misalnya DELETE/204 No Content)
  if (res.status === 204 || res.status === 202) {
    return null;
  }

  return res.json();
}

export const api = {
  // --- AUTH (Login) ---
  login: (email, password) =>
    jsonFetch("/auth/login", "POST", { email, password }),

  // --- ASSETS (PART DATABASE) ---
  getAssets: () => jsonFetch("/assets/"),
  createAsset: (assetData) => jsonFetch("/assets/", "POST", assetData),
  updateAsset: (assetId, assetData) =>
    jsonFetch(`/assets/${assetId}`, "PUT", assetData),
  deleteAsset: (assetId) => jsonFetch(`/assets/${assetId}`, "DELETE"),

  getContainers: (search = "", status = "", mode = "live") => {
    const params = new URLSearchParams();
    if (search) params.append("search", search);
    if (status && status !== "All") params.append("status_filter", status);
    params.append("mode", mode); // Kirim mode ke backend
    return jsonFetch(`/containers?${params.toString()}`);
  },
  
  createContainer: (data) => jsonFetch("/containers", "POST", data),
  updateContainer: (id, data) => jsonFetch(`/containers/${id}`, "PUT", data),
  deleteContainer: (id) => jsonFetch(`/containers/${id}`, "DELETE"),

  // --- SHIPPING BOXES ---
  getBoxes: () => jsonFetch("/boxes/"),
  createBox: (boxData) => jsonFetch("/boxes/", "POST", boxData),
  updateBox: (boxId, boxData) => jsonFetch(`/boxes/${boxId}`, "PUT", boxData),
  deleteBox: (boxId) => jsonFetch(`/boxes/${boxId}`, "DELETE"),

  // --- SEGMENT PATTERNS ---
  getSegmentPatterns: () => jsonFetch("/segment-patterns/"),
  createSegmentPattern: (data) => jsonFetch("/segment-patterns/", "POST", data),
  updateSegmentPattern: (id, data) =>
    jsonFetch(`/segment-patterns/${id}`, "PUT", data),
  deleteSegmentPattern: (id) => jsonFetch(`/segment-patterns/${id}`, "DELETE"),

  // 🔥 TAMBAHKAN FUNGSI INI 🔥
  applyContainerPattern: (containerId, patternId) => 
    jsonFetch(`/containers/${containerId}/apply-pattern`, "POST", { pattern_id: patternId }),

  // --- PICKING STATUS (MASTER DATA & MONITORING) ---
  getPickingLines: () => jsonFetch("/picking-status/"),
  createPickingLine: (data) => jsonFetch("/picking-status/", "POST", data),
  updatePickingLine: (id, data) =>
    jsonFetch(`/picking-status/${id}`, "PUT", data),
  deletePickingLine: (id) => jsonFetch(`/picking-status/${id}`, "DELETE"),
  getPickingDashboard: () => jsonFetch("/picking-status/dashboard/status"),

  // --- PACKING STATUS (MASTER DATA & MONITORING) ---
  getPackingLines: () => jsonFetch("/packing-status/"),
  createPackingLine: (data) => jsonFetch("/packing-status/", "POST", data),
  updatePackingLine: (id, data) =>
    jsonFetch(`/packing-status/${id}`, "PUT", data),
  deletePackingLine: (id) => jsonFetch(`/packing-status/${id}`, "DELETE"),
  getPackingDashboard: () => jsonFetch("/packing-status/dashboard/status"),

  // --- 3D SIMULATION (Arrangement) ---
  getArrangements: () => jsonFetch("/simulation-3d/"),
  getArrangementDetail: (id) => jsonFetch(`/simulation-3d/${id}`),
  createArrangement: (data) => jsonFetch("/simulation-3d/", "POST", data),
  updateArrangement: (id, data) =>
    jsonFetch(`/simulation-3d/${id}`, "PUT", data),
  deleteArrangement: (id) => jsonFetch(`/simulation-3d/${id}`, "DELETE"),
  deleteArrangementItem: (itemId) =>
    jsonFetch(`/simulation-3d/items/${itemId}`, "DELETE"),

  // --- SIMULATION LOGIC ---
  // Hapus kurung kurawal { } di argumen ketiga
  runSimulationLogic: (arrangementId, payload) =>
    jsonFetch(`/simulation-3d/${arrangementId}/run`, "POST", payload),

  // --- SIMULATION RESULTS (Legacy/Other) ---
  runSimulation: (containerId, assetIds) =>
    jsonFetch("/simulation/fit", "POST", {
      container_id: containerId,
      asset_ids: assetIds,
    }),
  getSimulationResults: (sessionId) =>
    jsonFetch(`/simulation/${sessionId}/results`),

  // --- CONTAINER 3D VIEW ---
  getContainersFor3D: () => jsonFetch("/container-3d/containers-for-3d"),
  getContainer3DView: (id) => jsonFetch(`/container-3d/${id}`),

  // ==================== ✅ CRUD BOX PLACEMENTS (BARU) ====================

  /**
   * Tambah box manual ke container
   * @param {Object} data - { container_id, asset_id, x, y, z, length, width, height, rotation }
   * @returns {Promise<{success: boolean, message: string, placement_id: string}>}
   */
  addBoxToContainer: (data) =>
    jsonFetch("/container-3d/placements", "POST", data),

  /**
   * Update posisi/rotasi box yang sudah ada
   * @param {string} placementId - UUID placement
   * @param {Object} data - { x?, y?, z?, rotation?, segment_id? }
   * @returns {Promise<{success: boolean, message: string}>}
   */
  updateBoxPosition: (placementId, data) =>
    jsonFetch(`/container-3d/placements/${placementId}`, "PUT", data),

  /**
   * Hapus box dari container
   * @param {string} placementId - UUID placement
   * @returns {Promise<{success: boolean, message: string}>}
   */
  deleteBoxFromContainer: (placementId) =>
    jsonFetch(`/container-3d/placements/${placementId}`, "DELETE"),

  /**
   * Get list asset yang bisa ditambahkan ke container
   * @param {string} search - Search query (optional)
   * @returns {Promise<Array<{id, asset_tag, name, length, width, height, weight, type}>>}
   */
  getAvailableAssets: (search = "") => {
    const endpoint = search
      ? `/container-3d/assets/available?limit=100&search=${encodeURIComponent(
          search
        )}`
      : "/container-3d/assets/available?limit=100";
    return jsonFetch(endpoint);
  },

  // ==================== END CRUD BOX PLACEMENTS ====================

  // --- SHIPMENT HEADERS (UPDATED) ---
  // The backend prefix is "/shipment-headers", so we must use that here.
  getShipmentHeaders: () => jsonFetch("/shipment-headers"),
  createShipmentHeader: (data) => jsonFetch("/shipment-headers", "POST", data),
  deleteShipmentHeader: (id) => jsonFetch(`/shipment-headers/${id}`, "DELETE"),
  generateShipmentFromSimulation: (arrangementId) =>
    jsonFetch(`/shipment-headers/generate/${arrangementId}`, "POST"),

  // --- HISTORY LOGS ---
  getSimulationRuns: () => jsonFetch("/simulation-3d/logs/history"),

  // --- ITEM MAPPINGS (HISTORY) ---
  getItemMappings: (search = "") =>
    jsonFetch(`/item-mappings/?search=${search}&limit=50`),
  generateDummyMapping: (arrId) =>
    jsonFetch(`/item-mappings/generate-dummy/${arrId}`, "POST"),

  // --- PICKING INSTRUCTIONS (HISTORY) ---
  getPickingInstructions: () => jsonFetch("/picking-instructions/"),
  createPickingInstruction: (data) =>
    jsonFetch("/picking-instructions/", "POST", data),
  updatePickingStatus: (id, status) =>
    jsonFetch(`/picking-instructions/${id}/status?status=${status}`, "PUT"),
  deletePickingInstruction: (id) =>
    jsonFetch(`/picking-instructions/${id}`, "DELETE"),
  generateDummyPicking: () =>
    jsonFetch("/picking-instructions/generate-dummy", "POST"),

  // --- PACKING INSTRUCTIONS (HISTORY) ---
  getPackingInstructions: () => jsonFetch("/packing-instructions/"),
  createPackingInstruction: (data) =>
    jsonFetch("/packing-instructions/", "POST", data),
  updatePackingStatus: (id, status) =>
    jsonFetch(`/packing-instructions/${id}/status?status=${status}`, "PUT"),
  deletePackingInstruction: (id) =>
    jsonFetch(`/packing-instructions/${id}`, "DELETE"),
  generateDummyPacking: () =>
    jsonFetch("/packing-instructions/generate-dummy", "POST"),

  // ==================== ✅ PART ASSIGNMENT (BARU) ====================

  /**
   * Tambah part ke container item dengan target segment
   * @param {string} itemId - UUID container_item
   * @param {Object} data - { asset_id, target_segment, quantity, priority }
   * @returns {Promise<Object>}
   */
  addPartToContainerItem: (itemId, data) =>
    jsonFetch(`/simulation-3d/items/${itemId}/parts`, "POST", data),

  /**
   * Get list parts yang di-assign ke container item
   * @param {string} itemId - UUID container_item
   * @returns {Promise<Array>}
   */
  getPartsInContainerItem: (itemId) =>
    jsonFetch(`/simulation-3d/items/${itemId}/parts`),

  /**
   * Update part assignment (segment, quantity, priority)
   * @param {string} partId - UUID part assignment
   * @param {Object} data - { target_segment?, quantity?, priority? }
   * @returns {Promise<Object>}
   */
  updatePartAssignment: (partId, data) =>
    jsonFetch(`/simulation-3d/parts/${partId}`, "PUT", data),

  /**
   * Hapus part dari container item
   * @param {string} partId - UUID part assignment
   * @returns {Promise<null>}
   */
  deletePartAssignment: (partId) =>
    jsonFetch(`/simulation-3d/parts/${partId}`, "DELETE"),

  // ==================== END PART ASSIGNMENT ====================
};
