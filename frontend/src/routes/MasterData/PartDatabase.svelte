<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "../../lib/api";
  import {
    Plus, Trash2, Box, Edit3, Ruler, Weight, Settings, Layers
  } from "lucide-svelte";
  import { fly } from "svelte/transition";

  // --- UI Components ---
  import Button from "../../components/ui/Button.svelte";
  import Modal from "../../components/ui/Modal.svelte";
  import PageHeader from "../../components/ui/PageHeader.svelte";
  import Pagination from "../../components/ui/Pagination.svelte";
  import SearchBar from "../../components/ui/SearchBar.svelte";

  // --- State Variables ---
  let assets: any[] = [];
  let isLoading = false;
  let isSaving = false;
  let showModal = false;
  let isEditing = false;
  let searchTerm = "";

  // Pagination
  let currentPage = 1;
  let itemsPerPage = 10;
  
  // --- Form State ---
  function createEmptyForm() {
    return {
      id: null,
      asset_tag: "",
      name: "",
      sku: "",
      weight: 0,
      length: 0,
      width: 0,
      height: 0,
      description: "",
      metadata: {
        commodity: "Plastic",
        packing_line: "Small",
        p1: false, p2: false, p3: false, p4: false, p5: false,
        mu: 1, u: 2, two_ul: ""
      },
    };
  }

  let form = createEmptyForm();

  onMount(() => {
    loadData();
  });

  async function loadData() {
    isLoading = true;
    try {
      const res = await api.getAssets();
      assets = res || [];
      const totalPages = Math.ceil(assets.length / itemsPerPage);
      if (currentPage > totalPages && totalPages > 0) currentPage = totalPages;
      if (currentPage < 1 && totalPages > 0) currentPage = 1;
    } catch (e) {
      console.error("Failed to load assets:", e);
    } finally {
      isLoading = false;
    }
  }

  function resetForm() {
    form = createEmptyForm();
    isEditing = false;
  }

  async function handleSubmit() {
    // --- 1. IMPROVEMENT: VALIDASI MANUAL ---
    // Mencegah pengiriman data jika field wajib kosong
    if (!form.asset_tag || form.asset_tag.trim() === "") {
        alert("Part Number (Asset Tag) wajib diisi!");
        return;
    }
    if (!form.name || form.name.trim() === "") {
        alert("Part Name wajib diisi!");
        return;
    }

    isSaving = true;
    try {
      const payload = {
        asset_tag: form.asset_tag,
        name: form.name,
        sku: form.sku || form.asset_tag,
        // Pastikan konversi angka aman (handle null/string kosong)
        weight: form.weight ? Number(form.weight) : 0,
        length: form.length ? Number(form.length) : 0,
        width: form.width ? Number(form.width) : 0,
        height: form.height ? Number(form.height) : 0,
        description: form.description || "",
        meta_data: form.metadata
      };

      console.log("Submitting Payload:", payload); // Debugging

      if (isEditing && form.id) {
        await api.updateAsset(form.id, payload);
      } else {
        await api.createAsset(payload);
      }

      showModal = false;
      resetForm();
      await loadData(); // Await agar data reload sempurna
    } catch (e: any) {
      console.error("Submit error:", e);
      alert("Failed to save: " + (e.message || "Server Error"));
    } finally {
      isSaving = false;
    }
  }

  function handleEdit(asset: any) {
    form = {
        id: asset.id,
        asset_tag: asset.asset_tag,
        name: asset.name,
        sku: asset.sku,
        weight: asset.weight,
        length: asset.length,
        width: asset.width,
        height: asset.height,
        description: asset.description,
        metadata: {
            commodity: asset.meta_data?.commodity || "Plastic",
            packing_line: asset.meta_data?.packing_line || "Small",
            p1: asset.meta_data?.p1 || false,
            p2: asset.meta_data?.p2 || false,
            p3: asset.meta_data?.p3 || false,
            p4: asset.meta_data?.p4 || false,
            p5: asset.meta_data?.p5 || false,
            mu: asset.meta_data?.mu || 1,
            u: asset.meta_data?.u || 2,
            two_ul: asset.meta_data?.two_ul || ""
        }
    };
    isEditing = true;
    showModal = true;
  }

  async function handleDelete(id: string) {
    if (!confirm("Are you sure you want to delete this part?")) return;
    try {
      await api.deleteAsset(id);
      loadData();
    } catch (e: any) {
      alert("Failed to delete: " + e.message);
    }
  }

  function handlePageChange(e: CustomEvent) {
    currentPage = e.detail;
  }

  function handleSearchInput() {
    currentPage = 1;
  }

  // Helpers
  const toMeter = (val: number) => (val ? (val / 1000).toFixed(3) : "0.000");
  
  const getCommodityColor = (c: string) => {
    switch(c?.toLowerCase()) {
      case 'metal': return 'bg-gray-600 text-gray-100 border-gray-500';
      case 'rubber': return 'bg-yellow-900/50 text-yellow-200 border-yellow-700';
      case 'electronic': return 'bg-blue-900/50 text-blue-200 border-blue-700';
      default: return 'bg-green-900/50 text-green-200 border-green-700';
    }
  }

  // Reactive Helpers
  $: filteredAssets = assets.filter(a => 
      (a.name?.toLowerCase() || "").includes(searchTerm.toLowerCase()) ||
      (a.asset_tag?.toLowerCase() || "").includes(searchTerm.toLowerCase())
  );

  $: paginatedAssets = filteredAssets.slice((currentPage - 1) * itemsPerPage, currentPage * itemsPerPage);
  $: totalPages = Math.ceil(filteredAssets.length / itemsPerPage);
</script>

<div class="flex flex-col h-[calc(100vh-80px)] space-y-4 font-sans p-2">
  
  <PageHeader title="Master Part" subtitle="Database Inventory">
    <div slot="actions" class="flex gap-3">
        <SearchBar 
            bind:value={searchTerm} 
            placeholder="Search Part No / Name..." 
            on:input={handleSearchInput}
        />
        <Button 
            on:click={() => { resetForm(); showModal = true; }} 
            variant="danger" 
            icon={Plus}
        >
            Add Part
        </Button>
    </div>
  </PageHeader>

  <div class="flex-1 bg-[#151521] rounded-xl border border-gray-800 overflow-hidden flex flex-col shadow-2xl relative">
    
    <div class="grid grid-cols-[40px_1.5fr_2.5fr_1.5fr_0.8fr_0.8fr_0.8fr_repeat(5,40px)_1.5fr_80px] bg-[#1e1e2d] text-[10px] font-bold text-gray-400 uppercase tracking-wider border-b border-gray-700 sticky top-0 z-10">
      <div class="p-3 text-center border-r border-gray-800">No</div>
      <div class="p-3 border-r border-gray-800">Part Number</div>
      <div class="p-3 border-r border-gray-800">Part Name</div>
      <div class="p-3 border-r border-gray-800">L(m) x W(m) x H(m)</div>
      <div class="p-3 text-center border-r border-gray-800">Weight (g)</div>
      <div class="p-3 text-center border-r border-gray-800">Commodity</div>
      <div class="p-3 text-center border-r border-gray-800">Pkg Line</div>
      <div class="p-3 text-center border-r border-gray-800 bg-[#252536]">P1</div>
      <div class="p-3 text-center border-r border-gray-800 bg-[#252536]">P2</div>
      <div class="p-3 text-center border-r border-gray-800 bg-[#252536]">P3</div>
      <div class="p-3 text-center border-r border-gray-800 bg-[#252536]">P4</div>
      <div class="p-3 text-center border-r border-gray-800 bg-[#252536]">P5</div>
      <div class="p-3 text-center border-r border-gray-800">MU / U / 2UL</div>
      <div class="p-3 text-center">Action</div>
    </div>

    <div class="overflow-y-auto flex-1 custom-scrollbar bg-[#151521]">
      {#if isLoading}
        <div class="flex flex-col items-center justify-center h-40 gap-3">
          <div class="animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-red-600"></div>
          <span class="text-xs text-gray-500">Loading master data...</span>
        </div>
      {:else if filteredAssets.length === 0}
        <div class="flex flex-col items-center justify-center h-64 text-gray-600 gap-3">
          <Box size={48} strokeWidth={1} />
          <span class="text-sm">No parts found.</span>
        </div>
      {:else}
        {#each paginatedAssets as asset, i (asset.id)}
          <div in:fly={{ y: 10, duration: 200, delay: i * 30 }}
            class="grid grid-cols-[40px_1.5fr_2.5fr_1.5fr_0.8fr_0.8fr_0.8fr_repeat(5,40px)_1.5fr_80px] border-b border-gray-800/50 hover:bg-[#1e1e2d] transition-colors text-xs text-gray-300 items-center group min-h-[48px]"
          >
            <div class="p-2 text-center text-gray-600 font-mono border-r border-gray-800/30">{(currentPage - 1) * itemsPerPage + i + 1}</div>
            <div class="p-3 font-bold text-white font-mono text-[11px] truncate border-r border-gray-800/30">{asset.asset_tag}</div>
            <div class="p-3 truncate border-r border-gray-800/30"><span class="text-gray-200 block truncate" title={asset.name}>{asset.name || '-'}</span></div>
            <div class="p-3 font-mono text-[10px] text-gray-400 truncate border-r border-gray-800/30">{toMeter(asset.length)} x {toMeter(asset.width)} x {toMeter(asset.height)}</div>
            <div class="p-3 text-center font-mono text-white text-[11px] border-r border-gray-800/30">{asset.weight}</div>
            <div class="p-3 text-center border-r border-gray-800/30"><span class={`px-2 py-0.5 rounded text-[10px] font-bold border ${getCommodityColor(asset.meta_data?.commodity)}`}>{asset.meta_data?.commodity || '-'}</span></div>
            <div class="p-3 text-center border-r border-gray-800/30"><span class="text-[10px] text-gray-400 font-medium">{asset.meta_data?.packing_line || '-'}</span></div>
            
            {#each [1,2,3,4,5] as n}
                <div class="p-2 text-center border-r border-gray-800/30 bg-[#1a1a24]">
                    {#if asset.meta_data?.[`p${n}`]} <div class="w-2 h-2 rounded-full bg-green-500 mx-auto shadow-[0_0_5px_#22c55e]"></div> {/if}
                </div>
            {/each}
            
            <div class="p-3 text-center text-[10px] text-gray-400 font-mono leading-tight border-r border-gray-800/30">
                <span class="text-white font-bold">{asset.meta_data?.mu || 0}</span> <span class="text-gray-600">x</span> <span class="text-white font-bold">{asset.meta_data?.u || 0}</span>
                <div class="text-[9px] text-blue-400 mt-0.5">{asset.meta_data?.two_ul || '-'}</div>
            </div>

            <div class="p-2 flex justify-center gap-2">
              <button on:click={() => handleEdit(asset)} class="text-gray-500 hover:text-white transition-colors" title="Edit"><Edit3 size={14} /></button>
              <button on:click={() => handleDelete(asset.id)} class="text-gray-500 hover:text-red-500 transition-colors" title="Delete"><Trash2 size={14} /></button>
            </div>
          </div>
        {/each}
      {/if}
    </div>
    
    <div class="bg-[#1e1e2d] border-t border-gray-800">
        <Pagination 
            currentPage={currentPage}
            totalPages={totalPages}
            totalItems={filteredAssets.length}
            itemsPerPage={itemsPerPage}
            on:change={handlePageChange}
        />
    </div>
  </div>
</div>

{#if showModal}
  <Modal 
    title={isEditing ? 'Edit Master Part' : 'Add New Part'}
    width="800px"
    isLoading={isSaving}
    saveLabel={isEditing ? "Update Part" : "Save Part"}
    on:close={() => {showModal = false; resetForm();}}
    on:save={handleSubmit}
  >
      <form on:submit|preventDefault={handleSubmit} class="space-y-6">
        
        <button type="submit" hidden></button>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-8">
          
          <div class="space-y-4">
              <h4 class="text-base font-semibold text-white flex items-center gap-2 border-b border-gray-700/50 pb-2"><Layers size={18} class="text-red-600" /> Core Identity</h4>
              
              <div class="space-y-1">
                  <label class="text-[10px] font-bold text-gray-400 uppercase">Part Number <span class="text-red-500">*</span></label>
                  <input 
                    bind:value={form.asset_tag} 
                    autoFocus
                    class="w-full bg-[#151521] border border-gray-600 rounded p-2.5 text-sm text-white focus:border-red-600 outline-none transition-colors placeholder-gray-600" 
                    placeholder="e.g. PN-001"
                  />
              </div>
              
              <div class="space-y-1">
                  <label class="text-[10px] font-bold text-gray-400 uppercase">Part Name <span class="text-red-500">*</span></label>
                  <input 
                    bind:value={form.name} 
                    class="w-full bg-[#151521] border border-gray-600 rounded p-2.5 text-sm text-white focus:border-red-600 outline-none transition-colors placeholder-gray-600"
                    placeholder="e.g. Bumper Rear"
                  />
              </div>

              <div class="space-y-1"><label class="text-[10px] font-bold text-gray-400 uppercase">SKU</label><input bind:value={form.sku} class="w-full bg-[#151521] border border-gray-600 rounded p-2.5 text-sm text-white focus:border-red-600 outline-none transition-colors"/></div>
          </div>

          <div class="space-y-6">
            <div class="bg-[#151521] border border-gray-700 rounded-xl p-4">
                <h4 class="text-xs font-bold text-gray-300 flex items-center gap-2 mb-3"><Ruler size={14} class="text-red-600" /> Dimensions & Weight</h4>
                <div class="grid grid-cols-3 gap-3">
                    <div><label class="text-[9px] text-gray-500 uppercase block">Length</label><input type="number" min="0" bind:value={form.length} class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-center text-white focus:border-red-600 outline-none"/></div>
                    <div><label class="text-[9px] text-gray-500 uppercase block">Width</label><input type="number" min="0" bind:value={form.width} class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-center text-white focus:border-red-600 outline-none"/></div>
                    <div><label class="text-[9px] text-gray-500 uppercase block">Height</label><input type="number" min="0" bind:value={form.height} class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-center text-white focus:border-red-600 outline-none"/></div>
                </div>
                <div class="mt-4 pt-2 border-t border-gray-700 flex justify-between items-center">
                    <span class="text-xs text-gray-400 flex items-center gap-2"><Weight size={14}/> Weight (g)</span>
                    <input type="number" min="0" bind:value={form.weight} class="w-32 bg-[#2b2b40] border border-red-600/50 rounded p-2 text-right text-white font-bold focus:border-red-600 outline-none"/>
                </div>
            </div>

            <div class="grid grid-cols-2 gap-4">
              <div><label class="text-[10px] font-bold text-gray-400 uppercase">Commodity</label><select bind:value={form.metadata.commodity} class="w-full bg-[#151521] border border-gray-600 rounded p-2.5 text-sm text-white"><option>Plastic</option><option>Metal</option><option>Rubber</option><option>Electronic</option></select></div>
              <div><label class="text-[10px] font-bold text-gray-400 uppercase">Packing Line</label><select bind:value={form.metadata.packing_line} class="w-full bg-[#151521] border border-gray-600 rounded p-2.5 text-sm text-white"><option>Small</option><option>Medium</option><option>Large</option><option>Pallet</option></select></div>
            </div>

            <div class="bg-[#151521] p-4 rounded-lg border border-gray-700/50 space-y-4">
                <h4 class="text-xs font-bold text-gray-300 flex items-center gap-2"><Settings size={14} class="text-red-600" /> Configs</h4>
                <div class="grid grid-cols-3 gap-4 border-b border-gray-700/50 pb-3">
                    <div><span class="text-xs text-gray-500 block">MU</span><input type="number" min="0" bind:value={form.metadata.mu} class="w-full bg-[#2b2b40] border border-gray-600 rounded px-2 py-1 text-white text-center"/></div>
                    <div><span class="text-xs text-gray-500 block">U</span><input type="number" min="0" bind:value={form.metadata.u} class="w-full bg-[#2b2b40] border border-gray-600 rounded px-2 py-1 text-white text-center"/></div>
                    <div><span class="text-xs text-gray-500 block">2UL</span><input type="text" bind:value={form.metadata.two_ul} class="w-full bg-[#2b2b40] border border-gray-600 rounded px-2 py-1 text-white text-center"/></div>
                </div>
                <div class="flex gap-3 pt-1">
                    {#each [1,2,3,4,5] as n}
                        <label class="flex items-center gap-2 cursor-pointer group"><input type="checkbox" bind:checked={form.metadata[`p${n}`]} class="accent-red-600"/><span class="text-sm text-gray-400 group-hover:text-white">P{n}</span></label>
                    {/each}
                </div>
            </div>
          </div>
        </div>
      </form>
  </Modal>
{/if}

<style>
  .custom-scrollbar::-webkit-scrollbar { width: 6px; height: 6px; }
  .custom-scrollbar::-webkit-scrollbar-track { background: #151521; }
  .custom-scrollbar::-webkit-scrollbar-thumb { background: #3e3e52; border-radius: 3px; }
  .custom-scrollbar::-webkit-scrollbar-thumb:hover { background: #5e5e72; }
</style>