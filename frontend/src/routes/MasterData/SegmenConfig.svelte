<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "../../lib/api";
  import {
    Plus, Trash2, Search, X, Edit2, ChevronLeft, ChevronRight, Grid, Save, Layout
  } from "lucide-svelte";
  import { fly, fade } from "svelte/transition";

  // --- Types ---
  interface SegmentPattern {
    id?: string;
    name: string;
    // Array string untuk Pattern 1 sampai Pattern 7
    pattern_config: string[]; 
    description?: string;
    is_active: boolean;
  }

  // --- State ---
  let patterns: SegmentPattern[] = [];
  let isLoading = false;
  let isSaving = false;
  let showModal = false;
  let isEditing = false;
  let searchTerm = "";
  let currentTime = new Date();

  // Pagination
  let currentPage = 1;
  let itemsPerPage = 10;
  
  // Form State (Default 7 elemen string kosong)
  let form: SegmentPattern = {
    name: "",
    pattern_config: ["", "", "", "", "", "", ""], 
    description: "",
    is_active: true
  };

  onMount(() => {
    loadData();
    const timer = setInterval(() => (currentTime = new Date()), 1000);
    return () => clearInterval(timer);
  });

  async function loadData() {
    isLoading = true;
    try {
      const res = await api.getSegmentPatterns();
      patterns = res;
    } catch (e) {
      console.error("Failed to load patterns:", e);
    } finally {
      isLoading = false;
    }
  }

  function resetForm() {
    form = { 
        name: "", 
        pattern_config: ["", "", "", "", "", "", ""], 
        description: "", 
        is_active: true 
    };
    isEditing = false;
  }

  async function handleSubmit() {
    isSaving = true;
    try {
      // Pastikan config selalu 7 elemen (isi string kosong jika tidak diisi)
      const cleanConfig = form.pattern_config.map(item => item ? item.trim() : "-");
      
      const payload = {
        ...form,
        pattern_config: cleanConfig
      };

      if (isEditing && form.id) {
        await api.updateSegmentPattern(form.id, payload);
      } else {
        await api.createSegmentPattern(payload);
      }
      showModal = false;
      loadData();
    } catch (e) {
      alert("Gagal menyimpan pattern: " + (e.message || "Server Error"));
    } finally {
      isSaving = false;
    }
  }

  function handleEdit(pt: SegmentPattern) {
    // Clone config agar reaktif dan pastikan length 7
    const config = [...(pt.pattern_config || [])];
    while(config.length < 7) config.push("");

    form = { ...pt, pattern_config: config };
    isEditing = true;
    showModal = true;
  }

  async function handleDelete(id: string) {
    if(!confirm("Hapus pattern ini? Tindakan tidak dapat dibatalkan.")) return;
    try { 
        await api.deleteSegmentPattern(id); 
        loadData(); 
    } catch(e) { 
        alert("Gagal menghapus: " + e.message); 
    }
  }

  // --- Reactive Helpers ---
  $: filteredPatterns = patterns.filter(p => 
    (p.name || "").toLowerCase().includes(searchTerm.toLowerCase()) || 
    p.pattern_config.some(c => c.toLowerCase().includes(searchTerm.toLowerCase()))
  );

  // Pagination Logic
  $: totalPages = Math.ceil(filteredPatterns.length / itemsPerPage);
  $: paginatedItems = filteredPatterns.slice(
    (currentPage - 1) * itemsPerPage,
    currentPage * itemsPerPage
  );

  $: dateString = currentTime.toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });
  $: timeString = currentTime.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" });
</script>

<div class="flex flex-col h-[calc(100vh-80px)] space-y-4 font-sans p-1">
  
  <!-- Header Section -->
  <div class="flex flex-col md:flex-row justify-between items-end gap-4 p-1">
    <div>
      <h1 class="text-2xl font-bold text-white tracking-wide">Master Segments</h1>
      <p class="text-xs text-gray-400 mt-1">{dateString} - {timeString}</p>
    </div>

    <div class="flex gap-3">
        <!-- Search -->
        <div class="relative group">
            <div class="absolute inset-0 bg-red-600/20 blur-sm rounded-lg opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>
            <div class="relative flex items-center bg-[#2b2b40] border border-gray-600 rounded-lg overflow-hidden w-64">
              <Search size={16} class="ml-3 text-gray-400" />
              <input
                type="text"
                bind:value={searchTerm}
                placeholder="Search..."
                class="w-full py-2 px-3 bg-transparent text-sm text-white placeholder-gray-500 focus:outline-none"
              />
            </div>
        </div>

        <!-- Add Button -->
        <button
            on:click={() => { resetForm(); showModal = true; }}
            class="bg-white hover:bg-gray-200 text-black px-4 py-2 rounded-lg text-sm font-bold flex items-center gap-2 shadow-lg transition-transform hover:scale-105"
        >
            <Plus size={16} /> Add Pattern
        </button>
    </div>
  </div>

  <!-- Table Container -->
  <div class="flex-1 bg-[#1e1e2d] rounded-xl border border-gray-700 overflow-hidden flex flex-col shadow-2xl relative">
    
    <!-- Table Header (Dynamic Columns Pattern 1 - 7) -->
    <div class="grid grid-cols-[180px_repeat(7,_1fr)_80px] bg-[#2b2b40] text-[11px] font-bold text-gray-400 uppercase tracking-wider border-b border-gray-600 sticky top-0 z-10">
      <div class="p-3 border-r border-gray-600/30 flex items-center">Pattern Name</div>
      {#each Array(7) as _, i}
        <div class="p-3 border-r border-gray-600/30 text-center flex justify-center items-center gap-1">
            <Layout size={12} class="opacity-50"/> <span>Pattern {i + 1}</span>
        </div>
      {/each}
      <div class="p-3 text-center">Action</div>
    </div>

    <!-- Table Body -->
    <div class="overflow-y-auto flex-1 custom-scrollbar">
      {#if isLoading}
        <div class="flex flex-col items-center justify-center h-full text-gray-500 gap-2">
            <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-white"></div>
            <span class="text-xs">Loading Patterns...</span>
        </div>
      {:else if filteredPatterns.length === 0}
         <div class="flex flex-col items-center justify-center h-full text-gray-600 gap-2 opacity-50">
            <Layout size={40} />
            <span class="text-sm">No patterns found in database.</span>
         </div>
      {:else}
        {#each paginatedItems as item (item.id)}
          <div class="grid grid-cols-[180px_repeat(7,_1fr)_80px] border-b border-gray-700/50 hover:bg-[#2b2b40] transition-colors text-xs text-gray-300 min-h-[44px] items-center group">
            
            <!-- Pattern Name -->
            <div class="p-3 border-r border-gray-700/50 font-bold text-white truncate pl-4" title={item.name}>
                {item.name}
            </div>

            <!-- Dynamic Configs (7 Columns) -->
            {#each Array(7) as _, i}
               <div class="p-2 border-r border-gray-700/50 text-center font-mono flex items-center justify-center">
                  {#if item.pattern_config[i] && item.pattern_config[i] !== "-" && item.pattern_config[i] !== ""}
                    <span class="px-2 py-0.5 rounded bg-gray-700/50 border border-gray-600 text-gray-200 font-bold min-w-[40px]">
                        {item.pattern_config[i]}
                    </span>
                  {:else}
                    <span class="text-gray-600">-</span>
                  {/if}
               </div>
            {/each}

            <!-- Action Buttons -->
            <div class="p-2 flex items-center justify-center gap-2">
                <button on:click={() => handleEdit(item)} class="text-gray-500 hover:text-white transition-colors" title="Edit">
                    <Edit2 size={14}/>
                </button>
                <button on:click={() => handleDelete(item.id!)} class="text-gray-500 hover:text-red-500 transition-colors" title="Delete">
                    <Trash2 size={14}/>
                </button>
            </div>

          </div>
        {/each}
      {/if}
    </div>

    <!-- Pagination Footer -->
    <div class="bg-[#2b2b40] border-t border-gray-700 p-2 flex justify-between items-center text-xs text-gray-400">
        <div class="flex gap-2 items-center">
            <button class="p-1 rounded hover:bg-white/10 disabled:opacity-30" disabled={currentPage === 1} on:click={() => currentPage--}><ChevronLeft size={16} /></button>
            <span class="bg-red-600 text-white px-2 py-0.5 rounded text-[10px] font-bold min-w-[40px] text-center">{currentPage} / {totalPages || 1}</span>
            <button class="p-1 rounded hover:bg-white/10 disabled:opacity-30" disabled={currentPage >= totalPages} on:click={() => currentPage++}><ChevronRight size={16} /></button>
        </div>
        <span>Showing {filteredPatterns.length} entries</span>
    </div>

  </div>
</div>

<!-- MODAL FORM -->
{#if showModal}
  <div class="fixed inset-0 z-[100] flex items-center justify-center bg-black/70 backdrop-blur-sm" transition:fade={{ duration: 150 }}>
    <div class="bg-[#1e1e2d] w-[95%] md:w-[700px] border border-gray-700 rounded-xl shadow-2xl flex flex-col max-h-[90vh]" transition:fly={{ y: 20, duration: 300 }}>
      
      <div class="p-5 border-b border-gray-700 flex justify-between items-center bg-[#252536] rounded-t-xl">
        <div>
            <h3 class="text-xl font-bold text-white">{isEditing ? "Edit Segment Pattern" : "New Segment Pattern"}</h3>
            <p class="text-gray-400 text-xs">Configure loading patterns for container segments</p>
        </div>
        <button on:click={() => showModal = false} class="text-gray-400 hover:text-white transition-colors"><X size={24} /></button>
      </div>

      <form on:submit|preventDefault={handleSubmit} class="p-6 overflow-y-auto custom-scrollbar space-y-6">
         
         <!-- Nama Pattern -->
         <div class="space-y-2">
            <label class="text-xs text-gray-400 uppercase font-bold tracking-wider ml-1">Pattern Name / Identifier</label>
            <input 
                bind:value={form.name} 
                class="w-full bg-[#2b2b40] border border-gray-600 rounded-lg p-3 text-white focus:border-red-500 focus:outline-none transition-colors" 
                placeholder="e.g. Standard Loading A" 
                required 
            />
         </div>

         <!-- Grid Input Patterns (7 Slots) -->
         <div class="space-y-3">
             <label class="text-xs text-gray-400 uppercase font-bold flex items-center gap-2 ml-1">
                <Grid size={14} class="text-red-500"/> Segment Configuration (Box Codes)
             </label>
             
             <div class="grid grid-cols-7 gap-2 bg-[#151521] p-4 rounded-lg border border-gray-700 shadow-inner">
                {#each form.pattern_config as code, i}
                   <div class="space-y-1 text-center">
                      <span class="text-[9px] text-gray-500 block uppercase font-bold">Pat {i+1}</span>
                      <input 
                        bind:value={form.pattern_config[i]} 
                        class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-center text-white font-mono text-xs focus:border-red-500 focus:bg-[#32324a] outline-none placeholder-gray-600 transition-all"
                        placeholder="-" 
                      />
                   </div>
                {/each}
             </div>
             <p class="text-[10px] text-gray-500 ml-1 italic">* Enter Box Codes (e.g. P1, 2UL) for each segment position. Leave blank or use '-' for empty slots.</p>
         </div>

         <!-- Description -->
         <div class="space-y-2">
            <label class="text-xs text-gray-400 uppercase font-bold ml-1">Description (Optional)</label>
            <textarea 
                bind:value={form.description} 
                class="w-full bg-[#2b2b40] border border-gray-600 rounded-lg p-3 text-white focus:border-red-500 outline-none text-sm min-h-[80px]" 
                placeholder="Add notes about this pattern..."
            ></textarea>
         </div>

      </form>

      <div class="p-5 border-t border-gray-700 bg-[#252536] rounded-b-xl flex justify-end gap-3">
        <button on:click={() => showModal = false} class="px-6 py-2 rounded-lg border border-gray-500 text-gray-300 hover:bg-gray-700 transition-colors text-sm font-medium">Cancel</button>
        <button 
            on:click={handleSubmit} 
            disabled={isSaving} 
            class="px-6 py-2 rounded-lg bg-red-600 hover:bg-red-700 text-white font-bold shadow-lg flex items-center gap-2 disabled:opacity-50 transition-transform hover:scale-105"
        >
           <Save size={16}/> {isSaving ? "Saving..." : "Save Pattern"}
        </button>
      </div>

    </div>
  </div>
{/if}

<style>
  .custom-scrollbar::-webkit-scrollbar { width: 6px; height: 6px; }
  .custom-scrollbar::-webkit-scrollbar-track { background: #1e1e2d; }
  .custom-scrollbar::-webkit-scrollbar-thumb { background: #3e3e52; border-radius: 3px; }
  .custom-scrollbar::-webkit-scrollbar-thumb:hover { background: #5e5e72; }
</style>
