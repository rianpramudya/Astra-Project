<script>
  import { onMount } from "svelte";
  // PASTIKAN FILE INI SUDAH MEMILIKI createAsset, updateAsset, dan deleteAsset
  import { api } from "../../lib/api";
  import {
    Plus,
    Trash2,
    Box,
    Search,
    X,
    FileSpreadsheet,
    ChevronLeft,
    ChevronRight,
    Save,
    Ruler,
    Weight,
    Settings,
    Layers,
    CheckCircle,
    Package, // Ikon baru untuk Data Fisik/Logistik
  } from "lucide-svelte";
  import { fly, fade } from "svelte/transition";
  import { cubicOut } from "svelte/easing";

  // --- State Variables ---
  let assets = [];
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
        p1: false,
        two_ul: "",
        mu: 1, 
        u: 2,  
        p2: false,
        p3: false,
        p4: false,
        p5: false,
      },
    };
  }

  let form = createEmptyForm();

  onMount(() => {
    loadData();
    const timer = setInterval(() => (currentTime = new Date()), 1000);
    return () => clearInterval(timer);
  });

  async function loadData() {
    isLoading = true;
    try {
      const res = await api.getAssets(); 
      assets = res;
      totalItems = assets.length;
      const newTotalPages = Math.ceil(assets.length / itemsPerPage);
      if (currentPage > newTotalPages && newTotalPages > 0) {
        currentPage = newTotalPages;
      } else if (currentPage < 1 && newTotalPages > 0) {
        currentPage = 1;
      }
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

  // --- HANDLER CREATE & UPDATE ---
  async function handleSubmit() {
    isSaving = true;
    try {
      const payload = {
        asset_tag: form.asset_tag,
        name: form.name,
        sku: form.sku || form.asset_tag, 
        weight: Number(form.weight) || 0,
        length: Number(form.length) || 0,
        width: Number(form.width) || 0,
        height: Number(form.height) || 0,
        description: form.description,
        meta_data: form.metadata, // PASTIKAN NAMA KEY INI 'meta_data'
      };

      if (isEditing && form.id) {
        await api.updateAsset(form.id, payload);
      } else {
        await api.createAsset(payload);
      }

      showModal = false;
      resetForm();
      loadData();
    } catch (e) {
      console.error("Gagal menyimpan/memperbarui data:", e); 
      alert("Gagal menyimpan data. Detail: " + (e.message || 'Server error'));
    } finally {
      isSaving = false;
    }
  }

  // --- HANDLER EDIT ---
  function handleEdit(asset) {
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
            two_ul: asset.meta_data?.two_ul || "",
            mu: asset.meta_data?.mu || 1,
            u: asset.meta_data?.u || 2,
            p2: asset.meta_data?.p2 || false,
            p3: asset.meta_data?.p3 || false,
            p4: asset.meta_data?.p4 || false,
            p5: asset.meta_data?.p5 || false
        }
    };
    isEditing = true;
    showModal = true;
  }

  // --- HANDLER DELETE ---
  async function handleDelete(id) {
    if (!confirm("Hapus data part ini?")) return;
    try {
      await api.deleteAsset(id);
      loadData();
    } catch (e) {
      alert("Gagal menghapus data: " + (e.message || 'Server error'));
    }
  }

  // --- Reactive Helpers ---
  const toMeter = (val) => (val ? (val / 1000).toFixed(3) : "0.000");
  
  // Fungsi untuk mendapatkan warna badge (Tetap)
  const getCommodityColor = (commodity) => {
    switch(commodity?.toLowerCase()) {
      case 'metal': return 'bg-gray-500 text-gray-100';
      case 'rubber': return 'bg-yellow-800 text-yellow-100';
      case 'electronic': return 'bg-blue-800 text-blue-100';
      default: return 'bg-green-700 text-green-100';
    }
  }

  // Filter dan Pagination (Tetap)
  $: filteredAssets = assets.filter(
    (a) =>
      (a.name?.toLowerCase() || "").includes(searchTerm.toLowerCase()) ||
      (a.asset_tag?.toLowerCase() || "").includes(searchTerm.toLowerCase()) ||
      (a.sku?.toLowerCase() || "").includes(searchTerm.toLowerCase())
  );

  $: paginatedAssets = filteredAssets.slice(
    (currentPage - 1) * itemsPerPage,
    currentPage * itemsPerPage
  );
  
  $: totalPages = Math.ceil(filteredAssets.length / itemsPerPage);
  $: {
    if (currentPage > totalPages && totalPages > 0) {
      currentPage = totalPages;
    } else if (currentPage < 1 && totalPages > 0) {
      currentPage = 1;
    }
  }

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
      <h1 class="text-2xl font-bold text-white tracking-wide">Master Part</h1>
      <p class="text-xs text-gray-400 mt-1">{dateString} - {timeString}</p>
    </div>

    <div class="flex gap-3">
      <div class="relative group">
        <div
          class="absolute inset-0 bg-toyota-red/20 blur-sm rounded-lg opacity-0 group-hover:opacity-100 transition-opacity duration-300"
        ></div>
        <div
          class="relative flex items-center bg-[#2b2b40] border border-gray-600 rounded-lg overflow-hidden w-64"
        >
          <Search size={16} class="ml-3 text-gray-400" />
          <input
            id="search_part"
            type="text"
            bind:value={searchTerm}
            placeholder="Search Part Tag/SKU..."
            class="w-full py-2 px-3 bg-transparent text-sm text-white placeholder-gray-500 focus:outline-none"
          />
        </div>
      </div>

      <button
        class="bg-[#3e3e52] hover:bg-[#4e4e64] text-white px-4 py-2 rounded-lg text-sm font-medium flex items-center gap-2 transition-colors border border-gray-600 hover:scale-[1.02]"
      >
        <FileSpreadsheet size={16} />
        <span class="hidden md:inline">Import Parts</span>
      </button>

      <button
        on:click={() => {
          resetForm();
          showModal = true;
        }}
        class="bg-toyota-red hover:bg-[#b80012] text-white px-4 py-2 rounded-lg text-sm font-bold flex items-center gap-2 shadow-lg shadow-toyota-red/30 transition-transform hover:scale-105"
      >
        <Plus size={16} /> Add Part
      </button>
    </div>
  </div>

  <div
    class="flex-1 bg-[#1e1e2d] rounded-xl border border-gray-700 overflow-hidden flex flex-col shadow-2xl relative"
  >
    <div
      class="grid grid-cols-[30px_1fr_2fr_1.5fr_0.8fr_0.8fr_0.8fr_repeat(5,30px)_1.3fr_80px] bg-[#2b2b40] text-xs font-bold text-gray-400 uppercase tracking-wider border-b border-gray-600 sticky top-0 z-10"
    >
      <div class="p-2 text-center self-center">#</div>
      <div class="p-2 self-center">Part Tag</div>
      <div class="p-2 self-center">Part Name / SKU</div>
      <div class="p-2 self-center">Dimension (m)</div>
      <div class="p-2 text-center self-center">Weight (g)</div>
      <div class="p-2 text-center self-center">Comm.</div>
      <div class="p-2 text-center self-center">P.Line</div>

      <div class="p-2 text-center self-center" title="P1 Flag">P1</div>
      <div class="p-2 text-center self-center" title="P2 Flag">P2</div>
      <div class="p-2 text-center self-center" title="P3 Flag">P3</div>
      <div class="p-2 text-center self-center" title="P4 Flag">P4</div>
      <div class="p-2 text-center self-center" title="P5 Flag">P5</div>

      <div class="p-2 text-center self-center">MU x U / 2UL</div>

      <div class="p-2 text-center self-center bg-[#252536]">Act</div>
    </div>

    <div class="overflow-y-auto flex-1 custom-scrollbar">
      {#if isLoading}
        <div
          class="flex flex-col items-center justify-center h-full text-gray-500 gap-2"
        >
          <div
            class="animate-spin rounded-full h-8 w-8 border-b-2 border-toyota-red"
          ></div>
          <span class="text-xs">Loading Data...</span>
        </div>
      {:else if filteredAssets.length === 0}
        <div
          class="flex flex-col items-center justify-center h-full text-gray-600 gap-2 opacity-50"
        >
          <Box size={48} />
          <span class="text-sm">No parts found in the database.</span>
        </div>
      {:else}
        {#each paginatedAssets as asset, i (asset.id)}
          <div
            in:fly={{ y: 10, duration: 300, delay: i * 20, easing: cubicOut }}
            class="grid grid-cols-[30px_1fr_2fr_1.5fr_0.8fr_0.8fr_0.8fr_repeat(5,30px)_1.3fr_80px] border-b border-gray-700/50 hover:bg-[#2b2b40] transition-colors text-xs text-gray-300 items-center group min-h-[40px]"
          >
            <div class="p-2 text-center text-gray-500 font-mono">
              {(currentPage - 1) * itemsPerPage + i + 1}
            </div>

            <div class="p-2 font-bold text-white font-mono text-[11px] truncate" title={asset.asset_tag}>
              {asset.asset_tag}
            </div>

            <div class="p-2 truncate">
              <span class="text-white font-medium block truncate" title={asset.name}>{asset.name || 'N/A'}</span>
              <span class="text-gray-500 block text-[9px] mt-0.5">SKU: {asset.sku || asset.asset_tag}</span>
            </div>

            <div class="p-2 font-mono text-[10px] text-gray-400 truncate" title={`${toMeter(asset.length)} x ${toMeter(asset.width)} x ${toMeter(asset.height)} m`}>
              {toMeter(asset.length)}x{toMeter(asset.width)}x{toMeter(asset.height)}
            </div>

            <div class="p-2 text-center font-mono text-gray-300 text-[11px]">
              {asset.weight}
            </div>
            
            <div class="p-2 text-center">
                <span class="px-1.5 py-0.5 rounded-full text-[9px] font-semibold {getCommodityColor(asset.meta_data?.commodity)}">
                    {asset.meta_data?.commodity?.substring(0, 4) || '-'}
                </span>
            </div>
            
            <div class="p-2 text-center">
                <span class="text-[9px] text-gray-400 font-semibold truncate" title={asset.meta_data?.packing_line}>
                    {asset.meta_data?.packing_line || '-'}
                </span>
            </div>

            <div class="p-2 text-center">
              {#if asset.meta_data?.p1}
                <CheckCircle size={10} class="text-green-500 mx-auto transition-transform hover:scale-150" />
              {:else}
                <div class="w-1 h-1 rounded-full bg-gray-700 mx-auto"></div>
              {/if}
            </div>
            
            {#each [2, 3, 4, 5] as p}
                <div class="p-2 text-center">
                     {#if asset.meta_data?.[`p${p}`]}
                        <span class="text-toyota-red font-bold transition-transform hover:scale-150">✓</span>
                    {/if}
                </div>
            {/each}
            
            <div class="p-2 text-center text-[10px] text-gray-400 font-mono leading-none">
                {asset.meta_data?.mu || 0}x{asset.meta_data?.u || 0}
                <span class="block text-[9px] text-gray-500">{asset.meta_data?.two_ul || '-'}</span>
            </div>

            <div
              class="p-2 text-center sticky right-0 bg-[#1e1e2d] group-hover:bg-[#2b2b40] h-full flex items-center justify-center shadow-[-5px_0_10px_rgba(0,0,0,0.2)]"
            >
              <button on:click={() => handleEdit(asset)} title="Edit" class="p-1.5 hover:bg-white/10 text-gray-500 hover:text-white rounded transition-colors mr-1">
                  <Settings size={14} /> 
              </button>
              
              <button
                on:click={() => handleDelete(asset.id)}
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

    <div
      class="bg-[#2b2b40] border-t border-gray-700 p-2 flex justify-between items-center text-xs text-gray-400"
    >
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
        <span>Showing {paginatedAssets.length} of {totalItems} entries</span>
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
  <div
    class="fixed inset-0 z-[100] flex items-center justify-center bg-black/70 backdrop-blur-sm"
    transition:fade={{ duration: 150 }}
  >
    <div
      class="bg-[#1e1e2d] w-[95%] md:w-[950px] border border-gray-700 rounded-xl shadow-2xl flex flex-col max-h-[90vh]"
      transition:fly={{ y: 20, duration: 300 }}
    >
      <div
        class="p-5 border-b border-gray-700 flex justify-between items-center bg-[#252536] rounded-t-xl"
      >
        <div>
          <h3 class="text-xl font-bold text-white">{isEditing ? 'Edit Part' : 'Add Part'}</h3>
          <p class="text-gray-400 text-xs">{(isEditing ? 'Update existing master data' : 'Create new master data entry')}</p>
        </div>
        <button
          on:click={() => {showModal = false; resetForm();}}
          class="text-gray-400 hover:text-white transition-colors"><X size={24} /></button
        >
      </div>

      <form on:submit|preventDefault={handleSubmit} class="p-6 overflow-y-auto custom-scrollbar">
        
        <div class="grid grid-cols-1 md:grid-cols-2 gap-8">
          
          <div class="space-y-6">
             <h4 class="text-base font-semibold text-white flex items-center gap-2 border-b border-gray-700/50 pb-2">
               <Layers size={18} class="text-toyota-red" /> Core Identity
             </h4>
             
             <div class="space-y-1">
               <label for="part_number" class="text-xs font-bold text-gray-400 uppercase ml-1 block">Part Tag / Number *</label>
               <input
                 id="part_number"
                 bind:value={form.asset_tag}
                 placeholder="e.g. AST-CON-102"
                 class="w-full p-2.5 rounded-lg bg-[#2b2b40] border border-gray-600 text-white focus:border-toyota-red focus:outline-none disabled:opacity-70 disabled:bg-gray-800/50"
                 disabled={isEditing} 
                 required
               />
             </div>
             
             <div class="space-y-1">
               <label for="part_name" class="text-xs font-bold text-gray-400 uppercase ml-1 block">Part Name</label>
               <input
                 id="part_name"
                 bind:value={form.name}
                 placeholder="Part Description"
                 class="w-full p-2.5 rounded-lg bg-[#2b2b40] border border-gray-600 text-white focus:border-toyota-red focus:outline-none"
               />
             </div>
             
             <div class="space-y-1">
               <label for="part_sku" class="text-xs font-bold text-gray-400 uppercase ml-1 block">SKU (Stock Keeping Unit)</label>
               <input
                 id="part_sku"
                 bind:value={form.sku}
                 placeholder="e.g. 534200D630 (Optional)"
                 class="w-full p-2.5 rounded-lg bg-[#2b2b40] border border-gray-600 text-white focus:border-toyota-red focus:outline-none"
               />
             </div>
             
             <div class="space-y-1 pt-2">
               <label for="part_description" class="text-xs font-bold text-gray-400 uppercase ml-1 block">Description</label>
               <textarea
                 id="part_description"
                 bind:value={form.description}
                 placeholder="Optional extended description of the part or usage."
                 rows="4"
                 class="w-full p-2.5 rounded-lg bg-[#2b2b40] border border-gray-600 text-white focus:border-toyota-red focus:outline-none resize-none"
               ></textarea> 
             </div>
          </div>

          <div class="space-y-6">
            
            <div class="bg-[#151521] p-4 rounded-lg border border-gray-700/50 space-y-4 shadow-inner">
                <h4 class="text-xs font-bold text-gray-300 flex items-center gap-2 mb-3">
                    <Ruler size={14} class="text-toyota-red" /> Physical Data (Dimensions & Weight)
                </h4>
                
                <div class="grid grid-cols-3 gap-4">
                  {#each [
                    { id: 'input_length', label: 'Length (mm)', bind: form.length },
                    { id: 'input_width', label: 'Width (mm)', bind: form.width },
                    { id: 'input_height', label: 'Height (mm)', bind: form.height }
                  ] as input}
                    <div class="space-y-1">
                      <label for={input.id} class="text-[10px] text-gray-500 block">{input.label}</label>
                      <input
                        id={input.id}
                        type="number"
                        min="0"
                        bind:value={input.bind}
                        class="w-full bg-[#2b2b40] border border-gray-600 rounded px-3 py-2 text-white text-right focus:border-toyota-red outline-none text-sm"
                      />
                    </div>
                  {/each}
                </div>
                
                <div class="space-y-1 relative pt-2 border-t border-gray-700/50">
                    <label for="input_weight" class="text-[10px] text-toyota-red font-bold flex items-center gap-1">
                        <Weight size={12} /> Weight (grams)
                    </label>
                    <input
                        id="input_weight"
                        type="number"
                        min="0"
                        bind:value={form.weight}
                        class="w-full bg-[#2b2b40] border border-toyota-red/50 rounded px-3 py-2 text-white text-right font-bold focus:border-toyota-red outline-none text-base"
                    />
                </div>
            </div>

            <div class="grid grid-cols-2 gap-4">
              <div class="space-y-1">
                <label for="meta_commodity" class="text-xs font-bold text-gray-400 uppercase ml-1 block">Commodity</label>
                <select
                  id="meta_commodity"
                  bind:value={form.metadata.commodity}
                  class="w-full p-2.5 rounded-lg bg-[#2b2b40] border border-gray-600 text-white focus:border-toyota-red outline-none"
                >
                  <option>Plastic</option>
                  <option>Metal</option>
                  <option>Rubber</option>
                  <option>Electronic</option>
                </select>
              </div>
              <div class="space-y-1">
                <label for="meta_packing_line" class="text-xs font-bold text-gray-400 uppercase ml-1 block">Packing Line</label>
                <select
                  id="meta_packing_line"
                  bind:value={form.metadata.packing_line}
                  class="w-full p-2.5 rounded-lg bg-[#2b2b40] border border-gray-600 text-white focus:border-toyota-red outline-none"
                >
                  <option>Small</option>
                  <option>Medium</option>
                  <option>Large</option>
                  <option>Pallet</option>
                </select>
              </div>
            </div>

            <div class="bg-[#151521] p-4 rounded-lg border border-gray-700/50 space-y-4 shadow-inner">
                <h4 class="text-xs font-bold text-gray-300 flex items-center gap-2">
                    <Settings size={14} class="text-toyota-red" /> Advanced Configurations
                </h4>
                
                <div class="grid grid-cols-3 gap-4 border-b border-gray-700/50 pb-3">
                    {#each [
                        { key: 'mu', label: 'MU (Qty)', placeholder: '1' },
                        { key: 'u', label: 'U (Unit)', placeholder: '2' },
                        { key: 'two_ul', label: '2UL Code', placeholder: 'A1B2' }
                    ] as item}
                        <div class="space-y-1">
                            <span class="text-xs text-gray-500 block">{item.label}</span>
                            <input
                                type={item.key === 'two_ul' ? 'text' : 'number'}
                                min="0"
                                bind:value={form.metadata[item.key]}
                                placeholder={item.placeholder}
                                class="w-full bg-[#2b2b40] border border-gray-600 rounded px-3 py-1.5 text-white text-center text-sm focus:border-toyota-red outline-none"
                            />
                        </div>
                    {/each}
                </div>

                <div class="space-y-1">
                    <h4 class="text-xs font-bold text-gray-500 pt-1">Processing Flags</h4>
                    <div class="flex flex-wrap gap-3 pt-1">
                        {#each [1, 2, 3, 4, 5] as p}
                            <label
                              class="flex items-center gap-2 bg-[#2b2b40] px-3 py-1.5 rounded-full cursor-pointer border border-gray-600 hover:border-toyota-red/50 transition-colors shadow-sm"
                            >
                              <input
                                type="checkbox"
                                bind:checked={form.metadata[`p${p}`]}
                                class="accent-toyota-red"
                              />
                              <span class="text-sm text-gray-300 font-medium">P{p}</span>
                            </label>
                        {/each}
                    </div>
                </div>
            </div>
          </div>
        </div>
      </form>

      <div
        class="p-5 border-t border-gray-700 bg-[#252536] rounded-b-xl flex justify-end gap-3"
      >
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
          <Save size={16} /> {isSaving ? (isEditing ? 'Updating...' : 'Save/Update...') : (isEditing ? 'Update Part' : 'Save New Part')}
        </button>
      </div>
    </div>
  </div>
{/if}

<style>
  /* Styling khusus Scrollbar (tetap gelap/netral) */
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