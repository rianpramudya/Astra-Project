// frontend/src/lib/api.js
import { API_BASE } from './config';

async function jsonFetch(endpoint, method = 'GET', body = null) {
  const options = {
    method,
    // Pastikan header Content-Type selalu ada untuk POST/PUT
    headers: { 'Content-Type': 'application/json' } 
  };
  if (body) options.body = JSON.stringify(body);

  // Melakukan request ke Backend
  const res = await fetch(`${API_BASE}${endpoint}`, options);
  
  // Jika response bukan 200 OK, lempar error
  if (!res.ok) {
    // Mencoba mengambil detail error dari body response
    const errorData = await res.json().catch(() => ({}));
    // Fast API biasanya mengirimkan error dalam bentuk { detail: "..." }
    throw new Error(errorData.detail || `API Error: ${res.status} ${res.statusText}`);
  }
  
  // Menangani kasus jika response body kosong (misalnya DELETE)
  if (res.status === 204 || res.status === 202) {
      return null;
  }
  
  return res.json();
}

export const api = {
  // --- AUTH (Login) ---
  login: (email, password) => jsonFetch('/auth/login', 'POST', { email, password }),

  // --- ASSETS (PART DATABASE) ---
  getAssets: () => jsonFetch('/assets/'),
  
  // [TAMBAHAN] CREATE Asset/Part
  createAsset: (assetData) => jsonFetch('/assets/', 'POST', assetData),
  
  // [TAMBAHAN] UPDATE Asset/Part
  updateAsset: (assetId, assetData) => jsonFetch(`/assets/${assetId}`, 'PUT', assetData),
  
  // [TAMBAHAN] DELETE Asset/Part
  deleteAsset: (assetId) => jsonFetch(`/assets/${assetId}`, 'DELETE'),
  

  /// --- CONTAINERS ---
  getContainers: () => jsonFetch('/containers/'),
  createContainer: (data) => jsonFetch('/containers/', 'POST', data), // Tambahkan jika belum ada
  updateContainer: (id, data) => jsonFetch(`/containers/${id}`, 'PUT', data), // Tambahkan
  deleteContainer: (id) => jsonFetch(`/containers/${id}`, 'DELETE'), // Tambahkan
  
  // --- SHIPPING BOXES (BARU) ---
  getBoxes: () => jsonFetch('/boxes/'),
  createBox: (boxData) => jsonFetch('/boxes/', 'POST', boxData),
  updateBox: (boxId, boxData) => jsonFetch(`/boxes/${boxId}`, 'PUT', boxData),
  deleteBox: (boxId) => jsonFetch(`/boxes/${boxId}`, 'DELETE'),

  // --- SEGMENT PATTERNS (BARU) ---
  getSegmentPatterns: () => jsonFetch('/segment-patterns/'),
  createSegmentPattern: (data) => jsonFetch('/segment-patterns/', 'POST', data),
  updateSegmentPattern: (id, data) => jsonFetch(`/segment-patterns/${id}`, 'PUT', data),
  deleteSegmentPattern: (id) => jsonFetch(`/segment-patterns/${id}`, 'DELETE'),

  // --- PICKING STATUS (Update Endpoint) ---
  getPickingLines: () => jsonFetch('/picking-status/'),
  createPickingLine: (data) => jsonFetch('/picking-status/', 'POST', data),
  updatePickingLine: (id, data) => jsonFetch(`/picking-status/${id}`, 'PUT', data),
  deletePickingLine: (id) => jsonFetch(`/picking-status/${id}`, 'DELETE'),
  
  // Dashboard Endpoint Picking (Baru)
  getPickingDashboard: () => jsonFetch('/picking-status/dashboard/status'),

  // --- PACKING STATUS ---
  getPackingLines: () => jsonFetch('/packing-status/'), 
  createPackingLine: (data) => jsonFetch('/packing-status/', 'POST', data),
  updatePackingLine: (id, data) => jsonFetch(`/packing-status/${id}`, 'PUT', data),
  deletePackingLine: (id) => jsonFetch(`/packing-status/${id}`, 'DELETE'),
  getPackingDashboard: () => jsonFetch('/packing-status/dashboard/status'),

  // --- SIMULATION ---
  runSimulation: (containerId, assetIds) => jsonFetch('/simulation/fit', 'POST', {
    container_id: containerId,
    asset_ids: assetIds
  }),
  getSimulationResults: (sessionId) => jsonFetch(`/simulation/${sessionId}/results`)
};