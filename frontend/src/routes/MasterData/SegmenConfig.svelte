<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "../../lib/api";
  import {
    Plus, Trash2, Edit2, Grid, Save, Layout
  } from "lucide-svelte";
  import { fly } from "svelte/transition";

  // --- Import UI Components ---
  import Button from "../../components/ui/Button.svelte";
  import Modal from "../../components/ui/Modal.svelte";
  import PageHeader from "../../components/ui/PageHeader.svelte";
  import Pagination from "../../components/ui/Pagination.svelte";
  import SearchBar from "../../components/ui/SearchBar.svelte";

  // --- Types ---
  interface SegmentPattern {
    id?: string;
    name: string;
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

  // Pagination
  let currentPage = 1;
  let itemsPerPage = 10;
  
  // Form State (Default 7 empty strings)
  let form: SegmentPattern = {
    name: "",
    pattern_config: ["", "", "", "", "", "", ""], 
    description: "",
    is_active: true
  };

  // Note: PageHeader handles the clock logic.
  onMount(() => {
    loadData();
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
      // Ensure config always has 7 elements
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
    } catch (e: any) {
      alert("Failed to save pattern: " + (e.message || "Server Error"));
    } finally {
      isSaving = false;
    }
  }

  function handleEdit(pt: SegmentPattern) {
    // Clone config to ensure reactivity and length 7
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
    } catch(e: any) { 
        alert("Gagal menghapus: " + e.message); 
    }
  }

  function handlePageChange(e: CustomEvent) {
    currentPage = e.detail;
  }

  function handleSearchInput() {
    currentPage = 1;
  }

  // --- Reactive Helpers ---
  $: filteredPatterns = patterns.filter(p => 
    (p.name || "").toLowerCase().includes(searchTerm.toLowerCase()) || 
    p.pattern_config.some(c => c.toLowerCase().includes(searchTerm.toLowerCase()))
  );

  $: totalPages = Math.ceil(filteredPatterns.length / itemsPerPage);
  $: paginatedItems = filteredPatterns.slice(
    (currentPage - 1) * itemsPerPage,
    currentPage * itemsPerPage
  );
</script>

<div class="flex flex-col h-[calc(100vh-80px)] space-y-4 font-sans p-1">
  
  <PageHeader title="Master Segments" subtitle="Segment Pattern Configuration">
    <div slot="actions" class="flex gap-3">
        <SearchBar 
            bind:value={searchTerm} 
            placeholder="Search..." 
            on:input={handleSearchInput}
        />
        <Button 
            on:click={() => { resetForm(); showModal = true; }} 
            variant="primary" 
            icon={Plus}
        >
            Add Pattern
        </Button>
    </div>
  </PageHeader>

  <div class="flex-1 bg-[#1e1e2d] rounded-xl border border-gray-700 overflow-hidden flex flex-col shadow-2xl relative">
    
    <div class="grid grid-cols-[180px_repeat(7,_1fr)_80px] bg-[#2b2b40] text-[11px] font-bold text-gray-400 uppercase tracking-wider border-b border-gray-600 sticky top-0 z-10">
      <div class="p-3 border-r border-gray-600/30 flex items-center">Pattern Name</div>
      {#each Array(7) as _, i}
        <div class="p-3 border-r border-gray-600/30 text-center flex justify-center items-center gap-1">
            <Layout size={12} class="opacity-50"/> <span>Pattern {i + 1}</span>
        </div>
      {/each}
      <div class="p-3 text-center">Action</div>
    </div>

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
            
            <div class="p-3 border-r border-gray-700/50 font-bold text-white truncate pl-4" title={item.name}>
                {item.name}
            </div>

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
        totalItems={filteredPatterns.length}
        itemsPerPage={itemsPerPage}
        on:change={handlePageChange}
    />
  </div>
</div>

{#if showModal}
  <Modal 
    title={isEditing ? "Edit Segment Pattern" : "New Segment Pattern"}
    width="700px"
    isLoading={isSaving}
    saveLabel={isEditing ? "Update Pattern" : "Save Pattern"}
    on:close={() => showModal = false}
    on:save={handleSubmit}
  >
      <form class="space-y-6">
         <div class="space-y-2">
            <label class="text-xs text-gray-400 uppercase font-bold tracking-wider ml-1">Pattern Name / Identifier</label>
            <input 
                bind:value={form.name} 
                class="w-full bg-[#2b2b40] border border-gray-600 rounded-lg p-3 text-white focus:border-red-500 focus:outline-none transition-colors" 
                placeholder="e.g. Standard Loading A" 
                required 
            />
         </div>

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

         <div class="space-y-2">
            <label class="text-xs text-gray-400 uppercase font-bold ml-1">Description (Optional)</label>
            <textarea 
                bind:value={form.description} 
                class="w-full bg-[#2b2b40] border border-gray-600 rounded-lg p-3 text-white focus:border-red-500 outline-none text-sm min-h-[80px]" 
                placeholder="Add notes about this pattern..."
            ></textarea>
         </div>
      </form>
  </Modal>
{/if}

<style>
  .custom-scrollbar::-webkit-scrollbar { width: 6px; height: 6px; }
  .custom-scrollbar::-webkit-scrollbar-track { background: #1e1e2d; }
  .custom-scrollbar::-webkit-scrollbar-thumb { background: #3e3e52; border-radius: 3px; }
  .custom-scrollbar::-webkit-scrollbar-thumb:hover { background: #5e5e72; }
</style>