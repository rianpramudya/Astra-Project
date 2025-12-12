<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "../../lib/api";
  import {
    Plus, Trash2, Search, X, Edit2, ChevronLeft, ChevronRight, Box, Settings
  } from "lucide-svelte";
  import { fly, fade } from "svelte/transition";

  // --- Types ---
  interface PackingLineData {
    id?: string;
    code: string;
    name: string;
    category: string; // S, M, L, XL
    is_active: boolean;
  }

  // --- State ---
  let lines: PackingLineData[] = [];
  let isLoading = false;
  let isSaving = false;
  let showModal = false;
  let isEditing = false;
  let searchTerm = "";
  let currentTime = new Date();

  // Pagination
  let currentPage = 1;
  let itemsPerPage = 10;
  
  // Form State
  let form: PackingLineData = { code: "", name: "", category: "M", is_active: true };

  onMount(() => {
    loadData();
    const timer = setInterval(() => (currentTime = new Date()), 1000);
    return () => clearInterval(timer);
  });

  async function loadData() {
    isLoading = true;
    try {
      // Kita pakai endpoint yang sama, karena datanya sumbernya satu
      const res = await api.getPackingLines();
      lines = res;
    } catch (e) {
      console.error("Failed to load packing lines:", e);
    } finally {
      isLoading = false;
    }
  }

  function resetForm() {
    form = { code: "", name: "", category: "M", is_active: true };
    isEditing = false;
  }

  async function handleSubmit() {
    isSaving = true;
    try {
      if (isEditing && form.id) {
        await api.updatePackingLine(form.id, form);
      } else {
        await api.createPackingLine(form);
      }
      showModal = false;
      loadData();
    } catch (e) {
      alert("Error: " + (e.message || "Server Error"));
    } finally {
      isSaving = false;
    }
  }

  function handleEdit(item: PackingLineData) {
    form = { ...item };
    isEditing = true;
    showModal = true;
  }

  async function handleDelete(id: string) {
    if(!confirm("Hapus Packing Line ini? Data monitoring terkait line ini mungkin akan hilang.")) return;
    try { await api.deletePackingLine(id); loadData(); } catch(e) { alert("Error: " + e.message); }
  }

  // --- Reactive Helpers ---
  $: filteredItems = lines.filter(l => 
    l.name.toLowerCase().includes(searchTerm.toLowerCase()) || 
    l.code.toLowerCase().includes(searchTerm.toLowerCase())
  );
  $: totalPages = Math.ceil(filteredItems.length / itemsPerPage);
  $: paginatedItems = filteredItems.slice((currentPage - 1) * itemsPerPage, currentPage * itemsPerPage);
  
  $: dateString = currentTime.toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });
  $: timeString = currentTime.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" });
</script>

<div class="flex flex-col h-[calc(100vh-80px)] space-y-4 font-sans p-1">
  
  <!-- Header Section -->
  <div class="flex flex-col md:flex-row justify-between items-end gap-4 p-1">
    <div>
      <h1 class="text-2xl font-bold text-white tracking-wide">Master Packing Line</h1>
      <p class="text-xs text-gray-400 mt-1">{dateString} - {timeString}</p>
    </div>

    <div class="flex gap-3">
        <!-- Search -->
        <div class="relative group">
            <div class="absolute inset-0 bg-white/10 blur-sm rounded-lg opacity-0 group-hover:opacity-100 transition-opacity"></div>
            <div class="relative flex items-center bg-[#2b2b40] border border-gray-600 rounded-lg overflow-hidden w-64">
              <Search size={16} class="ml-3 text-gray-400" />
              <input type="text" bind:value={searchTerm} placeholder="Search Line..." class="w-full py-2 px-3 bg-transparent text-sm text-white focus:outline-none" />
            </div>
        </div>

        <!-- Add Button -->
        <button on:click={() => { resetForm(); showModal = true; }} class="bg-white hover:bg-gray-200 text-black px-4 py-2 rounded-lg text-sm font-bold flex items-center gap-2 shadow-lg hover:scale-105 transition-transform">
            <Plus size={16} /> Add Line
        </button>
    </div>
  </div>

  <!-- Table Container -->
  <div class="flex-1 bg-[#1e1e2d] rounded-xl border border-gray-700 overflow-hidden flex flex-col shadow-2xl relative">
    
    <!-- Table Header -->
    <div class="grid grid-cols-[50px_1.5fr_2fr_1fr_100px] bg-[#2b2b40] text-[11px] font-bold text-gray-400 uppercase tracking-wider border-b border-gray-600 sticky top-0 z-10">
      <div class="p-3 border-r border-gray-600/30 flex items-center justify-center">No</div>
      <div class="p-3 border-r border-gray-600/30 flex items-center">Line Code</div>
      <div class="p-3 border-r border-gray-600/30 flex items-center">Line Name</div>
      <div class="p-3 border-r border-gray-600/30 flex items-center justify-center">Category (Size)</div>
      <div class="p-3 text-center">Action</div>
    </div>

    <!-- Table Body -->
    <div class="overflow-y-auto flex-1 custom-scrollbar">
      {#if isLoading}
        <div class="flex items-center justify-center h-full text-gray-500 text-xs">Loading...</div>
      {:else if paginatedItems.length === 0}
         <div class="flex items-center justify-center h-full text-gray-600 text-sm gap-2"><Settings size={32}/> No Lines Configured</div>
      {:else}
        {#each paginatedItems as item, i (item.id)}
          <div class="grid grid-cols-[50px_1.5fr_2fr_1fr_100px] border-b border-gray-700/50 hover:bg-[#2b2b40] transition-colors text-xs text-gray-300 min-h-[44px] items-center">
            
            <div class="p-3 text-center text-gray-500 border-r border-gray-700/50">{(currentPage - 1) * itemsPerPage + i + 1}</div>
            
            <div class="p-3 font-bold text-white border-r border-gray-700/50 font-mono">
                {item.code}
            </div>
            
            <div class="p-3 border-r border-gray-700/50">
                {item.name}
            </div>

            <div class="p-3 border-r border-gray-700/50 flex justify-center">
                <span class="px-2 py-1 rounded bg-gray-700 border border-gray-600 text-white font-bold text-[10px] w-8 text-center">
                    {item.category}
                </span>
            </div>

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
            <button class="p-1 rounded hover:bg-white/10 disabled:opacity-30" disabled={currentPage === 1} on:click={() => currentPage--}><ChevronLeft size={16}/></button>
            <span class="bg-white text-black px-2 py-0.5 rounded font-bold">{currentPage}</span>
            <button class="p-1 rounded hover:bg-white/10 disabled:opacity-30" disabled={currentPage >= totalPages} on:click={() => currentPage++}><ChevronRight size={16}/></button>
        </div>
        <span>Showing {paginatedItems.length} of {lines.length} entries</span>
    </div>
  </div>
</div>

<!-- Modal Form -->
{#if showModal}
  <div class="fixed inset-0 z-[100] flex items-center justify-center bg-black/70 backdrop-blur-sm" transition:fade={{ duration: 150 }}>
    <div class="bg-[#1e1e2d] w-[95%] md:w-[500px] border border-gray-700 rounded-xl shadow-2xl flex flex-col max-h-[90vh]" transition:fly={{ y: 20, duration: 300 }}>
      
      <div class="p-5 border-b border-gray-700 flex justify-between items-center bg-[#252536] rounded-t-xl">
        <div>
            <h3 class="text-xl font-bold text-white">{isEditing ? "Edit Packing Line" : "New Packing Line"}</h3>
            <p class="text-[10px] text-gray-400">Register new line to be monitored in Yellow Line</p>
        </div>
        <button on:click={() => showModal = false} class="text-gray-400 hover:text-white transition-colors"><X size={24} /></button>
      </div>

      <form on:submit|preventDefault={handleSubmit} class="p-6 overflow-y-auto custom-scrollbar space-y-6">
         
         <!-- Code Input -->
         <div class="space-y-1">
            <label class="text-xs text-gray-400 font-bold uppercase ml-1">Line Code</label>
            <input 
                bind:value={form.code} 
                class="w-full bg-[#2b2b40] border border-gray-600 rounded-lg p-3 text-white focus:border-white focus:outline-none transition-colors font-mono" 
                placeholder="e.g. PL-S-01" 
                required 
            />
         </div>

         <!-- Name Input -->
         <div class="space-y-1">
            <label class="text-xs text-gray-400 font-bold uppercase ml-1">Line Name</label>
            <input 
                bind:value={form.name} 
                class="w-full bg-[#2b2b40] border border-gray-600 rounded-lg p-3 text-white focus:border-white focus:outline-none transition-colors" 
                placeholder="e.g. Line 1" 
                required 
            />
         </div>

         <!-- Category Selector -->
         <div class="space-y-2">
            <label class="text-xs text-gray-400 font-bold uppercase ml-1">Category (Size)</label>
            <div class="grid grid-cols-4 gap-3">
               {#each ['S', 'M', 'L', 'XL'] as cat}
                 <button 
                    type="button" 
                    class="py-3 rounded-lg border text-sm font-bold transition-all flex items-center justify-center shadow-md
                    {form.category === cat 
                        ? 'bg-white text-black border-white ring-2 ring-white/50' 
                        : 'bg-[#2b2b40] text-gray-400 border-gray-600 hover:border-gray-400 hover:bg-[#32324a]'}"
                    on:click={() => form.category = cat}
                 >
                    {cat}
                 </button>
               {/each}
            </div>
            <p class="text-[10px] text-gray-500 ml-1 italic">* This determines grouping in Monitoring Dashboard.</p>
         </div>

      </form>

      <div class="p-5 border-t border-gray-700 bg-[#252536] rounded-b-xl flex justify-end gap-3">
        <button on:click={() => showModal = false} class="px-6 py-2 rounded-lg border border-gray-500 text-gray-300 hover:bg-gray-700 transition-colors text-sm font-medium">Cancel</button>
        <button 
            on:click={handleSubmit} 
            disabled={isSaving} 
            class="px-6 py-2 rounded-lg bg-white hover:bg-gray-200 text-black font-bold shadow-lg flex items-center gap-2 disabled:opacity-50 transition-transform hover:scale-105"
        >
           {isSaving ? "Saving..." : "Save Line"}
        </button>
      </div>

    </div>
  </div>
{/if}

<style>
  .custom-scrollbar::-webkit-scrollbar { width: 6px; }
  .custom-scrollbar::-webkit-scrollbar-track { background: #1e1e2d; }
  .custom-scrollbar::-webkit-scrollbar-thumb { background: #3e3e52; border-radius: 3px; }
</style>
