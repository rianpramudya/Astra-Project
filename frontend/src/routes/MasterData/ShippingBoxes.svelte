<script lang="ts">
  import { onMount } from "svelte";
  // Import API menggunakan path relatif
  import { api } from "../../lib/api"; 
  import {
    Plus, Trash2, Box, Search, X, FileSpreadsheet, ChevronLeft, ChevronRight,
    Save, Ruler, Weight, Layers, Settings // Ikon Lucide yang dipakai
  } from "lucide-svelte";
  import { fly, fade } from "svelte/transition";
  import { cubicOut } from "svelte/easing";
  // import type { BoxRead } from "$lib/schemas/box"; // Dihapus untuk menghindari Error 2307

  // --- TYPE BOX (Mencerminkan app/schemas/box.py Anda) ---
  interface BoxData {
      id?: string;
      code: string; 
      name?: string;
      type: string; 
      inner_length: number; // mm
      inner_width: number;  // mm
      inner_height: number; // mm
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
      type: "carton", // Default dari box.py
      inner_length: 0,
      inner_width: 0,
      inner_height: 0,
      max_weight: undefined, // Default dari box.py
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
      boxes = res; // Isi state boxes
      totalItems = boxes.length;
      // ... (Logika Pagination) ...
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
      // Data yang dikirim harus sesuai dengan BoxCreate (kecuali ID)
      const payload = {
        code: form.code,
        name: form.name,
        type: form.type,
        // Pastikan nilai dikonversi ke Number (dan 0 jika kosong)
        inner_length: Number(form.inner_length) || 0, 
        inner_width: Number(form.inner_width) || 0,
        inner_height: Number(form.inner_height) || 0,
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
      alert("Gagal menyimpan data Box. Detail: " + (e.message || 'Server error'));
    } finally {
      isSaving = false;
    }
  }

  // --- HANDLER EDIT ---
  function handleEdit(box: BoxData) {
    // Isi form dari data Box
    form = {
        id: box.id,
        code: box.code,
        name: box.name,
        type: box.type,
        inner_length: box.inner_length,
        inner_width: box.inner_width,
        inner_height: box.inner_height,
        max_weight: box.max_weight,
        status: box.status,
        meta_data: box.meta_data || createEmptyForm().meta_data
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
      alert("Gagal menghapus data Box: " + (e.message || 'Server error'));
    }
  }

  // --- Reactive Helpers ---
  // Konversi dari mm ke cm untuk tampilan
  const toCM = (val: number) => (val ? (val / 10).toFixed(2) : "0.00");
  
  // Filter dan Pagination (Sama)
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
    if (currentPage > totalPages && totalPages > 0) {
      currentPage = totalPages;
    } else if (currentPage < 1 && totalPages > 0) {
      currentPage = 1;
    }
  }

  // Waktu (Sama)
  $: dateString = currentTime.toLocaleDateString("en-GB", {
    day: "numeric",
    month: "long",
    year: "numeric",
  });
  $: timeString = currentTime.toLocaleTimeString("en-GB", {
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  });
</script>

<div class="flex flex-col h-[calc(100vh-80px)] space-y-4">
  <div class="flex flex-col md:flex-row justify-between items-end gap-4 p-1">
    <div>
      <h1 class="text-2xl font-bold text-white tracking-wide">📦 Master Shipping Box</h1>
      <p class="text-xs text-gray-400 mt-1">{dateString} - {timeString}</p>
    </div>

    <div class="flex gap-3">
      <div class="relative group">
        <div class="absolute inset-0 bg-toyota-red/20 blur-sm rounded-lg opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>
        <div class="relative flex items-center bg-[#2b2b40] border border-gray-600 rounded-lg overflow-hidden w-64">
          <Search size={16} class="ml-3 text-gray-400" />
          <input
            id="search_box"
            type="text"
            bind:value={searchTerm}
            placeholder="Search Box Code/Name..."
            class="w-full py-2 px-3 bg-transparent text-sm text-white placeholder-gray-500 focus:outline-none"
          />
        </div>
      </div>
      
      <button class="bg-[#3e3e52] hover:bg-[#4e4e64] text-white px-4 py-2 rounded-lg text-sm font-medium flex items-center gap-2 transition-colors border border-gray-600 hover:scale-[1.02]">
        <FileSpreadsheet size={16} />
        <span class="hidden md:inline">Import Boxes</span>
      </button>

      <button
        on:click={() => {
          resetForm();
          showModal = true;
        }}
        class="bg-toyota-red hover:bg-[#b80012] text-white px-4 py-2 rounded-lg text-sm font-bold flex items-center gap-2 shadow-lg shadow-toyota-red/30 transition-transform hover:scale-105"
      >
        <Plus size={16} /> Add Box
      </button>
    </div>
  </div>

  <div class="flex-1 bg-[#1e1e2d] rounded-xl border border-gray-700 overflow-hidden flex flex-col shadow-2xl relative">
    
    <div class="grid grid-cols-[30px_1.5fr_1.5fr_2fr_1fr_80px] bg-[#2b2b40] text-xs font-bold text-gray-400 uppercase tracking-wider border-b border-gray-600 sticky top-0 z-10">
      <div class="p-2 text-center self-center">#</div>
      <div class="p-2 self-center">Box Code</div>
      <div class="p-2 self-center">Name / Type</div>
      <div class="p-2 self-center">Inner Dimension (cm)</div>
      <div class="p-2 text-center self-center">Max Weight (kg)</div>
      <div class="p-2 text-center self-center bg-[#252536]">Act</div>
    </div>

    <div class="overflow-y-auto flex-1 custom-scrollbar">
      {#if isLoading}
        <div class="flex flex-col items-center justify-center h-full text-gray-500 gap-2">
          <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-toyota-red"></div>
          <span class="text-xs">Loading Boxes Data...</span>
        </div>
      {:else if filteredBoxes.length === 0}
        <div class="flex flex-col items-center justify-center h-full text-gray-600 gap-2 opacity-50">
          <Box size={48} />
          <span class="text-sm">No shipping boxes found in the database.</span>
        </div>
      {:else}
        {#each paginatedBoxes as box, i (box.id)}
          <div
            in:fly={{ y: 10, duration: 300, delay: i * 20, easing: cubicOut }}
            class="grid grid-cols-[30px_1.5fr_1.5fr_2fr_1fr_80px] border-b border-gray-700/50 hover:bg-[#2b2b40] transition-colors text-xs text-gray-300 items-center group min-h-[40px]"
          >
            <div class="p-2 text-center text-gray-500 font-mono">
              {(currentPage - 1) * itemsPerPage + i + 1}
            </div>

            <div class="p-2 font-bold text-white font-mono text-[11px] truncate" title={box.code}>
              {box.code}
            </div>

            <div class="p-2 truncate">
              <span class="text-white font-medium block truncate" title={box.name}>{box.name || 'N/A'}</span>
              <span class="text-gray-500 block text-[9px] mt-0.5">Type: {box.type || 'BOX'}</span>
            </div>

            <div class="p-2 font-mono text-[10px] text-gray-400 truncate" title={`${toCM(box.inner_length)} x ${toCM(box.inner_width)} x ${toCM(box.inner_height)} cm (Inner)`}>
              {toCM(box.inner_length)}x{toCM(box.inner_width)}x{toCM(box.inner_height)}
            </div>
            
            <div class="p-2 text-center font-mono text-gray-300 text-[11px]">
              {box.max_weight ? box.max_weight.toFixed(1) : '-'}
            </div>
            
            <div class="p-2 text-center sticky right-0 bg-[#1e1e2d] group-hover:bg-[#2b2b40] h-full flex items-center justify-center shadow-[-5px_0_10px_rgba(0,0,0,0.2)]">
              <button on:click={() => handleEdit(box)} title="Edit" class="p-1.5 hover:bg-white/10 text-gray-500 hover:text-white rounded transition-colors mr-1">
                  <Settings size={14} /> 
              </button>
              
              <button
                on:click={() => handleDelete(box.id!)}
                title="Delete"
                class="p-1.5 hover:bg-red-500/20 text-gray-500 hover:text-red-500 rounded transition-colors"
              >
                <Trash2 size={14} />
              </button>
            </div>
          </div>
        {/each}
      {/if}
    </div>

    <div class="bg-[#2b2b40] border-t border-gray-700 p-2 flex justify-between items-center text-xs text-gray-400">
       <div class="flex gap-2 items-center">
        <button
          class="p-1 rounded hover:bg-white/10 disabled:opacity-30 transition-colors"
          disabled={currentPage === 1}
          on:click={() => currentPage--}><ChevronLeft size={16} /></button
        >
        <span
          class="bg-toyota-red text-white px-2 py-0.5 rounded text-[10px] font-bold min-w-[40px] text-center"
          >{currentPage} / {totalPages}</span
        >
        <button
          class="p-1 rounded hover:bg-white/10 disabled:opacity-30 transition-colors"
          disabled={currentPage >= totalPages}
          on:click={() => currentPage++}><ChevronRight size={16} /></button
        >
      </div>
      <div class="flex items-center gap-2">
        <span>Showing {paginatedBoxes.length} of {totalItems} entries</span>
        <select
          bind:value={itemsPerPage}
          class="bg-[#1e1e2d] border border-gray-600 rounded px-1 outline-none text-[10px]"
        >
          <option value={10}>10</option>
          <option value={20}>20</option>
          <option value={50}>50</option>
        </select>
      </div>
    </div>
  </div>
</div>

{#if showModal}
  <div class="fixed inset-0 z-[100] flex items-center justify-center bg-black/70 backdrop-blur-sm" transition:fade={{ duration: 150 }}>
    <div
      class="bg-[#1e1e2d] w-[95%] md:w-[600px] border border-gray-700 rounded-xl shadow-2xl flex flex-col max-h-[90vh]"
      transition:fly={{ y: 20, duration: 300 }}
    >
      <div class="p-5 border-b border-gray-700 flex justify-between items-center bg-[#252536] rounded-t-xl">
        <div>
          <h3 class="text-xl font-bold text-white">{isEditing ? 'Edit Shipping Box' : 'Add New Shipping Box'}</h3>
          <p class="text-gray-400 text-xs">{(isEditing ? 'Update existing Box master data' : 'Create new Box master data entry')}</p>
        </div>
        <button
          on:click={() => {showModal = false; resetForm();}}
          class="text-gray-400 hover:text-white transition-colors"><X size={24} /></button
        >
      </div>

      <form on:submit|preventDefault={handleSubmit} class="p-6 overflow-y-auto custom-scrollbar">
        
        <div class="space-y-6">
          
          <div class="space-y-6 bg-[#151521] p-4 rounded-lg border border-gray-700/50 shadow-inner">
             <h4 class="text-base font-semibold text-white flex items-center gap-2 border-b border-gray-700/50 pb-2">
               <Layers size={18} class="text-toyota-red" /> Box Identification & Type
             </h4>
             
             <div class="space-y-1">
               <label for="box_code" class="text-xs font-bold text-gray-400 uppercase ml-1 block">Box Code *</label>
               <input
                 id="box_code"
                 bind:value={form.code}
                 placeholder="e.g. CART-001 / P1-BOX"
                 class="w-full p-2.5 rounded-lg bg-[#2b2b40] border border-gray-600 text-white focus:border-toyota-red focus:outline-none disabled:opacity-70 disabled:bg-gray-800/50"
                 disabled={isEditing} 
                 required
               />
             </div>
             
             <div class="space-y-1">
               <label for="box_name" class="text-xs font-bold text-gray-400 uppercase ml-1 block">Box Name</label>
               <input
                 id="box_name"
                 bind:value={form.name}
                 placeholder="Karton Box Tipe A"
                 class="w-full p-2.5 rounded-lg bg-[#2b2b40] border border-gray-600 text-white focus:border-toyota-red focus:outline-none"
               />
             </div>
             
             <div class="grid grid-cols-2 gap-4">
                 <div class="space-y-1">
                   <label for="box_type" class="text-xs font-bold text-gray-400 uppercase ml-1 block">Box Type</label>
                   <select
                     id="box_type"
                     bind:value={form.type}
                     class="w-full p-2.5 rounded-lg bg-[#2b2b40] border border-gray-600 text-white focus:border-toyota-red outline-none"
                   >
                      <option>carton</option>
                      <option>pallet</option>
                      <option>wooden_crate</option>
                      <option>other</option>
                   </select>
                 </div>
                 
                 <div class="space-y-1">
                   <label for="box_status" class="text-xs font-bold text-gray-400 uppercase ml-1 block">Status</label>
                   <select
                     id="box_status"
                     bind:value={form.status}
                     class="w-full p-2.5 rounded-lg bg-[#2b2b40] border border-gray-600 text-white focus:border-toyota-red outline-none"
                   >
                      <option>available</option>
                      <option>in_use</option>
                      <option>maintenance</option>
                   </select>
                 </div>
             </div>
          </div>

          <div class="bg-[#151521] p-4 rounded-lg border border-gray-700/50 space-y-4 shadow-inner">
            <h4 class="text-xs font-bold text-gray-300 flex items-center gap-2 mb-3">
                <Ruler size={14} class="text-toyota-red" /> Inner Dimensions (mm)
            </h4>
            
            <div class="grid grid-cols-3 gap-4">
              
              <div class="space-y-1">
                <label for="inner_length" class="text-[10px] text-gray-500 block">Length (mm)</label>
                <input
                  id="inner_length"
                  type="number"
                  min="0"
                  bind:value={form.inner_length} 
                  class="w-full bg-[#2b2b40] border border-gray-600 rounded px-3 py-2 text-white text-right focus:border-toyota-red outline-none text-sm"
                  required
                />
              </div>
              
              <div class="space-y-1">
                <label for="inner_width" class="text-[10px] text-gray-500 block">Width (mm)</label>
                <input
                  id="inner_width"
                  type="number"
                  min="0"
                  bind:value={form.inner_width} 
                  class="w-full bg-[#2b2b40] border border-gray-600 rounded px-3 py-2 text-white text-right focus:border-toyota-red outline-none text-sm"
                  required
                />
              </div>
              
              <div class="space-y-1">
                <label for="inner_height" class="text-[10px] text-gray-500 block">Height (mm)</label>
                <input
                  id="inner_height"
                  type="number"
                  min="0"
                  bind:value={form.inner_height} 
                  class="w-full bg-[#2b2b40] border border-gray-600 rounded px-3 py-2 text-white text-right focus:border-toyota-red outline-none text-sm"
                  required
                />
              </div>

            </div>
          </div>
          
          <div class="space-y-1 relative pt-2 border-t border-gray-700/50">
              <label for="input_max_weight" class="text-[10px] text-toyota-red font-bold flex items-center gap-1">
                  <Weight size={12} /> Max Payload Weight (kg) (Optional)
              </label>
              <input
                  id="input_max_weight"
                  type="number"
                  min="0"
                  bind:value={form.max_weight}
                  class="w-full bg-[#2b2b40] border border-toyota-red/50 rounded px-3 py-2 text-white text-right font-bold focus:border-toyota-red outline-none text-base"
              />
          </div>
          
        </div>
      </form>

      <div class="p-5 border-t border-gray-700 bg-[#252536] rounded-b-xl flex justify-end gap-3">
        <button
          on:click={() => {showModal = false; resetForm();}}
          class="px-6 py-2 rounded-lg border border-gray-500 text-gray-300 hover:bg-gray-700 transition-colors"
          >Cancel</button
        >
        <button
          on:click={handleSubmit}
          disabled={isSaving}
          class="px-6 py-2 rounded-lg bg-toyota-red hover:bg-[#b80012] text-white font-bold shadow-lg flex items-center gap-2 disabled:opacity-50 transition-transform hover:scale-105"
        >
          <Save size={16} /> {isSaving ? (isEditing ? 'Updating...' : 'Save/Update...') : (isEditing ? 'Update Box' : 'Save New Box')}
        </button>
      </div>
    </div>
  </div>
{/if}

<style>
  /* Styling khusus Scrollbar (Sama) */
  .custom-scrollbar::-webkit-scrollbar {
    width: 6px;
    height: 6px;
  }
  .custom-scrollbar::-webkit-scrollbar-track {
    background: #1e1e2d;
  }
  .custom-scrollbar::-webkit-scrollbar-thumb {
    background: #3e3e52;
    border-radius: 3px;
  }
  .custom-scrollbar::-webkit-scrollbar-thumb:hover {
    background: #5e5e72;
  }
</style>