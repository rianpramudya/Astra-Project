<script>
  import { onMount, onDestroy } from "svelte";
  import { api } from "../../lib/api";
  import { ChevronLeft, CheckCircle, Box, Info, ChevronDown, ChevronRight } from "lucide-svelte";
  import { slide } from 'svelte/transition';
  
  // --- UI Components ---
  import Button from "../../components/ui/Button.svelte";
  
  // --- Three.js Imports ---
  import * as THREE from "three";
  import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

  // --- State Variables ---
  let containers = [];
  let selectedContainer = null;
  let viewData = null;
  let isLoading = false;
  let errorMessage = "";
  
  // State for Accordion
  let expandedSegments = {}; 
  
  // --- 3D Engine Variables ---
  // SOLUSI ERROR: Kita definisikan sebagai 'any' agar TS tidak rewel
  /** @type {any} */ let canvasContainer;
  /** @type {any} */ let renderer;
  /** @type {any} */ let scene;
  /** @type {any} */ let camera;
  /** @type {any} */ let controls;
  let requestID;
  const boxMeshes = []; 

  onMount(async () => {
    await loadContainers();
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
      
      if(data.segments && data.segments.length > 0) {
        expandedSegments[data.segments[0].id] = true;
      }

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
    scene.background = new THREE.Color(0x0f0f13); 
    
    // Grid Helper (SOLUSI ERROR: Cast ke any)
    /** @type {any} */
    const gridHelper = new THREE.GridHelper(20, 20, 0x333333, 0x1a1a1a);
    gridHelper.position.y = -0.1;
    scene.add(gridHelper);

    // 2. Camera
    camera = new THREE.PerspectiveCamera(45, width / height, 0.1, 1000);
    camera.position.set(12, 10, 15); 

    // 3. Renderer
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: "high-performance" });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    
    canvasContainer.innerHTML = ''; 
    canvasContainer.appendChild(renderer.domElement);

    // 4. Lighting
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
    scene.add(ambientLight);
    
    // SOLUSI ERROR: Cast ke any
    /** @type {any} */
    const dirLight = new THREE.DirectionalLight(0xffffff, 0.8);
    dirLight.position.set(5, 15, 10); 
    scene.add(dirLight);

    /** @type {any} */
    const backLight = new THREE.DirectionalLight(0xffffff, 0.3);
    backLight.position.set(-5, 5, -10);
    scene.add(backLight);

    // 5. Controls
    controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.05;
    controls.minDistance = 5;
    controls.maxDistance = 30;
  }

  function update3DScene(data) {
    if (!scene || !data) return;

    // A. Clean Scene
    const objectsToRemove = [];
    scene.traverse((child) => {
        if ((child.isMesh || child.isLineSegments) && child.name !== 'GridHelper') {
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

    // B. Draw Container
    const contL = 12.0; const contW = 2.4; const contH = 2.4;
    const geometryBox = new THREE.BoxGeometry(contL, contH, contW);
    const edges = new THREE.EdgesGeometry(geometryBox);
    
    /** @type {any} */
    const line = new THREE.LineSegments(edges, new THREE.LineBasicMaterial({ color: 0x555555 }));
    line.position.set(contL / 2, contH / 2, contW / 2);
    scene.add(line);

    // Floor
    const floorGeo = new THREE.PlaneGeometry(contL, contW);
    const floorMat = new THREE.MeshBasicMaterial({ color: 0x111111, side: THREE.DoubleSide, transparent: true, opacity: 0.5 });
    /** @type {any} */
    const floor = new THREE.Mesh(floorGeo, floorMat);
    floor.rotation.x = Math.PI / 2;
    floor.position.set(contL / 2, 0, contW / 2);
    scene.add(floor);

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
                roughness: 0.4, 
                metalness: 0.2,
                transparent: true,
                opacity: 0.9
            });

            /** @type {any} */
            const mesh = new THREE.Mesh(geometry, material);
            mesh.position.set((box.x * scaleFactor) + l/2, (box.y * scaleFactor) + h/2, (box.z * scaleFactor) + w/2);
            mesh.userData = { ...box }; 
            
            const boxEdges = new THREE.EdgesGeometry(geometry);
            const boxLine = new THREE.LineSegments(boxEdges, new THREE.LineBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.15 }));
            mesh.add(boxLine);

            scene.add(mesh);
            boxMeshes.push(mesh);
        });
    }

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
              mesh.material.emissive.setHex(0x222222); 
          } else {
              mesh.material.opacity = 0.1;
              mesh.material.emissive.setHex(0x000000);
          }
      });
  }

  function resetHighlight() {
      boxMeshes.forEach(mesh => {
          mesh.material.opacity = 0.9;
          mesh.material.emissive.setHex(0x000000);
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

  function getColorByType(type) { return new THREE.Color(getColorHexByType(type)); }
  function getColorHexByType(type) {
      switch (type?.toLowerCase()) {
          case 'plastic': return 0x3b82f6; 
          case 'metal': return 0x9ca3af; 
          case 'electronic': return 0xeab308; 
          default: return 0x22c55e; 
      }
  }

  function calculateTotalVolume(boxes) {
    if (!boxes || boxes.length === 0) return "0.0";
    const totalVolCM3 = boxes.reduce((acc, box) => {
        return acc + (box.length * box.width * box.height);
    }, 0);
    const totalVolM3 = totalVolCM3 / 1000000;
    return totalVolM3.toFixed(1);
  }
</script>

<div class="flex flex-col h-[calc(100vh-80px)] bg-[#050505] text-gray-200 font-sans overflow-hidden p-6">
  
  <div class="flex flex-col gap-6 mb-4">
      <div class="flex items-center gap-6">
          <button 
            class="flex items-center gap-2 px-4 py-2 bg-[#1e1e2d] hover:bg-[#252535] text-gray-300 hover:text-white rounded-2xl border border-gray-700/50 transition-all shadow-sm active:scale-95"
            on:click={() => history.back()}
          >
            <ChevronLeft size={18} />
            <span class="text-sm font-medium">Back</span>
          </button>
          
          <div class="flex-1 overflow-x-auto custom-scrollbar flex gap-4 pb-2">
              {#each containers as c}
                <button 
                    on:click={() => selectContainer(c)}
                    class="min-w-[180px] p-3 rounded-2xl border flex flex-col gap-2 transition-all relative overflow-hidden group text-left shadow-sm hover:shadow-md
                    {selectedContainer?.id === c.id 
                        ? 'bg-[#1e1e2d] border-blue-500/50 ring-1 ring-blue-500/20' 
                        : 'bg-[#0f0f13] border-gray-800 hover:border-gray-600'}"
                >
                    <div class="flex justify-between items-center w-full z-10 relative">
                        <span class="text-xs font-bold text-gray-300 uppercase tracking-wider">{c.code}</span>
                        <span class="text-[10px] font-mono text-white bg-gray-800/50 px-1.5 py-0.5 rounded">{(c.utilization || 0).toFixed(1)}%</span>
                    </div>
                    <div class="w-full h-1.5 bg-gray-800 rounded-full overflow-hidden z-10 relative">
                        <div class="h-full bg-gradient-to-r from-blue-600 to-cyan-400 transition-all duration-700 ease-out" style="width: {c.utilization || 0}%"></div>
                    </div>
                </button>
              {/each}
          </div>
      </div>
  </div>

  <div class="flex-1 grid grid-cols-[280px_1fr_340px] gap-6 overflow-hidden">
      
      <div class="flex flex-col gap-6 overflow-y-auto custom-scrollbar pr-2">
          <div class="bg-[#1e1e2d] border border-gray-800 rounded-3xl p-6 shadow-lg flex flex-col gap-1 relative overflow-hidden group">
              <div class="absolute top-0 right-0 w-32 h-32 bg-blue-500/10 rounded-full blur-[50px] pointer-events-none group-hover:bg-blue-500/15 transition-colors"></div>
              
              <div class="text-[10px] text-gray-500 uppercase font-bold tracking-widest mb-1 z-10">Volume Estimation</div>
              <div class="text-white font-mono text-3xl font-bold mb-4 z-10 tracking-tight flex items-baseline gap-1">
                  {viewData?.boxes ? calculateTotalVolume(viewData.boxes) : '0.0'} <span class="text-sm text-gray-500 font-normal">m³</span>
              </div> 

              <div class="mb-2 flex justify-between items-end z-10">
                  <span class="text-[10px] text-gray-400 font-medium">Total Utilization</span>
                  <span class="text-sm font-bold text-white">{viewData?.utilization ? viewData.utilization.toFixed(1) : 0}%</span>
              </div>
              <div class="w-full h-2 bg-gray-700/50 rounded-full overflow-hidden z-10">
                  <div class="h-full bg-gradient-to-r from-blue-600 to-blue-400 transition-all duration-1000 ease-out shadow-[0_0_10px_rgba(59,130,246,0.4)]" style="width: {viewData?.utilization || 0}%"></div>
              </div>
          </div>

          <div class="flex flex-col gap-3">
              <div class="text-xs font-bold text-gray-500 uppercase tracking-widest px-1">Segment Usage</div>
              {#if viewData?.segments}
                {#each viewData.segments as s}
                    <button class="w-full text-left group cursor-pointer hover:bg-[#1e1e2d] p-3 rounded-2xl border border-transparent hover:border-gray-700 transition-all duration-200" on:click={() => toggleSegment(s.id)}>
                        <div class="flex justify-between text-xs text-gray-400 mb-2">
                            <span class={expandedSegments[s.id] ? "text-blue-400 font-bold" : "font-medium"}>Segment {s.name}</span>
                            <span class="text-white font-mono font-bold">{s.fill_percentage.toFixed(1)}%</span>
                        </div>
                        <div class="w-full h-1.5 bg-gray-800 rounded-full overflow-hidden">
                            <div class="h-full {expandedSegments[s.id] ? 'bg-blue-500 shadow-[0_0_8px_rgba(59,130,246,0.5)]' : 'bg-gray-600'} group-hover:bg-gray-400 transition-all duration-500" style="width: {s.fill_percentage}%"></div>
                        </div>
                    </button>
                {/each}
              {:else}
                <div class="text-center text-xs text-gray-600 mt-10 py-4 bg-[#1e1e2d] rounded-2xl border border-dashed border-gray-800">No Segment Data</div>
              {/if}
          </div>
      </div>

      <div class="bg-[#0f0f13] rounded-[2rem] border border-gray-800 relative overflow-hidden flex flex-col shadow-2xl group">
          <div class="absolute top-6 left-6 z-10 pointer-events-none">
              <h2 class="text-xl font-bold text-white tracking-tight flex items-center gap-2">
                  <Box size={18} class="text-blue-500" /> Container 3D View
              </h2>
              <p class="text-xs text-gray-500 mt-1">Interactive volumetric visualization</p>
          </div>
          
          <div class="flex-1 w-full h-full cursor-move relative z-0" bind:this={canvasContainer}>
              {#if isLoading}
                <div class="absolute inset-0 flex flex-col gap-3 items-center justify-center bg-black/60 z-20 backdrop-blur-sm">
                    <div class="w-10 h-10 border-2 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
                    <span class="text-xs font-bold text-blue-500 tracking-widest animate-pulse">RENDERING...</span>
                </div>
              {/if}
          </div>

          <div class="absolute bottom-6 left-6 flex gap-4 bg-[#1e1e2d]/80 backdrop-blur-md px-4 py-2.5 rounded-full border border-white/10 pointer-events-none shadow-lg">
              <div class="flex items-center gap-2"><div class="w-2.5 h-2.5 rounded-full bg-blue-500 shadow-[0_0_5px_#3b82f6]"></div><span class="text-[10px] font-bold text-gray-300 uppercase">Plastic</span></div>
              <div class="flex items-center gap-2"><div class="w-2.5 h-2.5 rounded-full bg-gray-400 shadow-[0_0_5px_#9ca3af]"></div><span class="text-[10px] font-bold text-gray-300 uppercase">Metal</span></div>
              <div class="flex items-center gap-2"><div class="w-2.5 h-2.5 rounded-full bg-yellow-500 shadow-[0_0_5px_#eab308]"></div><span class="text-[10px] font-bold text-gray-300 uppercase">Elec</span></div>
          </div>
      </div>

      <div class="flex flex-col bg-[#13131a] border border-gray-800 rounded-[2rem] h-full shadow-xl overflow-hidden">
          <div class="p-5 border-b border-gray-800 bg-[#1e1e2d]">
              <h3 class="text-sm font-bold text-white flex items-center gap-2">
                  <Info size={16} class="text-blue-400"/> Segment Details
              </h3>
              <p class="text-[10px] text-gray-500 mt-1">Click segment on left to expand items</p>
          </div>

          <div class="flex-1 overflow-y-auto custom-scrollbar p-3 space-y-3">
              {#if viewData?.segments}
                {#each viewData.segments as s}
                    <div class="bg-[#0f0f13] border border-gray-800 rounded-2xl overflow-hidden transition-all duration-300 {expandedSegments[s.id] ? 'ring-1 ring-blue-500/30' : ''}">
                        <button 
                            class="w-full flex items-center justify-between p-4 hover:bg-[#1a1a22] transition-colors"
                            on:click={() => toggleSegment(s.id)}
                        >
                            <span class="text-xs font-bold text-white">Segment {s.name}</span>
                            <span class="text-gray-500 text-[10px] bg-gray-800 px-2 py-1 rounded-full transition-transform duration-300 transform {expandedSegments[s.id] ? 'rotate-180' : ''}">▼</span>
                        </button>

                        {#if expandedSegments[s.id]}
                            <div transition:slide|local={{ duration: 250 }} class="bg-[#15151a] border-t border-gray-800">
                                {#if viewData.boxes.filter(b => b.segment_id === s.id).length > 0}
                                    <div class="flex flex-col divide-y divide-gray-800/50">
                                        {#each viewData.boxes.filter(b => b.segment_id === s.id) as item}
                                            <div class="p-3 flex justify-between items-start hover:bg-white/5 transition-colors cursor-default group relative overflow-hidden">
                                                <div class="absolute left-0 top-0 bottom-0 w-0.5 bg-blue-500 opacity-0 group-hover:opacity-100 transition-opacity"></div>
                                                <div class="flex flex-col gap-0.5 pl-2">
                                                    <span class="text-[10px] font-bold text-gray-200 group-hover:text-blue-400 transition-colors">{item.box_code}</span>
                                                    <span class="text-[9px] text-gray-600 font-mono">ID: {item.asset_id.substring(0,8)}</span>
                                                </div>
                                                <div class="flex flex-col items-end gap-0.5">
                                                    <span class="text-[9px] bg-gray-800 px-2 py-0.5 rounded-full text-gray-300 font-medium border border-gray-700">{item.type}</span>
                                                    <span class="text-[8px] text-gray-500 font-mono mt-0.5">{item.length}x{item.width}x{item.height}</span>
                                                </div>
                                            </div>
                                        {/each}
                                    </div>
                                {:else}
                                    <div class="p-6 text-center text-[10px] text-gray-600 italic bg-[#111115]">No items loaded</div>
                                {/if}
                            </div>
                        {/if}
                    </div>
                {/each}
              {:else}
                 <div class="flex flex-col items-center justify-center h-40 text-gray-600 gap-2 opacity-60">
                    <Box size={24} />
                    <span class="text-xs">Select a container</span>
                 </div>
              {/if}
          </div>

          <div class="p-4 border-t border-gray-800 bg-[#1e1e2d] flex justify-center">
              <Button 
                variant="primary" 
                icon={CheckCircle} 
                class="w-full justify-center shadow-lg shadow-white/5 hover:shadow-white/10 rounded-xl"
              >
                Approve Departure
              </Button>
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