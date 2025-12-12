<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "../../lib/api";
  import {
    Plus, Trash2, Box, Settings, FileSpreadsheet, Ruler
  } from "lucide-svelte";

  // --- Import UI Components ---
  import Button from "../../components/ui/Button.svelte";
  import Modal from "../../components/ui/Modal.svelte";
  import PageHeader from "../../components/ui/PageHeader.svelte";
  import Pagination from "../../components/ui/Pagination.svelte";
  import SearchBar from "../../components/ui/SearchBar.svelte";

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
    
    // Outer Dimensions (mm)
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

  // Pagination State
  let currentPage = 1;
  let itemsPerPage = 10;
  
  // --- Form State & Helpers ---
  function createEmptyForm(): BoxData {
    return {
      id: undefined,
      code: "",
      name: "",
      type: "carton",
      inner_length: 0, inner_width: 0, inner_height: 0,
      outer_length: 0, outer_width: 0, outer_height: 0, 
      max_weight: undefined,
      status: "available",
      meta_data: {},
    };
  }

  let form: BoxData = createEmptyForm();

  // Note: PageHeader handles clock, removed manual interval logic
  onMount(() => {
    loadData();
  });

  // --- API CALLS ---
  async function loadData() {
    isLoading = true;
    try {
      const res = await api.getBoxes();
      // Ensure outer fields exist (defensive coding)
      boxes = res.map((b: any) => ({
        ...b,
        outer_length: b.outer_length || 0,
        outer_width: b.outer_width || 0,
        outer_height: b.outer_height || 0
      }));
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
        outer_length: Number(form.outer_length) || 0, 
        outer_width: Number(form.outer_width) || 0,   
        outer_height: Number(form.outer_height) || 0, 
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
    } catch (e: any) {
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
    } catch (e: any) {
      alert("Gagal menghapus data Box: " + (e.message || "Server error"));
    }
  }

  function handlePageChange(e: CustomEvent) {
    currentPage = e.detail;
  }

  function handleSearchInput() {
    currentPage = 1;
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
  
  // Pagination safety check
  $: {
    if (currentPage > totalPages && totalPages > 0) currentPage = totalPages;
    else if (currentPage < 1 && totalPages > 0) currentPage = 1;
  }
</script>

<div class="flex flex-col h-[calc(100vh-80px)] p-2 space-y-4 font-sans">
  
  <PageHeader title="Master Shipping Box" subtitle="Manage Box Configurations">
    <div slot="actions" class="flex gap-3 w-full md:w-auto">
        <SearchBar 
            bind:value={searchTerm} 
            placeholder="Search..." 
            on:input={handleSearchInput}
        />
        
        <Button variant="secondary" icon={FileSpreadsheet}>
            Import CSV
        </Button>

        <Button 
            on:click={() => { resetForm(); showModal = true; }} 
            variant="primary" 
            icon={Plus}
        >
            Add Part
        </Button>
    </div>
  </PageHeader>

  <div class="flex-1 bg-[#15151a] rounded-lg border border-gray-800 overflow-hidden flex flex-col shadow-xl">
    
    <div class="grid grid-cols-[50px_1.5fr_1fr_3fr_3fr_1fr_80px] bg-[#1e1e2d] text-[11px] font-semibold text-gray-400 uppercase tracking-wider border-b border-gray-700 sticky top-0 z-10">
      <div class="p-3 border-r border-gray-700/50 flex items-center justify-center">No</div>
      <div class="p-3 border-r border-gray-700/50 flex items-center">Box Type</div>
      <div class="p-3 border-r border-gray-700/50 flex items-center">Category</div>
      
      <div class="flex flex-col border-r border-gray-700/50">
        <div class="border-b border-gray-700/50 p-1 text-center bg-[#252536] text-gray-300">Inner (cm)</div>
        <div class="grid grid-cols-3 h-full text-center divide-x divide-gray-700/50">
          <div class="p-2 flex items-center justify-center">L</div>
          <div class="p-2 flex items-center justify-center">W</div>
          <div class="p-2 flex items-center justify-center">H</div>
        </div>
      </div>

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

            <div class="grid grid-cols-3 h-full divide-x divide-gray-800 border-r border-gray-800 font-mono text-gray-400">
                <div class="flex items-center justify-center">{toCM(box.inner_length)}</div>
                <div class="flex items-center justify-center">{toCM(box.inner_width)}</div>
                <div class="flex items-center justify-center">{toCM(box.inner_height)}</div>
            </div>

            <div class="grid grid-cols-3 h-full divide-x divide-gray-800 border-r border-gray-800 font-mono text-white font-medium bg-[#1e1e2d]/30">
                <div class="flex items-center justify-center">{toCM(box.outer_length)}</div>
                <div class="flex items-center justify-center">{toCM(box.outer_width)}</div>
                <div class="flex items-center justify-center">{toCM(box.outer_height)}</div>
            </div>

            <div class="p-2 text-center font-mono text-gray-400 border-r border-gray-800">
              {calcVolume(box.outer_length, box.outer_width, box.outer_height)}
            </div>
            
            <div class="p-2 flex items-center justify-center gap-2">
              <button on:click={() => handleEdit(box)} class="text-gray-500 hover:text-white transition-colors" title="Edit"><Settings size={14}/></button>
              <button on:click={() => box.id && handleDelete(box.id)} class="text-gray-500 hover:text-red-500 transition-colors" title="Delete"><Trash2 size={14}/></button>
            </div>
          </div>
        {/each}
      {/if}
    </div>

    <div class="bg-[#1e1e2d] border-t border-gray-700">
        <Pagination 
            currentPage={currentPage}
            totalPages={totalPages}
            totalItems={filteredBoxes.length}
            itemsPerPage={itemsPerPage}
            on:change={handlePageChange}
        />
        <div class="flex justify-end px-3 pb-2 text-xs text-gray-500">
            <div class="flex items-center gap-2">
                <span>Rows:</span>
                <select bind:value={itemsPerPage} class="bg-[#121212] border border-gray-700 rounded text-white text-xs p-1 outline-none">
                    <option value={10}>10</option>
                    <option value={20}>20</option>
                    <option value={50}>50</option>
                </select>
            </div>
        </div>
    </div>
  </div>
</div>

{#if showModal}
  <Modal 
    title={isEditing ? "Edit Part" : "Add New Part"}
    width="650px"
    isLoading={isSaving}
    saveLabel={isEditing ? "Update Part" : "Save Part"}
    on:close={() => { showModal = false; resetForm(); }}
    on:save={handleSubmit}
  >
      <form class="space-y-5">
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

        <div class="grid grid-cols-2 gap-6 pt-2">
            <div class="space-y-2">
                <h4 class="text-xs font-bold text-gray-500 uppercase border-b border-gray-700 pb-1 flex items-center gap-2"><Ruler size={12}/> Inner (mm)</h4>
                <div class="grid grid-cols-3 gap-2">
                    <div><label class="text-[10px] text-gray-600 block" for="il">L</label><input type="number" id="il" bind:value={form.inner_length} class="w-full bg-[#121212] border border-gray-700 rounded p-2 text-white text-right text-xs"/></div>
                    <div><label class="text-[10px] text-gray-600 block" for="iw">W</label><input type="number" id="iw" bind:value={form.inner_width} class="w-full bg-[#121212] border border-gray-700 rounded p-2 text-white text-right text-xs"/></div>
                    <div><label class="text-[10px] text-gray-600 block" for="ih">H</label><input type="number" id="ih" bind:value={form.inner_height} class="w-full bg-[#121212] border border-gray-700 rounded p-2 text-white text-right text-xs"/></div>
                </div>
            </div>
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
  </Modal>
{/if}

<style>
  .custom-scrollbar::-webkit-scrollbar { width: 4px; }
  .custom-scrollbar::-webkit-scrollbar-track { background: #15151a; }
  .custom-scrollbar::-webkit-scrollbar-thumb { background: #333; border-radius: 2px; }
  .custom-scrollbar::-webkit-scrollbar-thumb:hover { background: #555; }
</style>