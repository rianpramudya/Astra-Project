<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "../../lib/api";
  import {
    Plus, Trash2, Search, X, Edit2, ChevronLeft, ChevronRight, Container, Save, Ruler
  } from "lucide-svelte";
  import { fly, fade } from "svelte/transition";

  // --- Types ---
  interface ContainerData {
    id?: string;
    code: string; // e.g. "40 HC"
    type: string; // e.g. "40ft"
    inner_length: number; inner_width: number; inner_height: number;
    outer_length: number; outer_width: number; outer_height: number;
    max_weight?: number;
    status: string;
  }

  // --- State ---
  let containers: ContainerData[] = [];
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
  let form: ContainerData = {
    code: "", type: "40ft",
    inner_length: 0, inner_width: 0, inner_height: 0,
    outer_length: 0, outer_width: 0, outer_height: 0,
    status: "empty"
  };

  onMount(() => {
    loadData();
    const timer = setInterval(() => (currentTime = new Date()), 1000);
    return () => clearInterval(timer);
  });

  async function loadData() {
    isLoading = true;
    try {
      const res = await api.getContainers();
      containers = res;
    } catch (e) {
      console.error("Failed to load containers:", e);
    } finally {
      isLoading = false;
    }
  }

  function resetForm() {
    form = { 
        code: "", type: "40ft",
        inner_length: 0, inner_width: 0, inner_height: 0,
        outer_length: 0, outer_width: 0, outer_height: 0,
        status: "empty"
    };
    isEditing = false;
  }

  async function handleSubmit() {
    isSaving = true;
    try {
      const payload = {
        ...form,
        inner_length: Number(form.inner_length), inner_width: Number(form.inner_width), inner_height: Number(form.inner_height),
        outer_length: Number(form.outer_length), outer_width: Number(form.outer_width), outer_height: Number(form.outer_height),
      };

      if (isEditing && form.id) {
        await api.updateContainer(form.id, payload);
      } else {
        await api.createContainer(payload);
      }
      showModal = false;
      loadData();
    } catch (e) {
      alert("Error: " + (e.message || "Server Error"));
    } finally {
      isSaving = false;
    }
  }

  function handleEdit(item: ContainerData) {
    form = { ...item };
    isEditing = true;
    showModal = true;
  }

  async function handleDelete(id: string) {
    if(!confirm("Hapus container ini?")) return;
    try { await api.deleteContainer(id); loadData(); } catch(e) { alert("Error: " + e.message); }
  }

  // --- Reactive Helpers ---
  $: filteredItems = containers.filter(c => c.code.toLowerCase().includes(searchTerm.toLowerCase()));
  $: totalPages = Math.ceil(filteredItems.length / itemsPerPage);
  $: paginatedItems = filteredItems.slice((currentPage - 1) * itemsPerPage, currentPage * itemsPerPage);
  
  $: dateString = currentTime.toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });
  $: timeString = currentTime.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" });
</script>

<div class="flex flex-col h-[calc(100vh-80px)] space-y-4 font-sans p-1">
  
  <!-- Header -->
  <div class="flex flex-col md:flex-row justify-between items-end gap-4 p-1">
    <div>
      <h1 class="text-2xl font-bold text-white tracking-wide">Master Container</h1>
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
            <Plus size={16} /> Add Container
        </button>
    </div>
  </div>

  <!-- Table Container -->
  <div class="flex-1 bg-[#1e1e2d] rounded-xl border border-gray-700 overflow-hidden flex flex-col shadow-2xl relative">
    
    <!-- Table Header (Grouped Columns) -->
    <div class="grid grid-cols-[50px_1.5fr_3fr_3fr_80px] bg-[#2b2b40] text-[11px] font-bold text-gray-400 uppercase tracking-wider border-b border-gray-600 sticky top-0 z-10">
      <div class="p-3 border-r border-gray-600/30 flex items-center justify-center">No</div>
      <div class="p-3 border-r border-gray-600/30 flex items-center">Container Type</div>
      
      <!-- Inner Group -->
      <div class="flex flex-col border-r border-gray-600/30">
         <div class="border-b border-gray-600/30 p-1 text-center bg-[#252536] text-gray-300">Inner Dimensions (m)</div>
         <div class="grid grid-cols-3 h-full divide-x divide-gray-600/30">
            <div class="p-2 text-center">Length</div><div class="p-2 text-center">Width</div><div class="p-2 text-center">Height</div>
         </div>
      </div>

      <!-- Outer Group -->
      <div class="flex flex-col border-r border-gray-600/30">
         <div class="border-b border-gray-600/30 p-1 text-center bg-[#252536] text-gray-300">Outer Dimensions (m)</div>
         <div class="grid grid-cols-3 h-full divide-x divide-gray-600/30">
            <div class="p-2 text-center">Length</div><div class="p-2 text-center">Width</div><div class="p-2 text-center">Height</div>
         </div>
      </div>

      <div class="p-3 text-center">Action</div>
    </div>

    <!-- Table Body -->
    <div class="overflow-y-auto flex-1 custom-scrollbar">
      {#if isLoading}
        <div class="flex items-center justify-center h-full text-gray-500 text-xs">Loading...</div>
      {:else if paginatedItems.length === 0}
         <div class="flex items-center justify-center h-full text-gray-600 text-sm gap-2"><Container size={32}/> No containers found</div>
      {:else}
        {#each paginatedItems as item, i (item.id)}
          <div class="grid grid-cols-[50px_1.5fr_3fr_3fr_80px] border-b border-gray-700/50 hover:bg-[#2b2b40] transition-colors text-xs text-gray-300 min-h-[44px] items-center">
            
            <div class="p-3 text-center text-gray-500 border-r border-gray-700/50">{(currentPage - 1) * itemsPerPage + i + 1}</div>
            <div class="p-3 font-bold text-white border-r border-gray-700/50">{item.code}</div>

            <!-- Inner Values -->
            <div class="grid grid-cols-3 h-full divide-x divide-gray-700/50 border-r border-gray-700/50 font-mono text-gray-400">
               <div class="flex items-center justify-center">{item.inner_length}</div>
               <div class="flex items-center justify-center">{item.inner_width}</div>
               <div class="flex items-center justify-center">{item.inner_height}</div>
            </div>

            <!-- Outer Values -->
            <div class="grid grid-cols-3 h-full divide-x divide-gray-700/50 border-r border-gray-700/50 font-mono text-white font-medium bg-[#2b2b40]/30">
               <div class="flex items-center justify-center">{item.outer_length}</div>
               <div class="flex items-center justify-center">{item.outer_width}</div>
               <div class="flex items-center justify-center">{item.outer_height}</div>
            </div>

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
        <span>Showing {paginatedItems.length} of {containers.length} entries</span>
    </div>
  </div>
</div>

<!-- Modal Form -->
{#if showModal}
  <div class="fixed inset-0 z-[100] flex items-center justify-center bg-black/70 backdrop-blur-sm" transition:fade={{ duration: 150 }}>
    <div class="bg-[#1e1e2d] w-[95%] md:w-[600px] border border-gray-700 rounded-xl shadow-2xl flex flex-col max-h-[90vh]" transition:fly={{ y: 20, duration: 300 }}>
      <div class="p-5 border-b border-gray-700 flex justify-between items-center bg-[#252536] rounded-t-xl">
        <h3 class="text-xl font-bold text-white">{isEditing ? "Edit Container" : "New Container"}</h3>
        <button on:click={() => showModal = false} class="text-gray-400 hover:text-white"><X size={24} /></button>
      </div>

      <form on:submit|preventDefault={handleSubmit} class="p-6 overflow-y-auto custom-scrollbar space-y-6">
         <div class="space-y-1">
            <label class="text-xs text-gray-400 font-bold uppercase">Container Type</label>
            <input bind:value={form.code} class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2.5 text-white focus:border-white outline-none" placeholder="e.g. 40 HC" required />
         </div>

         <!-- Inner Dimensions -->
         <div class="space-y-2">
             <h4 class="text-xs font-bold text-gray-500 uppercase border-b border-gray-700 pb-1 flex items-center gap-2"><Ruler size={12}/> Inner Dimensions (m)</h4>
             <div class="grid grid-cols-3 gap-3">
                <div><label class="text-[10px] text-gray-600 block">Length</label><input type="number" step="0.01" bind:value={form.inner_length} class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-white text-right font-mono"/></div>
                <div><label class="text-[10px] text-gray-600 block">Width</label><input type="number" step="0.01" bind:value={form.inner_width} class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-white text-right font-mono"/></div>
                <div><label class="text-[10px] text-gray-600 block">Height</label><input type="number" step="0.01" bind:value={form.inner_height} class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-white text-right font-mono"/></div>
             </div>
         </div>

         <!-- Outer Dimensions -->
         <div class="space-y-2">
             <h4 class="text-xs font-bold text-white uppercase border-b border-gray-700 pb-1 flex items-center gap-2"><Container size={12}/> Outer Dimensions (m)</h4>
             <div class="grid grid-cols-3 gap-3">
                <div><label class="text-[10px] text-gray-600 block">Length</label><input type="number" step="0.01" bind:value={form.outer_length} class="w-full bg-[#151521] border border-gray-600 rounded p-2 text-white text-right font-mono font-bold"/></div>
                <div><label class="text-[10px] text-gray-600 block">Width</label><input type="number" step="0.01" bind:value={form.outer_width} class="w-full bg-[#151521] border border-gray-600 rounded p-2 text-white text-right font-mono font-bold"/></div>
                <div><label class="text-[10px] text-gray-600 block">Height</label><input type="number" step="0.01" bind:value={form.outer_height} class="w-full bg-[#151521] border border-gray-600 rounded p-2 text-white text-right font-mono font-bold"/></div>
             </div>
         </div>
      </form>

      <div class="p-5 border-t border-gray-700 bg-[#252536] rounded-b-xl flex justify-end gap-3">
        <button on:click={() => showModal = false} class="px-6 py-2 rounded-lg border border-gray-500 text-gray-300 hover:bg-gray-700 text-sm">Cancel</button>
        <button on:click={handleSubmit} disabled={isSaving} class="px-6 py-2 rounded-lg bg-white text-black font-bold hover:bg-gray-200 text-sm flex gap-2 items-center">{isSaving ? "Saving..." : "Save Container"}</button>
      </div>
    </div>
  </div>
{/if}

<style>
  .custom-scrollbar::-webkit-scrollbar { width: 6px; }
  .custom-scrollbar::-webkit-scrollbar-track { background: #1e1e2d; }
  .custom-scrollbar::-webkit-scrollbar-thumb { background: #3e3e52; border-radius: 3px; }
</style>
