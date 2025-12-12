<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "../../lib/api";
  import {
    Plus, Trash2, Search, X, Edit2, ChevronLeft, ChevronRight, MapPin, AlignLeft, Layers
  } from "lucide-svelte";
  import { fly, fade } from "svelte/transition";

  // --- Types ---
  interface PickingLineData {
    id?: string;
    code: string; 
    description?: string;
    category: string; // S, M, L, XL (BARU)
    is_active: boolean;
  }

  // --- State ---
  let items: PickingLineData[] = [];
  let isLoading = false;
  let isSaving = false;
  let showModal = false;
  let isEditing = false;
  let searchTerm = "";
  let currentTime = new Date();

  // Pagination
  let currentPage = 1;
  let itemsPerPage = 10;
  
  // Form State (Default Category: M)
  let form: PickingLineData = { code: "", description: "", category: "M", is_active: true };

  onMount(() => {
    loadData();
    const timer = setInterval(() => (currentTime = new Date()), 1000);
    return () => clearInterval(timer);
  });

  async function loadData() {
    isLoading = true;
    try {
      const res = await api.getPickingLines();
      items = res;
    } catch (e) {
      console.error("Failed to load picking lines:", e);
    } finally {
      isLoading = false;
    }
  }

  function resetForm() {
    form = { code: "", description: "", category: "M", is_active: true };
    isEditing = false;
  }

  async function handleSubmit() {
    isSaving = true;
    try {
      if (isEditing && form.id) {
        await api.updatePickingLine(form.id, form);
      } else {
        await api.createPickingLine(form);
      }
      showModal = false;
      loadData();
    } catch (e) {
      alert("Error: " + (e.message || "Server Error"));
    } finally {
      isSaving = false;
    }
  }

  function handleEdit(item: PickingLineData) {
    form = { ...item };
    isEditing = true;
    showModal = true;
  }

  async function handleDelete(id: string) {
    if(!confirm("Hapus Picking Line ini?")) return;
    try { await api.deletePickingLine(id); loadData(); } catch(e) { alert("Error: " + e.message); }
  }

  // --- Reactive Helpers ---
  $: filteredItems = items.filter(i => 
    i.code.toLowerCase().includes(searchTerm.toLowerCase()) || 
    (i.description || "").toLowerCase().includes(searchTerm.toLowerCase())
  );
  $: totalPages = Math.ceil(filteredItems.length / itemsPerPage);
  $: paginatedItems = filteredItems.slice((currentPage - 1) * itemsPerPage, currentPage * itemsPerPage);
  
  $: dateString = currentTime.toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });
  $: timeString = currentTime.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" });
</script>

<div class="flex flex-col h-[calc(100vh-80px)] space-y-4 font-sans p-1">
  
  <!-- Header -->
  <div class="flex flex-col md:flex-row justify-between items-end gap-4 p-1">
    <div>
      <h1 class="text-2xl font-bold text-white tracking-wide">Master Picking Instruction Area</h1>
      <p class="text-xs text-gray-400 mt-1">{dateString} - {timeString}</p>
    </div>

    <div class="flex gap-3">
        <!-- Search -->
        <div class="relative group">
            <div class="absolute inset-0 bg-white/10 blur-sm rounded-lg opacity-0 group-hover:opacity-100 transition-opacity"></div>
            <div class="relative flex items-center bg-[#2b2b40] border border-gray-600 rounded-lg overflow-hidden w-64">
              <Search size={16} class="ml-3 text-gray-400" />
              <input type="text" bind:value={searchTerm} placeholder="Search..." class="w-full py-2 px-3 bg-transparent text-sm text-white focus:outline-none" />
            </div>
        </div>

        <!-- Add Button -->
        <button on:click={() => { resetForm(); showModal = true; }} class="bg-white hover:bg-gray-200 text-black px-4 py-2 rounded-lg text-sm font-bold flex items-center gap-2 shadow-lg hover:scale-105 transition-transform">
            <Plus size={16} /> Add Picking Area
        </button>
    </div>
  </div>

  <!-- Table Container -->
  <div class="flex-1 bg-[#1e1e2d] rounded-xl border border-gray-700 overflow-hidden flex flex-col shadow-2xl relative">
    
    <!-- Table Header -->
    <div class="grid grid-cols-[50px_1.5fr_1fr_2fr_100px] bg-[#2b2b40] text-[11px] font-bold text-gray-400 uppercase tracking-wider border-b border-gray-600 sticky top-0 z-10">
      <div class="p-3 border-r border-gray-600/30 flex items-center justify-center">No</div>
      <div class="p-3 border-r border-gray-600/30 flex items-center">Picking Code</div>
      <div class="p-3 border-r border-gray-600/30 flex items-center justify-center">Category</div>
      <div class="p-3 border-r border-gray-600/30 flex items-center">Description</div>
      <div class="p-3 text-center">Action</div>
    </div>

    <!-- Table Body -->
    <div class="overflow-y-auto flex-1 custom-scrollbar">
      {#if isLoading}
        <div class="flex items-center justify-center h-full text-gray-500 text-xs">Loading...</div>
      {:else if paginatedItems.length === 0}
         <div class="flex items-center justify-center h-full text-gray-600 text-sm gap-2"><MapPin size={32}/> No Data Found</div>
      {:else}
        {#each paginatedItems as item, i (item.id)}
          <div class="grid grid-cols-[50px_1.5fr_1fr_2fr_100px] border-b border-gray-700/50 hover:bg-[#2b2b40] transition-colors text-xs text-gray-300 min-h-[44px] items-center">
            
            <div class="p-3 text-center text-gray-500 border-r border-gray-700/50">{(currentPage - 1) * itemsPerPage + i + 1}</div>
            
            <div class="p-3 font-bold text-white border-r border-gray-700/50 flex items-center gap-2">
                <div class="w-2 h-2 rounded-full bg-blue-500"></div> {item.code}
            </div>

            <!-- Category Badge -->
            <div class="p-3 border-r border-gray-700/50 flex justify-center">
                <span class="px-2 py-0.5 rounded bg-gray-700 border border-gray-600 text-white font-bold text-[10px] w-8 text-center">
                    {item.category || "M"}
                </span>
            </div>

            <div class="p-3 text-gray-400 border-r border-gray-700/50 truncate">{item.description || '-'}</div>

            <div class="p-2 flex items-center justify-center gap-2">
                <button on:click={() => handleEdit(item)} class="text-gray-500 hover:text-white"><Edit2 size={14}/></button>
                <button on:click={() => handleDelete(item.id!)} class="text-gray-500 hover:text-red-500"><Trash2 size={14}/></button>
            </div>
          </div>
        {/each}
      {/if}
    </div>

    <!-- Footer -->
    <div class="bg-[#2b2b40] border-t border-gray-700 p-2 flex justify-between items-center text-xs text-gray-400">
        <div class="flex gap-2">
            <button class="p-1 hover:bg-white/10" disabled={currentPage === 1} on:click={() => currentPage--}><ChevronLeft size={16}/></button>
            <span class="bg-white text-black px-2 py-0.5 rounded font-bold">{currentPage}</span>
            <button class="p-1 hover:bg-white/10" disabled={currentPage >= totalPages} on:click={() => currentPage++}><ChevronRight size={16}/></button>
        </div>
        <span>Showing {paginatedItems.length} of {items.length} entries</span>
    </div>
  </div>
</div>

<!-- Modal Form -->
{#if showModal}
  <div class="fixed inset-0 z-[100] flex items-center justify-center bg-black/70 backdrop-blur-sm" transition:fade={{ duration: 150 }}>
    <div class="bg-[#1e1e2d] w-[95%] md:w-[500px] border border-gray-700 rounded-xl shadow-2xl flex flex-col max-h-[90vh]" transition:fly={{ y: 20, duration: 300 }}>
      <div class="p-5 border-b border-gray-700 flex justify-between items-center bg-[#252536] rounded-t-xl">
        <h3 class="text-xl font-bold text-white">{isEditing ? "Edit Picking Area" : "New Picking Area"}</h3>
        <button on:click={() => showModal = false} class="text-gray-400 hover:text-white"><X size={24} /></button>
      </div>

      <form on:submit|preventDefault={handleSubmit} class="p-6 overflow-y-auto custom-scrollbar space-y-5">
         
         <!-- Code -->
         <div class="space-y-1">
            <label class="text-xs text-gray-400 font-bold uppercase flex items-center gap-2"><MapPin size={12}/> Picking Area Code</label>
            <input bind:value={form.code} class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2.5 text-white focus:border-white outline-none font-bold font-mono" placeholder="e.g. A10" required />
         </div>

         <!-- Category Selector (BARU) -->
         <div class="space-y-2">
            <label class="text-xs text-gray-400 font-bold uppercase flex items-center gap-2"><Layers size={12}/> Size Category</label>
            <div class="grid grid-cols-4 gap-2">
               {#each ['S', 'M', 'L', 'XL'] as cat}
                 <button 
                    type="button" 
                    class="p-2 rounded border text-sm font-bold transition-all {form.category === cat ? 'bg-white text-black border-white' : 'bg-[#2b2b40] text-gray-400 border-gray-600 hover:border-gray-400 hover:bg-[#32324a]'}"
                    on:click={() => form.category = cat}
                 >
                    {cat}
                 </button>
               {/each}
            </div>
         </div>

         <!-- Description -->
         <div class="space-y-1">
            <label class="text-xs text-gray-400 font-bold uppercase flex items-center gap-2"><AlignLeft size={12}/> Description (Optional)</label>
            <textarea bind:value={form.description} class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2.5 text-white focus:border-white outline-none min-h-[80px]" placeholder="Area details or specific instructions..."></textarea>
         </div>
      </form>

      <div class="p-5 border-t border-gray-700 bg-[#252536] rounded-b-xl flex justify-end gap-3">
        <button on:click={() => showModal = false} class="px-6 py-2 rounded-lg border border-gray-500 text-gray-300 hover:bg-gray-700 text-sm">Cancel</button>
        <button on:click={handleSubmit} disabled={isSaving} class="px-6 py-2 rounded-lg bg-white text-black font-bold hover:bg-gray-200 text-sm flex gap-2 items-center">{isSaving ? "Saving..." : "Save Area"}</button>
      </div>
    </div>
  </div>
{/if}

<style>
  .custom-scrollbar::-webkit-scrollbar { width: 6px; }
  .custom-scrollbar::-webkit-scrollbar-track { background: #1e1e2d; }
  .custom-scrollbar::-webkit-scrollbar-thumb { background: #3e3e52; border-radius: 3px; }
</style>
