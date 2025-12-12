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

  // --- CONTAINERS ---
  getContainers: () => jsonFetch("/containers"), // Konsisten tanpa slash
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

  // --- PICKING STATUS ---
  getPickingLines: () => jsonFetch("/picking-status/"),
  createPickingLine: (data) => jsonFetch("/picking-status/", "POST", data),
  updatePickingLine: (id, data) =>
    jsonFetch(`/picking-status/${id}`, "PUT", data),
  deletePickingLine: (id) => jsonFetch(`/picking-status/${id}`, "DELETE"),
  getPickingDashboard: () => jsonFetch("/picking-status/dashboard/status"),

  // --- PACKING STATUS ---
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

  // [BARU] Tambahkan ini untuk Edit
  updateArrangement: (id, data) =>
    jsonFetch(`/simulation-3d/${id}`, "PUT", data),

  // [BARU] Tambahkan ini untuk Hapus satu Plan utuh
  deleteArrangement: (id) => jsonFetch(`/simulation-3d/${id}`, "DELETE"),

  // (Opsional) Tetapkan ini jika backend Anda mendukung hapus per-baris item
  deleteArrangementItem: (itemId) =>
    jsonFetch(`/simulation-3d/items/${itemId}`, "DELETE"),

  // [BARU] Menjalankan simulasi (mengirim daftar part ke backend)
  // Ini menghubungkan Frontend dengan endpoint run_simulation_logic di Python
  runSimulationLogic: (arrangementId, items) => 
      jsonFetch(`/simulation-3d/${arrangementId}/run`, "POST", { items }),

  // --- SIMULATION RUN (Logic Algoritma Lama/Lainnya) ---
  runSimulation: (containerId, assetIds) =>
    jsonFetch("/simulation/fit", "POST", {
      container_id: containerId,
      asset_ids: assetIds,
    }),
  getSimulationResults: (sessionId) =>
    jsonFetch(`/simulation/${sessionId}/results`),

  // --- CONTAINER 3D VIEW ---
  getContainersFor3D: () => jsonFetch("/containers"),
  getContainer3DView: (id) => jsonFetch(`/container-3d/${id}`),

  // --- SHIPMENT HEADERS ---
  // Note: Prefix backend di main.py adalah "/api/shipments"
  getShipmentHeaders: () => jsonFetch("/shipments/"),
  createShipmentHeader: (data) => jsonFetch("/shipments/", "POST", data),
  deleteShipmentHeader: (id) => jsonFetch(`/shipments/${id}`, "DELETE"),

  // [BARU] GENERATE DARI SIMULASI
  generateShipmentFromSimulation: (arrangementId) =>
    jsonFetch(`/shipments/generate/${arrangementId}`, "POST"),

  // --- HISTORY LOGS (Perbaikan) ---
  // Menggunakan jsonFetch agar konsisten & auth otomatis tertangani
  getSimulationRuns: () => jsonFetch("/simulation-3d/"),

  // --- ITEM MAPPINGS (HISTORY) ---
  getItemMappings: (search = "") => jsonFetch(`/item-mappings/?search=${search}&limit=50`),
  
  // Fungsi helper untuk generate dummy data (opsional)
  generateDummyMapping: (arrId) => jsonFetch(`/item-mappings/generate-dummy/${arrId}`, "POST"),
};