/Users/rianpramudyaamanda/Documents/ComputingProject/astraProject/frontend/src/routes/MasterData/ShippingBoxes.svelte
<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "../../lib/api";
  import {
    Plus,
    Trash2,
    Box,
    Search,
    X,
    FileSpreadsheet,
    ChevronLeft,
    ChevronRight,
    Save,
    Ruler,
    Weight,
    Layers,
    Settings,
  } from "lucide-svelte";
  import { fly, fade } from "svelte/transition";
  import { cubicOut } from "svelte/easing";

  // --- TYPE BOX ---
  interface BoxData {
    id?: string;
    code: string;
    name?: string;
    type: string;
    
    // Inner Dimensions (mm)
    inner_length: number;
    inner_width: number;
    inner_height: number;
    
    // Outer Dimensions (mm) - ADDED
    outer_length: number;
    outer_width: number;
    outer_height: number;
    
    max_weight?: number; // kg
    status: string;
    meta_data: Record<string, any>;
  }

  // --- State Variables ---
  let boxes: BoxData[] = [];
  let isLoading = false;
  let isSaving = false;
  let showModal = false;
  let isEditing = false;
  let searchTerm = "";
  let currentTime = new Date();

  // Pagination State
  let currentPage = 1;
  let itemsPerPage = 10;
  let totalItems = 0;

  // --- Form State & Helpers ---
  function createEmptyForm(): BoxData {
    return {
      id: undefined,
      code: "",
      name: "",
      type: "carton",
      inner_length: 0, inner_width: 0, inner_height: 0,
      outer_length: 0, outer_width: 0, outer_height: 0, // Default Outer
      max_weight: undefined,
      status: "available",
      meta_data: {},
    };
  }

  let form: BoxData = createEmptyForm();

  onMount(() => {
    loadData();
    const timer = setInterval(() => (currentTime = new Date()), 1000);
    return () => clearInterval(timer);
  });

  // --- API CALLS ---
  async function loadData() {
    isLoading = true;
    try {
      const res = await api.getBoxes();
      // Pastikan field outer ada meskipun backend belum update (defensive coding)
      boxes = res.map((b: any) => ({
        ...b,
        outer_length: b.outer_length || 0,
        outer_width: b.outer_width || 0,
        outer_height: b.outer_height || 0
      }));
      totalItems = boxes.length;
    } catch (e) {
      console.error("Failed to load boxes:", e);
    } finally {
      isLoading = false;
    }
  }

  function resetForm() {
    form = createEmptyForm();
    isEditing = false;
  }

  // --- HANDLER CREATE & UPDATE ---
  async function handleSubmit() {
    isSaving = true;
    try {
      const payload = {
        code: form.code,
        name: form.name,
        type: form.type,
        inner_length: Number(form.inner_length) || 0,
        inner_width: Number(form.inner_width) || 0,
        inner_height: Number(form.inner_height) || 0,
        outer_length: Number(form.outer_length) || 0, // Payload Outer
        outer_width: Number(form.outer_width) || 0,   // Payload Outer
        outer_height: Number(form.outer_height) || 0, // Payload Outer
        max_weight: Number(form.max_weight) || undefined,
        status: form.status,
        meta_data: form.meta_data,
      };

      if (isEditing && form.id) {
        await api.updateBox(form.id, payload);
      } else {
        await api.createBox(payload);
      }

      showModal = false;
      resetForm();
      loadData();
    } catch (e) {
      console.error("Gagal menyimpan/memperbarui data Box:", e);
      alert("Gagal menyimpan data Box. Detail: " + (e.message || "Server error"));
    } finally {
      isSaving = false;
    }
  }

  // --- HANDLER EDIT ---
  function handleEdit(box: BoxData) {
    form = {
      ...box,
      meta_data: box.meta_data || createEmptyForm().meta_data,
    };
    isEditing = true;
    showModal = true;
  }

  // --- HANDLER DELETE ---
  async function handleDelete(id: string) {
    if (!confirm(`Hapus data Box ${id} ini?`)) return;
    try {
      await api.deleteBox(id);
      loadData();
    } catch (e) {
      alert("Gagal menghapus data Box: " + (e.message || "Server error"));
    }
  }

  // --- Reactive Helpers ---
  const toCM = (val: number) => (val ? (val / 10).toFixed(1) : "-");

  // Hitung Volume pakai Outer (m3)
  const calcVolume = (l: number, w: number, h: number) => {
    if (!l || !w || !h) return "-";
    const vol = (l * w * h) / 1000000000;
    return vol.toFixed(4);
  };

  $: filteredBoxes = boxes.filter(
    (b) =>
      (b.name?.toLowerCase() || "").includes(searchTerm.toLowerCase()) ||
      (b.code?.toLowerCase() || "").includes(searchTerm.toLowerCase())
  );

  $: paginatedBoxes = filteredBoxes.slice(
    (currentPage - 1) * itemsPerPage,
    currentPage * itemsPerPage
  );

  $: totalPages = Math.ceil(filteredBoxes.length / itemsPerPage);
  $: {
    if (currentPage > totalPages && totalPages > 0) currentPage = totalPages;
    else if (currentPage < 1 && totalPages > 0) currentPage = 1;
  }

  $: dateString = currentTime.toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });
  $: timeString = currentTime.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit", second: "2-digit" });
</script>

<!-- CONTAINER UTAMA -->
<div class="flex flex-col h-[calc(100vh-80px)] p-2 space-y-4 font-sans">
  
  <!-- HEADER SECTION -->
  <div class="flex justify-between items-center pb-2 border-b border-gray-800">
    <div>
      <h1 class="text-xl md:text-2xl font-bold text-white tracking-wide">Master Shipping Box</h1>
      <p class="text-xs text-gray-500 mt-1 flex items-center gap-2">
        <span class="w-2 h-2 rounded-full bg-green-500 animate-pulse"></span>
        {dateString} - {timeString}
      </p>
    </div>
  </div>

  <!-- TOOLBAR SECTION -->
  <div class="flex flex-col md:flex-row justify-between items-center gap-4">
    <div class="relative w-full md:w-96 group">
      <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
        <Search size={16} class="text-gray-500 group-focus-within:text-white transition-colors"/>
      </div>
      <input
        type="text"
        bind:value={searchTerm}
        placeholder="Search..."
        class="w-full bg-[#1e1e2d] text-white text-sm rounded-lg border border-gray-700 focus:border-gray-500 block pl-10 p-2.5 outline-none transition-all placeholder-gray-600"
      />
    </div>

    <div class="flex gap-3 w-full md:w-auto">
      <button class="bg-[#2b2b3d] hover:bg-[#38384d] text-gray-300 border border-gray-600 hover:border-gray-500 px-4 py-2 rounded-md text-sm font-medium flex items-center justify-center gap-2 transition-all flex-1 md:flex-none">
        <FileSpreadsheet size={16} />
        <span>Import Parts (CSV)</span>
      </button>

      <button
        on:click={() => { resetForm(); showModal = true; }}
        class="bg-white hover:bg-gray-100 text-black px-4 py-2 rounded-md text-sm font-bold flex items-center justify-center gap-2 shadow-lg transition-transform hover:scale-105 flex-1 md:flex-none"
      >
        <Plus size={18} /> Add Part
      </button>
    </div>
  </div>

  <!-- TABLE CARD -->
  <div class="flex-1 bg-[#15151a] rounded-lg border border-gray-800 overflow-hidden flex flex-col shadow-xl">
    
    <!-- Table Header (Updated Layout) -->
    <div class="grid grid-cols-[50px_1.5fr_1fr_3fr_3fr_1fr_80px] bg-[#1e1e2d] text-[11px] font-semibold text-gray-400 uppercase tracking-wider border-b border-gray-700 sticky top-0 z-10">
      <div class="p-3 border-r border-gray-700/50 flex items-center justify-center">No</div>
      <div class="p-3 border-r border-gray-700/50 flex items-center">Box Type</div>
      <div class="p-3 border-r border-gray-700/50 flex items-center">Category</div>
      
      <!-- Group Inner -->
      <div class="flex flex-col border-r border-gray-700/50">
        <div class="border-b border-gray-700/50 p-1 text-center bg-[#252536] text-gray-300">Inner (cm)</div>
        <div class="grid grid-cols-3 h-full text-center divide-x divide-gray-700/50">
          <div class="p-2 flex items-center justify-center">L</div>
          <div class="p-2 flex items-center justify-center">W</div>
          <div class="p-2 flex items-center justify-center">H</div>
        </div>
      </div>

      <!-- Group Outer (NEW) -->
      <div class="flex flex-col border-r border-gray-700/50">
        <div class="border-b border-gray-700/50 p-1 text-center bg-[#252536] text-gray-300">Outer (cm)</div>
        <div class="grid grid-cols-3 h-full text-center divide-x divide-gray-700/50">
          <div class="p-2 flex items-center justify-center">L</div>
          <div class="p-2 flex items-center justify-center">W</div>
          <div class="p-2 flex items-center justify-center">H</div>
        </div>
      </div>

      <div class="p-3 border-r border-gray-700/50 flex items-center justify-center text-center">Volume (m³)</div>
      <div class="p-3 flex items-center justify-center">Action</div>
    </div>

    <!-- Table Body -->
    <div class="overflow-y-auto flex-1 custom-scrollbar bg-[#121212]">
      {#if isLoading}
        <div class="flex flex-col items-center justify-center h-full text-gray-500 gap-2">
          <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-white"></div>
          <span class="text-xs">Loading Data...</span>
        </div>
      {:else if filteredBoxes.length === 0}
        <div class="flex flex-col items-center justify-center h-full text-gray-600 gap-2 opacity-50">
          <Box size={40} />
          <span class="text-sm">No data available</span>
        </div>
      {:else}
        {#each paginatedBoxes as box, i (box.id)}
          <div class="grid grid-cols-[50px_1.5fr_1fr_3fr_3fr_1fr_80px] border-b border-gray-800 hover:bg-[#1e1e2d] transition-colors text-xs text-gray-300 items-center group min-h-[48px]">
            
            <div class="p-2 text-center text-gray-500 border-r border-gray-800">{(currentPage - 1) * itemsPerPage + i + 1}</div>
            
            <div class="p-3 font-medium text-white border-r border-gray-800 truncate" title={box.name}>
                {box.code} <span class="text-gray-500 font-normal ml-1">({box.name || '-'})</span>
            </div>
            
            <div class="p-3 border-r border-gray-800 uppercase">{box.type || 'BOX'}</div>

            <!-- Inner Values -->
            <div class="grid grid-cols-3 h-full divide-x divide-gray-800 border-r border-gray-800 font-mono text-gray-400">
                <div class="flex items-center justify-center">{toCM(box.inner_length)}</div>
                <div class="flex items-center justify-center">{toCM(box.inner_width)}</div>
                <div class="flex items-center justify-center">{toCM(box.inner_height)}</div>
            </div>

            <!-- Outer Values (Highlighted) -->
            <div class="grid grid-cols-3 h-full divide-x divide-gray-800 border-r border-gray-800 font-mono text-white font-medium bg-[#1e1e2d]/30">
                <div class="flex items-center justify-center">{toCM(box.outer_length)}</div>
                <div class="flex items-center justify-center">{toCM(box.outer_width)}</div>
                <div class="flex items-center justify-center">{toCM(box.outer_height)}</div>
            </div>

            <!-- Volume (Calc by Outer) -->
            <div class="p-2 text-center font-mono text-gray-400 border-r border-gray-800">
              {calcVolume(box.outer_length, box.outer_width, box.outer_height)}
            </div>
            
            <div class="p-2 flex items-center justify-center gap-2">
              <button on:click={() => handleEdit(box)} class="text-gray-500 hover:text-white transition-colors"><Settings size={14}/></button>
              <button on:click={() => handleDelete(box.id!)} class="text-gray-500 hover:text-red-500 transition-colors"><Trash2 size={14}/></button>
            </div>
          </div>
        {/each}
      {/if}
    </div>

    <!-- Footer / Pagination -->
    <div class="bg-[#1e1e2d] border-t border-gray-700 p-3 flex justify-between items-center text-xs text-gray-400">
      <div class="flex gap-1 items-center">
        <button type="button" class="w-8 h-8 flex items-center justify-center rounded bg-[#2b2b3d] hover:bg-gray-600 disabled:opacity-30 text-white transition-colors" disabled={currentPage === 1} on:click={() => currentPage--}><ChevronLeft size={14} /></button>

        <div class="flex gap-1 px-2">
          <span class="w-8 h-8 flex items-center justify-center bg-white text-black font-bold rounded shadow-sm select-none">{currentPage}</span>
          {#if currentPage < totalPages}
            <span class="w-8 h-8 flex items-center justify-center text-gray-500 select-none">...</span>
            <button type="button" class="w-8 h-8 flex items-center justify-center bg-[#2b2b3d] hover:bg-gray-600 text-gray-300 rounded cursor-pointer transition-colors" on:click={() => (currentPage = totalPages)} aria-label="Go to last page">{totalPages}</button>
          {/if}
        </div>

        <button type="button" class="w-8 h-8 flex items-center justify-center rounded bg-[#2b2b3d] hover:bg-gray-600 disabled:opacity-30 text-white transition-colors" disabled={currentPage >= totalPages} on:click={() => currentPage++}><ChevronRight size={14} /></button>
      </div>

      <div class="flex items-center gap-3">
        <div class="flex items-center gap-2 bg-[#121212] px-2 py-1 rounded border border-gray-700">
          <span>Rows:</span>
          <select bind:value={itemsPerPage} class="bg-transparent outline-none text-white font-bold cursor-pointer">
            <option value={10}>10</option>
            <option value={20}>20</option>
            <option value={50}>50</option>
          </select>
        </div>
        <span>Showing {Math.min((currentPage - 1) * itemsPerPage + 1, totalItems)} - {Math.min(currentPage * itemsPerPage, totalItems)} of {totalItems}</span>
      </div>
    </div>
  </div>
</div>

<!-- MODAL POPUP -->
{#if showModal}
  <div class="fixed inset-0 z-[100] flex items-center justify-center bg-black/80 backdrop-blur-sm" transition:fade={{ duration: 150 }}>
    <div class="bg-[#1e1e2d] w-[95%] md:w-[650px] border border-gray-700 rounded-lg shadow-2xl flex flex-col max-h-[90vh]" transition:fly={{ y: 20, duration: 300 }}>
      
      <div class="p-5 border-b border-gray-700 flex justify-between items-center bg-[#252536] rounded-t-lg">
        <div>
          <h3 class="text-lg font-bold text-white">{isEditing ? "Edit Part" : "Add New Part"}</h3>
          <p class="text-gray-400 text-[10px] uppercase tracking-wider">Master Data Management</p>
        </div>
        <button on:click={() => { showModal = false; resetForm(); }} class="text-gray-400 hover:text-white transition-colors"><X size={20} /></button>
      </div>

      <form on:submit|preventDefault={handleSubmit} class="p-6 overflow-y-auto custom-scrollbar space-y-5">
        
        <!-- Info Dasar -->
        <div class="grid grid-cols-2 gap-4">
          <div class="space-y-1">
            <label for="code" class="text-xs text-gray-400">Box Code</label>
            <input id="code" bind:value={form.code} class="w-full bg-[#121212] border border-gray-700 rounded p-2 text-white focus:border-white outline-none" placeholder="Box Code" required disabled={isEditing} />
          </div>
          <div class="space-y-1">
            <label for="type" class="text-xs text-gray-400">Category / Type</label>
            <select id="type" bind:value={form.type} class="w-full bg-[#121212] border border-gray-700 rounded p-2 text-white focus:border-white outline-none">
              <option value="carton">BOX (Carton)</option>
              <option value="pallet">SKID (Pallet)</option>
              <option value="wooden_crate">CRATE</option>
              <option value="other">OTHER</option>
            </select>
          </div>
        </div>
        <div class="space-y-1">
          <label for="name" class="text-xs text-gray-400">Description / Name</label>
          <input id="name" bind:value={form.name} class="w-full bg-[#121212] border border-gray-700 rounded p-2 text-white focus:border-white outline-none" placeholder="Description" />
        </div>

        <!-- Dimensi -->
        <div class="grid grid-cols-2 gap-6 pt-2">
            <!-- Inner Dimensions -->
            <div class="space-y-2">
                <h4 class="text-xs font-bold text-gray-500 uppercase border-b border-gray-700 pb-1 flex items-center gap-2"><Ruler size={12}/> Inner (mm)</h4>
                <div class="grid grid-cols-3 gap-2">
                    <div><label class="text-[10px] text-gray-600 block" for="il">L</label><input type="number" id="il" bind:value={form.inner_length} class="w-full bg-[#121212] border border-gray-700 rounded p-2 text-white text-right text-xs"/></div>
                    <div><label class="text-[10px] text-gray-600 block" for="iw">W</label><input type="number" id="iw" bind:value={form.inner_width} class="w-full bg-[#121212] border border-gray-700 rounded p-2 text-white text-right text-xs"/></div>
                    <div><label class="text-[10px] text-gray-600 block" for="ih">H</label><input type="number" id="ih" bind:value={form.inner_height} class="w-full bg-[#121212] border border-gray-700 rounded p-2 text-white text-right text-xs"/></div>
                </div>
            </div>
            <!-- Outer Dimensions -->
            <div class="space-y-2">
                <h4 class="text-xs font-bold text-white uppercase border-b border-gray-700 pb-1 flex items-center gap-2"><Box size={12}/> Outer (mm)</h4>
                <div class="grid grid-cols-3 gap-2">
                    <div><label class="text-[10px] text-gray-600 block" for="ol">L</label><input type="number" id="ol" bind:value={form.outer_length} class="w-full bg-[#252536] border border-gray-600 rounded p-2 text-white text-right text-xs font-bold"/></div>
                    <div><label class="text-[10px] text-gray-600 block" for="ow">W</label><input type="number" id="ow" bind:value={form.outer_width} class="w-full bg-[#252536] border border-gray-600 rounded p-2 text-white text-right text-xs font-bold"/></div>
                    <div><label class="text-[10px] text-gray-600 block" for="oh">H</label><input type="number" id="oh" bind:value={form.outer_height} class="w-full bg-[#252536] border border-gray-600 rounded p-2 text-white text-right text-xs font-bold"/></div>
                </div>
            </div>
        </div>
      </form>

      <div class="p-5 border-t border-gray-700 bg-[#252536] rounded-b-lg flex justify-end gap-3">
        <button on:click={() => { showModal = false; resetForm(); }} class="px-4 py-2 rounded border border-gray-600 text-gray-300 hover:bg-gray-700 text-xs font-bold">CANCEL</button>
        <button on:click={handleSubmit} disabled={isSaving} class="px-6 py-2 rounded bg-white hover:bg-gray-200 text-black text-xs font-bold shadow-lg flex items-center gap-2 disabled:opacity-50">
          {isSaving ? "SAVING..." : "SAVE PART"}
        </button>
      </div>
    </div>
  </div>
{/if}

<style>
  .custom-scrollbar::-webkit-scrollbar { width: 4px; }
  .custom-scrollbar::-webkit-scrollbar-track { background: #15151a; }
  .custom-scrollbar::-webkit-scrollbar-thumb { background: #333; border-radius: 2px; }
  .custom-scrollbar::-webkit-scrollbar-thumb:hover { background: #555; }
</style>
