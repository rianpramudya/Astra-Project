<script>
  import { onMount, onDestroy } from "svelte";
  import { api } from "../../lib/api";
  import { ChevronLeft, Box, Cuboid, Layers, ChevronDown, ChevronRight, CheckCircle } from "lucide-svelte";
  import { slide } from 'svelte/transition';
  
  // --- Three.js Imports ---
  import * as THREE from "three";
  import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

  // --- State Variables ---
  let containers = [];
  let selectedContainer = null;
  let viewData = null;
  let isLoading = false;
  let errorMessage = "";
  
  // State untuk Accordion & Filter
  let expandedSegments = {}; 
  
  // --- 3D Engine Variables ---
  let canvasContainer;
  let renderer, scene, camera, controls;
  let requestID;
  const boxMeshes = []; 

  onMount(async () => {
    await loadContainers();
    // Init 3D Scene hanya jika elemen DOM canvasContainer sudah ada
    if (canvasContainer) {
        init3D();
        animate();
        if (typeof window !== 'undefined') {
            window.addEventListener("resize", onWindowResize);
        }
    }
  });

  onDestroy(() => {
    if (renderer) renderer.dispose();
    if (requestID) cancelAnimationFrame(requestID);
    if (typeof window !== 'undefined') {
        window.removeEventListener("resize", onWindowResize);
    }
  });

  // --- API LOGIC ---
  async function loadContainers() {
    try {
      isLoading = true;
      const res = await api.getContainersFor3D();
      containers = res || [];
      if (containers.length > 0) {
        await selectContainer(containers[0]);
      }
    } catch (e) {
      errorMessage = e.message || "Failed to load containers";
    } finally {
      isLoading = false;
    }
  }

  async function selectContainer(container) {
    if (!container) return;
    selectedContainer = container;
    viewData = null;
    isLoading = true;
    errorMessage = "";
    expandedSegments = {};

    try {
      const data = await api.getContainer3DView(container.id);
      viewData = data;
      
      // Auto expand segmen pertama jika ada
      if(data.segments && data.segments.length > 0) {
        expandedSegments[data.segments[0].id] = true;
      }

      // Update Scene 3D jika scene sudah siap
      if (scene) update3DScene(data);
    } catch (e) {
      console.error('3D VIEW ERROR:', e);
      errorMessage = e.message || "Failed to load 3D view";
    } finally {
      isLoading = false;
    }
  }

  function toggleSegment(segId) {
    expandedSegments[segId] = !expandedSegments[segId];
    if (expandedSegments[segId]) {
        highlightSegment(segId);
    } else {
        // Cek jika tidak ada segmen yang terbuka, reset highlight
        const anyOpen = Object.values(expandedSegments).some(v => v);
        if (!anyOpen) resetHighlight();
    }
  }

  // --- THREE.JS LOGIC ---
  function init3D() {
    if (!canvasContainer) return;
    
    const width = canvasContainer.clientWidth;
    const height = canvasContainer.clientHeight;

    // 1. Scene
    scene = new THREE.Scene();
    scene.background = new THREE.Color(0x151515); 
    
    // 2. Camera
    camera = new THREE.PerspectiveCamera(45, width / height, 0.1, 1000);
    camera.position.set(15, 15, 15); 

    // 3. Renderer
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: "high-performance" });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    
    canvasContainer.innerHTML = ''; // Bersihkan container sebelum append
    canvasContainer.appendChild(renderer.domElement);

    // 4. Lighting
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.7);
    scene.add(ambientLight);
    
    const dirLight = new THREE.DirectionalLight(0xffffff, 0.8);
    // Fix: Tidak mengakses position langsung jika ragu tipe, tapi karena ini ThreeJS standard, ini aman.
    // Linter error sebelumnya karena dia tidak tahu tipe 'dirLight' secara eksplisit di Svelte script block.
    dirLight.position.set(5, 10, 7); 
    scene.add(dirLight);

    // 5. Controls
    controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.05;
  }

  function update3DScene(data) {
    if (!scene || !data) return;

    // A. Clean Scene
    const objectsToRemove = [];
    scene.traverse((child) => {
        if (child.isMesh || child.isLineSegments) {
            objectsToRemove.push(child);
        }
    });

    objectsToRemove.forEach((obj) => {
        scene.remove(obj);
        if (obj.geometry) obj.geometry.dispose();
        if (obj.material) {
            if (Array.isArray(obj.material)) obj.material.forEach(m => m.dispose());
            else obj.material.dispose();
        }
    });
    
    boxMeshes.length = 0;

    // B. Draw Container (Wireframe)
    // Asumsi dimensi container 40ft (12m x 2.4m x 2.4m)
    const contL = 12.0; const contW = 2.4; const contH = 2.4;
    const geometryBox = new THREE.BoxGeometry(contL, contH, contW);
    const edges = new THREE.EdgesGeometry(geometryBox);
    const line = new THREE.LineSegments(edges, new THREE.LineBasicMaterial({ color: 0x555555 }));
    line.position.set(contL / 2, contH / 2, contW / 2);
    scene.add(line);

    // C. Draw Items
    if (data.boxes && data.boxes.length > 0) {
        data.boxes.forEach((box) => {
            const scaleFactor = 0.01; // CM to M
            const l = box.length * scaleFactor;
            const h = box.height * scaleFactor;
            const w = box.width * scaleFactor;
            
            const geometry = new THREE.BoxGeometry(l, h, w);
            const color = getColorByType(box.type);
            
            const material = new THREE.MeshStandardMaterial({ 
                color: color, 
                roughness: 0.3, 
                metalness: 0.1,
                transparent: true,
                opacity: 0.9
            });

            const mesh = new THREE.Mesh(geometry, material);
            // Center position = Corner + Half Dimension
            mesh.position.set((box.x * scaleFactor) + l/2, (box.y * scaleFactor) + h/2, (box.z * scaleFactor) + w/2);
            mesh.userData = { ...box }; 
            
            const boxEdges = new THREE.EdgesGeometry(geometry);
            const boxLine = new THREE.LineSegments(boxEdges, new THREE.LineBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.2 }));
            mesh.add(boxLine);

            scene.add(mesh);
            boxMeshes.push(mesh);
        });
    }

    // D. Auto Center Camera
    if(controls) {
        const center = new THREE.Vector3(contL / 2, contH / 2, contW / 2);
        controls.target.copy(center);
        controls.update();
    }
  }

  function highlightSegment(segId) {
      boxMeshes.forEach(mesh => {
          if (mesh.userData.segment_id === segId) {
              mesh.material.opacity = 1;
              mesh.material.color.setHex(getColorHexByType(mesh.userData.type));
          } else {
              mesh.material.opacity = 0.05;
              mesh.material.color.setHex(0x333333);
          }
      });
  }

  function resetHighlight() {
      boxMeshes.forEach(mesh => {
          mesh.material.opacity = 0.9;
          mesh.material.color.setHex(getColorHexByType(mesh.userData.type));
      });
  }

  function onWindowResize() {
    if (!canvasContainer || !camera || !renderer) return;
    camera.aspect = canvasContainer.clientWidth / canvasContainer.clientHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(canvasContainer.clientWidth, canvasContainer.clientHeight);
  }

  function animate() {
    requestID = requestAnimationFrame(animate);
    if (controls) controls.update();
    if (renderer && scene && camera) renderer.render(scene, camera);
  }

  // --- HELPERS ---
  function getColorByType(type) { return new THREE.Color(getColorHexByType(type)); }
  function getColorHexByType(type) {
      switch (type?.toLowerCase()) {
          case 'plastic': return 0x3b82f6; 
          case 'metal': return 0x9ca3af; 
          case 'electronic': return 0xeab308; 
          default: return 0x22c55e; 
      }
  }

  // --- REAL DATA CALCULATION ---
  function calculateTotalVolume(boxes) {
    if (!boxes || boxes.length === 0) return "0.0";
    // Hitung total volume dalam Meter Kubik (M3)
    // Asumsi dimensi box adalah CM -> (L*W*H) / 1,000,000 = M3
    const totalVolCM3 = boxes.reduce((acc, box) => {
        return acc + (box.length * box.width * box.height);
    }, 0);
    const totalVolM3 = totalVolCM3 / 1000000;
    return totalVolM3.toFixed(1);
  }
</script>

<div class="flex flex-col h-[calc(100vh-80px)] bg-[#050505] text-gray-200 font-sans overflow-hidden">
  
  <div class="flex flex-col gap-4 p-4 pb-0">
      <div class="flex items-center gap-4">
          <button class="bg-[#1e1e2d] hover:bg-[#2a2a3d] text-gray-300 px-3 py-2 rounded-lg flex items-center gap-2 transition-colors border border-gray-700" on:click={() => history.back()}>
              <ChevronLeft size={18}/> <span class="text-sm font-bold">Back</span>
          </button>
          
          <div class="flex-1 overflow-x-auto custom-scrollbar flex gap-3 pb-1">
              {#each containers as c}
                <button 
                    on:click={() => selectContainer(c)}
                    class="min-w-[180px] p-2.5 rounded-lg border flex flex-col gap-1 transition-all relative overflow-hidden group text-left
                    {selectedContainer?.id === c.id ? 'bg-[#1e1e2d] border-gray-500 ring-1 ring-gray-500' : 'bg-[#0f0f13] border-gray-800 hover:border-gray-600'}"
                >
                    <div class="flex justify-between items-center w-full z-10 relative">
                        <span class="text-[10px] font-bold text-gray-300 uppercase tracking-wider">{c.code}</span>
                        <span class="text-[10px] font-mono text-white">{(c.utilization || 0).toFixed(1)}%</span>
                    </div>
                    <div class="w-full h-1 bg-gray-800 rounded-full overflow-hidden z-10 relative mt-1">
                        <div class="h-full bg-white transition-all duration-500" style="width: {c.utilization || 0}%"></div>
                    </div>
                </button>
              {/each}
          </div>
      </div>
  </div>

  <div class="flex-1 p-4 grid grid-cols-[260px_1fr_320px] gap-4 overflow-hidden">
      
      <div class="flex flex-col gap-4 overflow-y-auto custom-scrollbar pr-1">
          <div class="bg-[#1e1e2d] border border-gray-800 rounded-xl p-4 shadow-sm">
              <div class="text-[10px] text-gray-500 uppercase font-bold mb-1">Volume Estimation</div>
              <div class="text-white font-mono text-sm mb-4">
                  {viewData?.boxes ? calculateTotalVolume(viewData.boxes) : '0.0'} M3
              </div> 

              <div class="mb-1 flex justify-between items-end">
                  <span class="text-[10px] text-gray-400">Total Utilization</span>
                  <span class="text-sm font-bold text-white">{viewData?.utilization ? viewData.utilization.toFixed(1) : 0}%</span>
              </div>
              <div class="w-full h-2 bg-gray-700 rounded-full overflow-hidden">
                  <div class="h-full bg-white transition-all duration-500" style="width: {viewData?.utilization || 0}%"></div>
              </div>
          </div>

          <div class="flex flex-col gap-3">
              {#if viewData?.segments}
                {#each viewData.segments as s}
                    <button class="w-full text-left group cursor-pointer hover:bg-[#1e1e2d] p-2 rounded transition-colors" on:click={() => toggleSegment(s.id)}>
                        <div class="flex justify-between text-[10px] text-gray-400 mb-1">
                            <span class={expandedSegments[s.id] ? "text-blue-400 font-bold" : ""}>Segment {s.name}</span>
                            <span class="text-white font-mono">{s.fill_percentage.toFixed(1)}%</span>
                        </div>
                        <div class="w-full h-1.5 bg-gray-800 rounded-full overflow-hidden">
                            <div class="h-full {expandedSegments[s.id] ? 'bg-blue-500' : 'bg-gray-400'} group-hover:bg-white transition-all" style="width: {s.fill_percentage}%"></div>
                        </div>
                    </button>
                {/each}
              {:else}
                <div class="text-center text-xs text-gray-600 mt-10">No Segment Data</div>
              {/if}
          </div>
      </div>

      <div class="bg-[#151515] rounded-2xl border border-gray-800 relative overflow-hidden flex flex-col shadow-inner">
          <div class="absolute top-4 left-4 z-10 pointer-events-none">
              <h2 class="text-lg font-bold text-white">Container 3D View</h2>
              <p class="text-xs text-gray-500">Real-time volumetric visualization</p>
          </div>
          
          <div class="flex-1 w-full h-full cursor-move" bind:this={canvasContainer}>
              {#if isLoading}
                <div class="absolute inset-0 flex items-center justify-center bg-black/50 z-20 backdrop-blur-sm">
                    <div class="w-8 h-8 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                </div>
              {/if}
          </div>

          <div class="absolute bottom-4 left-4 flex gap-4 bg-black/40 backdrop-blur-md p-2 rounded-lg border border-white/5 pointer-events-none">
              <div class="flex items-center gap-1.5"><div class="w-2 h-2 rounded-full bg-blue-500"></div><span class="text-[10px] text-gray-300">Plastic</span></div>
              <div class="flex items-center gap-1.5"><div class="w-2 h-2 rounded-full bg-gray-400"></div><span class="text-[10px] text-gray-300">Metal</span></div>
              <div class="flex items-center gap-1.5"><div class="w-2 h-2 rounded-full bg-yellow-500"></div><span class="text-[10px] text-gray-300">Elec</span></div>
          </div>
      </div>

      <div class="flex flex-col bg-[#0f0f13] border-l border-gray-800 h-full">
          <div class="p-4 border-b border-gray-800">
              <h3 class="text-sm font-bold text-white">Segment Details</h3>
              <p class="text-[10px] text-gray-500">Click to expand items</p>
          </div>

          <div class="flex-1 overflow-y-auto custom-scrollbar p-2 space-y-2">
              {#if viewData?.segments}
                {#each viewData.segments as s}
                    <div class="bg-[#1e1e2d] border border-gray-700/50 rounded-lg overflow-hidden transition-all duration-300">
                        <button 
                            class="w-full flex items-center justify-between p-3 bg-[#252536] hover:bg-[#2a2a3d] transition-colors"
                            on:click={() => toggleSegment(s.id)}
                        >
                            <span class="text-xs font-bold text-white">Segment {s.name}</span>
                            {#if expandedSegments[s.id]}
                                <ChevronDown size={14} class="text-gray-400"/>
                            {:else}
                                <ChevronRight size={14} class="text-gray-400"/>
                            {/if}
                        </button>

                        {#if expandedSegments[s.id]}
                            <div transition:slide|local class="bg-[#15151a]">
                                {#if viewData.boxes.filter(b => b.segment_id === s.id).length > 0}
                                    <div class="flex flex-col divide-y divide-gray-800/50">
                                        {#each viewData.boxes.filter(b => b.segment_id === s.id) as item}
                                            <div class="p-2.5 flex justify-between items-center hover:bg-white/5 transition-colors cursor-default group">
                                                <div class="flex flex-col">
                                                    <span class="text-[10px] font-bold text-gray-300 group-hover:text-blue-400 transition-colors">{item.box_code}</span>
                                                    <span class="text-[9px] text-gray-600 font-mono">ID: {item.asset_id.substring(0,8)}...</span>
                                                </div>
                                                <div class="flex flex-col items-end">
                                                    <span class="text-[9px] bg-gray-800 px-1.5 py-0.5 rounded text-gray-400">{item.type}</span>
                                                    <span class="text-[8px] text-gray-600 mt-0.5">{item.length}x{item.width}x{item.height}</span>
                                                </div>
                                            </div>
                                        {/each}
                                    </div>
                                {:else}
                                    <div class="p-4 text-center text-[10px] text-gray-600 italic">No items in this segment</div>
                                {/if}
                            </div>
                        {/if}
                    </div>
                {/each}
              {:else}
                 <div class="p-10 text-center text-xs text-gray-500">Select a container to see details</div>
              {/if}
          </div>

          <div class="p-4 border-t border-gray-800 bg-[#1e1e2d]">
              <button class="w-full bg-white hover:bg-gray-200 text-black py-2.5 rounded-lg text-xs font-bold flex justify-center items-center gap-2 transition-all active:scale-95 shadow-lg">
                  Departure <CheckCircle size={14}/>
              </button>
          </div>
      </div>

  </div>
</div>

<style>
  .custom-scrollbar::-webkit-scrollbar { width: 4px; height: 4px; }
  .custom-scrollbar::-webkit-scrollbar-track { background: #0f0f13; }
  .custom-scrollbar::-webkit-scrollbar-thumb { background: #333; border-radius: 2px; }
  .custom-scrollbar::-webkit-scrollbar-thumb:hover { background: #555; }
</style>