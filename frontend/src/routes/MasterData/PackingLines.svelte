<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "../../lib/api";
  import {
    Plus, Trash2, Edit2, Settings, Box
  } from "lucide-svelte";
  
  // --- Import UI Components ---
  import Button from "../../components/ui/Button.svelte";
  import Modal from "../../components/ui/Modal.svelte";
  import PageHeader from "../../components/ui/PageHeader.svelte";
  import Pagination from "../../components/ui/Pagination.svelte";
  import SearchBar from "../../components/ui/SearchBar.svelte";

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

  // Pagination
  let currentPage = 1;
  let itemsPerPage = 10;
  
  // Form State
  let form: PackingLineData = { code: "", name: "", category: "M", is_active: true };

  // Note: PageHeader handles the clock logic now.
  onMount(() => {
    loadData();
  });

  async function loadData() {
    isLoading = true;
    try {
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
    } catch (e: any) {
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
    try { await api.deletePackingLine(id); loadData(); } catch(e: any) { alert("Error: " + e.message); }
  }

  function handlePageChange(e: CustomEvent) {
    currentPage = e.detail;
  }

  function handleSearchInput() {
    currentPage = 1;
  }

  // --- Reactive Helpers ---
  $: filteredItems = lines.filter(l => 
    l.name.toLowerCase().includes(searchTerm.toLowerCase()) || 
    l.code.toLowerCase().includes(searchTerm.toLowerCase())
  );
  $: totalPages = Math.ceil(filteredItems.length / itemsPerPage);
  $: paginatedItems = filteredItems.slice((currentPage - 1) * itemsPerPage, currentPage * itemsPerPage);
</script>

<div class="flex flex-col h-[calc(100vh-80px)] space-y-4 font-sans p-1">
  
  <PageHeader title="Master Packing Line" subtitle="Manage Packing Lines">
    <div slot="actions" class="flex gap-3">
        <SearchBar 
            bind:value={searchTerm} 
            placeholder="Search Line..." 
            on:input={handleSearchInput}
        />
        <Button 
            on:click={() => { resetForm(); showModal = true; }} 
            variant="primary" 
            icon={Plus}
        >
            Add Line
        </Button>
    </div>
  </PageHeader>

  <div class="flex-1 bg-[#1e1e2d] rounded-xl border border-gray-700 overflow-hidden flex flex-col shadow-2xl relative">
    
    <div class="grid grid-cols-[50px_1.5fr_2fr_1fr_100px] bg-[#2b2b40] text-[11px] font-bold text-gray-400 uppercase tracking-wider border-b border-gray-600 sticky top-0 z-10">
      <div class="p-3 border-r border-gray-600/30 flex items-center justify-center">No</div>
      <div class="p-3 border-r border-gray-600/30 flex items-center">Line Code</div>
      <div class="p-3 border-r border-gray-600/30 flex items-center">Line Name</div>
      <div class="p-3 border-r border-gray-600/30 flex items-center justify-center">Category (Size)</div>
      <div class="p-3 text-center">Action</div>
    </div>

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
                <button on:click={() => item.id && handleDelete(item.id)} class="text-gray-500 hover:text-red-500 transition-colors" title="Delete">
                    <Trash2 size={14}/>
                </button>
            </div>
          </div>
        {/each}
      {/if}
    </div>

    <Pagination 
        currentPage={currentPage}
        totalPages={totalPages}
        totalItems={filteredItems.length}
        itemsPerPage={itemsPerPage}
        on:change={handlePageChange}
    />
  </div>
</div>

{#if showModal}
  <Modal 
    title={isEditing ? "Edit Packing Line" : "New Packing Line"}
    width="500px"
    isLoading={isSaving}
    saveLabel={isEditing ? "Update" : "Save Line"}
    on:close={() => showModal = false}
    on:save={handleSubmit}
  >
      <form class="space-y-6">
         <div class="space-y-1">
            <label class="text-xs text-gray-400 font-bold uppercase ml-1">Line Code</label>
            <input 
                bind:value={form.code} 
                class="w-full bg-[#2b2b40] border border-gray-600 rounded-lg p-3 text-white focus:border-white focus:outline-none transition-colors font-mono" 
                placeholder="e.g. PL-S-01" 
                required 
            />
         </div>

         <div class="space-y-1">
            <label class="text-xs text-gray-400 font-bold uppercase ml-1">Line Name</label>
            <input 
                bind:value={form.name} 
                class="w-full bg-[#2b2b40] border border-gray-600 rounded-lg p-3 text-white focus:border-white focus:outline-none transition-colors" 
                placeholder="e.g. Line 1" 
                required 
            />
         </div>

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
  </Modal>
{/if}

<style>
  .custom-scrollbar::-webkit-scrollbar { width: 6px; }
  .custom-scrollbar::-webkit-scrollbar-track { background: #1e1e2d; }
  .custom-scrollbar::-webkit-scrollbar-thumb { background: #3e3e52; border-radius: 3px; }
</style>