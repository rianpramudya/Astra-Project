<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "../../lib/api";
  import {
    Plus, Trash2, Edit2, MapPin, AlignLeft, Layers
  } from "lucide-svelte";

  // --- Import UI Components ---
  import Button from "../../components/ui/Button.svelte";
  import Modal from "../../components/ui/Modal.svelte";
  import PageHeader from "../../components/ui/PageHeader.svelte";
  import Pagination from "../../components/ui/Pagination.svelte";
  import SearchBar from "../../components/ui/SearchBar.svelte";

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
  
  // Pagination
  let currentPage = 1;
  let itemsPerPage = 10;
  
  // Form State (Default Category: M)
  let form: PickingLineData = { code: "", description: "", category: "M", is_active: true };

  // Note: PageHeader handles the clock logic now.
  onMount(() => {
    loadData();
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
    } catch (e: any) {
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
    try { await api.deletePickingLine(id); loadData(); } catch(e: any) { alert("Error: " + e.message); }
  }

  function handlePageChange(e: CustomEvent) {
    currentPage = e.detail;
  }

  function handleSearchInput() {
    currentPage = 1;
  }

  // --- Reactive Helpers ---
  $: filteredItems = items.filter(i => 
    i.code.toLowerCase().includes(searchTerm.toLowerCase()) || 
    (i.description || "").toLowerCase().includes(searchTerm.toLowerCase())
  );
  $: totalPages = Math.ceil(filteredItems.length / itemsPerPage);
  $: paginatedItems = filteredItems.slice((currentPage - 1) * itemsPerPage, currentPage * itemsPerPage);
</script>

<div class="flex flex-col h-[calc(100vh-80px)] space-y-4 font-sans p-1">
  
  <PageHeader title="Master Picking Instruction Area" subtitle="Manage Picking Areas">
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
            Add Picking Area
        </Button>
    </div>
  </PageHeader>

  <div class="flex-1 bg-[#1e1e2d] rounded-xl border border-gray-700 overflow-hidden flex flex-col shadow-2xl relative">
    
    <div class="grid grid-cols-[50px_1.5fr_1fr_2fr_100px] bg-[#2b2b40] text-[11px] font-bold text-gray-400 uppercase tracking-wider border-b border-gray-600 sticky top-0 z-10">
      <div class="p-3 border-r border-gray-600/30 flex items-center justify-center">No</div>
      <div class="p-3 border-r border-gray-600/30 flex items-center">Picking Code</div>
      <div class="p-3 border-r border-gray-600/30 flex items-center justify-center">Category</div>
      <div class="p-3 border-r border-gray-600/30 flex items-center">Description</div>
      <div class="p-3 text-center">Action</div>
    </div>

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

            <div class="p-3 border-r border-gray-700/50 flex justify-center">
                <span class="px-2 py-0.5 rounded bg-gray-700 border border-gray-600 text-white font-bold text-[10px] w-8 text-center">
                    {item.category || "M"}
                </span>
            </div>

            <div class="p-3 text-gray-400 border-r border-gray-700/50 truncate">{item.description || '-'}</div>

            <div class="p-2 flex items-center justify-center gap-2">
                <button on:click={() => handleEdit(item)} class="text-gray-500 hover:text-white transition-colors"><Edit2 size={14}/></button>
                <button on:click={() => item.id && handleDelete(item.id)} class="text-gray-500 hover:text-red-500 transition-colors"><Trash2 size={14}/></button>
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
    title={isEditing ? "Edit Picking Area" : "New Picking Area"}
    width="500px"
    isLoading={isSaving}
    saveLabel={isEditing ? "Update Area" : "Save Area"}
    on:close={() => showModal = false}
    on:save={handleSubmit}
  >
      <form class="space-y-5">
         <div class="space-y-1">
            <label class="text-xs text-gray-400 font-bold uppercase flex items-center gap-2"><MapPin size={12}/> Picking Area Code</label>
            <input 
                bind:value={form.code} 
                class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2.5 text-white focus:border-white outline-none font-bold font-mono transition-colors" 
                placeholder="e.g. A10" 
                required 
            />
         </div>

         <div class="space-y-2">
            <label class="text-xs text-gray-400 font-bold uppercase flex items-center gap-2"><Layers size={12}/> Size Category</label>
            <div class="grid grid-cols-4 gap-2">
               {#each ['S', 'M', 'L', 'XL'] as cat}
                 <button 
                    type="button" 
                    class="p-2 rounded border text-sm font-bold transition-all 
                    {form.category === cat 
                        ? 'bg-white text-black border-white' 
                        : 'bg-[#2b2b40] text-gray-400 border-gray-600 hover:border-gray-400 hover:bg-[#32324a]'}"
                    on:click={() => form.category = cat}
                 >
                    {cat}
                 </button>
               {/each}
            </div>
         </div>

         <div class="space-y-1">
            <label class="text-xs text-gray-400 font-bold uppercase flex items-center gap-2"><AlignLeft size={12}/> Description (Optional)</label>
            <textarea 
                bind:value={form.description} 
                class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2.5 text-white focus:border-white outline-none min-h-[80px] transition-colors" 
                placeholder="Area details or specific instructions..."
            ></textarea>
         </div>
      </form>
  </Modal>
{/if}

<style>
  .custom-scrollbar::-webkit-scrollbar { width: 6px; }
  .custom-scrollbar::-webkit-scrollbar-track { background: #1e1e2d; }
  .custom-scrollbar::-webkit-scrollbar-thumb { background: #3e3e52; border-radius: 3px; }
</style>