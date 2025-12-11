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
    MoreVertical,
    FileSpreadsheet,
    ChevronLeft,
    ChevronRight,
    Save,
    Ruler,
    Weight,
    Settings,
  } from "lucide-svelte";
  import { fly, fade } from "svelte/transition";
  import { cubicOut } from "svelte/easing";

  // --- State Variables ---
  let assets = [];
  let isLoading = false;
  let isSaving = false; // <<< Tambahan state untuk tombol save/loading
  let showModal = false;
  let isEditing = false; // <<< State untuk mode Edit/Create
  let searchTerm = "";
  let currentTime = new Date();

  // Pagination State
  let currentPage = 1;
  let itemsPerPage = 10;
  let totalItems = 0;

  // --- Form State & Helpers ---
  function createEmptyForm() {
    return {
      id: null, // Digunakan untuk mode Edit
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
        mu: 1, // Number default
        u: 2,  // Number default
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
      currentPage = 1; // Reset ke halaman 1 setelah load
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
    isSaving = true; // Aktifkan loading
    try {
      // Mapping payload, memastikan nilai numerik dikonversi dengan aman
      const payload = {
        asset_tag: form.asset_tag,
        name: form.name,
        sku: form.sku || form.asset_tag, 
        
        // Konversi string kosong dari input number ke 0
        weight: Number(form.weight) || 0,
        length: Number(form.length) || 0,
        width: Number(form.width) || 0,
        height: Number(form.height) || 0,
        
        description: form.description,
        
        // PASTIKAN NAMA KEY INI 'meta_data'
        meta_data: form.metadata,
      };

      if (isEditing && form.id) {
        // Logika UPDATE
        await api.updateAsset(form.id, payload);
        console.log(`Part ID ${form.id} berhasil diupdate.`);
      } else {
        // Logika CREATE
        await api.createAsset(payload);
        console.log("Part baru berhasil disimpan.");
      }

      showModal = false;
      resetForm();
      loadData();
    } catch (e) {
      console.error("Gagal menyimpan/memperbarui data:", e); 
      alert("Gagal menyimpan data. Detail: " + e.message);
    } finally {
      isSaving = false; // Nonaktifkan loading
    }
  }

  // --- HANDLER EDIT ---
  function handleEdit(asset) {
    // Mapping data dari API (snake_case) ke form Svelte (camelCase)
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
        // Mapping meta_data ke metadata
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
    isEditing = true; // Set mode Edit
    showModal = true;
  }

  // --- HANDLER DELETE ---
  async function handleDelete(id) {
    if (!confirm("Hapus data part ini?")) return;
    try {
      await api.deleteAsset(id);
      loadData();
    } catch (e) {
      alert("Gagal menghapus data: " + e.message);
    }
  }

  // --- Reactive Helpers ---
  const toMeter = (val) => (val ? (val / 1000).toFixed(3) : "0.000");

  $: filteredAssets = assets.filter(
    (a) =>
      (a.name?.toLowerCase() || "").includes(searchTerm.toLowerCase()) ||
      (a.asset_tag?.toLowerCase() || "").includes(searchTerm.toLowerCase())
  );

  $: paginatedAssets = filteredAssets.slice(
    (currentPage - 1) * itemsPerPage,
    currentPage * itemsPerPage
  );
  
  // Set total pages and prevent going to non-existent pages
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
          class="absolute inset-0 bg-toyota-red/20 blur-md rounded-lg opacity-0 group-hover:opacity-100 transition-opacity"
        ></div>
        <div
          class="relative flex items-center bg-[#2b2b40] border border-gray-600 rounded-lg overflow-hidden w-64"
        >
          <Search size={16} class="ml-3 text-gray-400" />
          <input
            id="search_part"
            type="text"
            bind:value={searchTerm}
            placeholder="Search..."
            class="w-full py-2 px-3 bg-transparent text-sm text-white placeholder-gray-500 focus:outline-none"
          />
        </div>
      </div>

      <button
        class="bg-[#3e3e52] hover:bg-[#4e4e64] text-white px-4 py-2 rounded-lg text-sm font-medium flex items-center gap-2 transition-colors border border-gray-600"
      >
        <FileSpreadsheet size={16} />
        <span class="hidden md:inline">Import Parts (CSV)</span>
      </button>

      <button
        on:click={() => {
          resetForm();
          showModal = true;
        }}
        class="bg-white hover:bg-gray-200 text-black px-4 py-2 rounded-lg text-sm font-bold flex items-center gap-2 shadow-lg shadow-white/10 transition-transform hover:scale-105"
      >
        <Plus size={16} /> Add Part
      </button>
    </div>
  </div>

  <div
    class="flex-1 bg-[#1e1e2d] rounded-xl border border-gray-700 overflow-hidden flex flex-col shadow-2xl relative"
  >
    <div
      class="grid grid-cols-[50px_1.5fr_2fr_2fr_1fr_1fr_1fr_repeat(8,40px)_80px] bg-[#2b2b40] text-xs font-bold text-gray-400 uppercase tracking-wider border-b border-gray-600 sticky top-0 z-10"
    >
      <div class="p-3 text-center self-center">No</div>
      <div class="p-3 self-center">Part Number</div>
      <div class="p-3 self-center">Part Name</div>
      <div class="p-3 self-center">L(m) x W(m) x H(m)</div>
      <div class="p-3 self-center">Weight (g)</div>
      <div class="p-3 self-center">Commodity</div>
      <div class="p-3 self-center">Packing Line</div>

      <div class="p-3 text-center self-center border-l border-gray-600/50">
        P1
      </div>
      <div class="p-3 text-center self-center">2UL</div>
      <div class="p-3 text-center self-center">MU</div>
      <div class="p-3 text-center self-center">U</div>
      <div class="p-3 text-center self-center">P3</div>
      <div class="p-3 text-center self-center">P2</div>
      <div class="p-3 text-center self-center">P4</div>
      <div class="p-3 text-center self-center">P5</div>

      <div class="p-3 text-center self-center bg-[#252536]">Act</div>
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
          <span class="text-sm">No parts found database.</span>
        </div>
      {:else}
        {#each paginatedAssets as asset, i (asset.id)}
          <div
            in:fly={{ y: 10, duration: 300, delay: i * 20, easing: cubicOut }}
            class="grid grid-cols-[50px_1.5fr_2fr_2fr_1fr_1fr_1fr_repeat(8,40px)_80px] border-b border-gray-700/50 hover:bg-[#2b2b40] transition-colors text-xs text-gray-300 items-center group min-h-[45px]"
          >
            <div class="p-2 text-center text-gray-500 font-mono">
              {(currentPage - 1) * itemsPerPage + i + 1}
            </div>

            <div class="p-2 font-bold text-white font-mono">
              {asset.asset_tag}
            </div>

            <div class="p-2 truncate" title={asset.name}>{asset.name}</div>

            <div class="p-2 font-mono text-[10px] text-gray-400">
              {toMeter(asset.length)} x {toMeter(asset.width)} x {toMeter(
                asset.height
              )}
            </div>

            <div class="p-2 font-mono">{asset.weight}</div>

            <div class="p-2">{asset.meta_data?.commodity || "-"}</div>
            <div class="p-2">{asset.meta_data?.packing_line || "-"}</div>

            <div class="p-2 text-center border-l border-gray-700/50">
              {#if asset.meta_data?.p1}<div
                  class="w-2 h-2 rounded-full bg-green-500 mx-auto"
                ></div>{/if}
            </div>
            <div class="p-2 text-center font-mono">
              {asset.meta_data?.two_ul || ""}
            </div>
            <div class="p-2 text-center font-mono">
              {asset.meta_data?.mu || ""}
            </div>
            <div class="p-2 text-center font-mono">
              {asset.meta_data?.u || ""}
            </div>

            <div class="p-2 text-center bg-gray-800/20">
              {#if asset.meta_data?.p3}✓{/if}
            </div>
            <div class="p-2 text-center">
              {#if asset.meta_data?.p2}✓{/if}
            </div>
            <div class="p-2 text-center">
              {#if asset.meta_data?.p4}✓{/if}
            </div>
            <div class="p-2 text-center">
              {#if asset.meta_data?.p5}✓{/if}
            </div>

            <div
              class="p-2 text-center sticky right-0 bg-[#1e1e2d] group-hover:bg-[#2b2b40] h-full flex items-center justify-center shadow-[-5px_0_10px_rgba(0,0,0,0.2)]"
            >
              <button on:click={() => handleEdit(asset)} class="p-1.5 hover:bg-white/10 text-gray-500 hover:text-white rounded transition-colors mr-1.5">
                  <Settings size={14} /> 
              </button>
              <button
                on:click={() => handleDelete(asset.id)}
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
          class="p-1 rounded hover:bg-white/10 disabled:opacity-30"
          disabled={currentPage === 1}
          on:click={() => currentPage--}><ChevronLeft size={16} /></button
        >
        <span
          class="bg-toyota-red text-white px-2 py-0.5 rounded text-[10px] font-bold"
          >{currentPage} / {totalPages}</span
        >
        <button
          class="p-1 rounded hover:bg-white/10 disabled:opacity-30"
          disabled={currentPage >= totalPages}
          on:click={() => currentPage++}><ChevronRight size={16} /></button
        >
      </div>
      <div class="flex items-center gap-2">
        <span>Showing {paginatedAssets.length} of {totalItems}</span>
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
      class="bg-[#1e1e2d] w-[900px] border border-gray-700 rounded-xl shadow-2xl flex flex-col max-h-[90vh]"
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
          class="text-gray-400 hover:text-white"><X size={24} /></button
        >
      </div>

      <div class="p-6 overflow-y-auto custom-scrollbar space-y-6">
        <div class="grid grid-cols-2 gap-6">
          <div class="space-y-1">
            <label
              for="part_number"
              class="text-xs font-bold text-gray-400 uppercase ml-1"
              >Part Number</label
            >
            <input
              id="part_number"
              bind:value={form.asset_tag}
              placeholder="e.g 534200D630"
              class="w-full p-2.5 rounded-lg bg-[#2b2b40] border border-gray-600 text-white focus:border-toyota-red focus:outline-none disabled:opacity-70"
              disabled={isEditing} 
            />
          </div>
          <div class="space-y-1">
            <label
              for="part_name"
              class="text-xs font-bold text-gray-400 uppercase ml-1"
              >Part Name</label
            >
            <input
              id="part_name"
              bind:value={form.name}
              placeholder="Part Description"
              class="w-full p-2.5 rounded-lg bg-[#2b2b40] border border-gray-600 text-white focus:border-toyota-red focus:outline-none"
            />
          </div>
        </div>

        <div class="bg-[#151521] p-4 rounded-lg border border-gray-700/50">
          <h4
            class="text-xs font-bold text-gray-300 mb-3 flex items-center gap-2"
          >
            <Ruler size={14} class="text-toyota-red" /> Dimensions (mm) & Weight
            (g)
          </h4>
          <div class="grid grid-cols-4 gap-4">
            <div class="space-y-1">
              <label for="input_length" class="text-[10px] text-gray-500"
                >Length (mm)</label
              >
              <input
                id="input_length"
                type="number"
                min="0"
                bind:value={form.length}
                class="w-full bg-[#2b2b40] border border-gray-600 rounded px-3 py-2 text-white text-right focus:border-toyota-red outline-none"
              />
            </div>
            <div class="space-y-1">
              <label for="input_width" class="text-[10px] text-gray-500"
                >Width (mm)</label
              >
               <input
                id="input_width"
                type="number"
                min="0"
                bind:value={form.width}
                class="w-full bg-[#2b2b40] border border-gray-600 rounded px-3 py-2 text-white text-right focus:border-toyota-red outline-none"
              />
            </div>
            <div class="space-y-1">
              <label for="input_height" class="text-[10px] text-gray-500"
                >Height (mm)</label
              >
               <input
                id="input_height"
                type="number"
                min="0"
                bind:value={form.height}
                class="w-full bg-[#2b2b40] border border-gray-600 rounded px-3 py-2 text-white text-right focus:border-toyota-red outline-none"
              />
            </div>
            <div class="space-y-1 relative">
              <label
                for="input_weight"
                class="text-[10px] text-toyota-red font-bold flex items-center gap-1"
                >Weight (g) <Weight size={12} /></label
              >
               <input
                id="input_weight"
                type="number"
                min="0"
                bind:value={form.weight}
                class="w-full bg-[#2b2b40] border border-toyota-red/50 rounded px-3 py-2 text-white text-right font-bold focus:border-toyota-red outline-none"
              />
            </div>
          </div>
        </div>

        <div class="grid grid-cols-2 gap-6">
          <div class="space-y-1">
            <label
              for="meta_commodity"
              class="text-xs font-bold text-gray-400 uppercase ml-1"
              >Commodity</label
            >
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
            <label
              for="meta_packing_line"
              class="text-xs font-bold text-gray-400 uppercase ml-1"
              >Packing Line</label
            >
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

        <div class="bg-[#151521] p-4 rounded-lg border border-gray-700/50">
          <h4 class="text-xs font-bold text-gray-300 mb-3">
            Configuration Flags
          </h4>
          <div class="flex flex-wrap gap-4">
            <label
              class="flex items-center gap-2 bg-[#2b2b40] px-3 py-2 rounded cursor-pointer border border-transparent hover:border-gray-500"
            >
              <input
                type="checkbox"
                bind:checked={form.metadata.p1}
                class="accent-toyota-red"
              />
              <span class="text-sm text-gray-300">P1</span>
            </label>

            <div class="flex items-center gap-2 bg-[#2b2b40] px-3 py-1 rounded">
              <span class="text-xs text-gray-500">2UL</span>
              <input
                type="text"
                bind:value={form.metadata.two_ul}
                class="w-12 bg-transparent border-b border-gray-500 text-center text-white focus:outline-none"
              />
            </div>
            <div class="flex items-center gap-2 bg-[#2b2b40] px-3 py-1 rounded">
              <span class="text-xs text-gray-500">MU</span>
              <input
                type="number"
                min="0"
                bind:value={form.metadata.mu}
                class="w-12 bg-transparent border-b border-gray-500 text-center text-white focus:outline-none"
              />
            </div>
            <div class="flex items-center gap-2 bg-[#2b2b40] px-3 py-1 rounded">
              <span class="text-xs text-gray-500">U</span>
              <input
                type="number"
                min="0"
                bind:value={form.metadata.u}
                class="w-12 bg-transparent border-b border-gray-500 text-center text-white focus:outline-none"
              />
            </div>

            <label
              class="flex items-center gap-2 bg-[#2b2b40] px-3 py-2 rounded cursor-pointer border border-transparent hover:border-gray-500"
            >
              <input
                type="checkbox"
                bind:checked={form.metadata.p2}
                class="accent-toyota-red"
              />
              <span class="text-sm text-gray-300">P2</span>
            </label>
            <label
              class="flex items-center gap-2 bg-[#2b2b40] px-3 py-2 rounded cursor-pointer border border-transparent hover:border-gray-500"
            >
              <input
                type="checkbox"
                bind:checked={form.metadata.p3}
                class="accent-toyota-red"
              />
              <span class="text-sm text-gray-300">P3</span>
            </label>
            <label
              class="flex items-center gap-2 bg-[#2b2b40] px-3 py-2 rounded cursor-pointer border border-transparent hover:border-gray-500"
            >
              <input
                type="checkbox"
                bind:checked={form.metadata.p4}
                class="accent-toyota-red"
              />
              <span class="text-sm text-gray-300">P4</span>
            </label>
            <label
              class="flex items-center gap-2 bg-[#2b2b40] px-3 py-2 rounded cursor-pointer border border-transparent hover:border-gray-500"
            >
              <input
                type="checkbox"
                bind:checked={form.metadata.p5}
                class="accent-toyota-red"
              />
              <span class="text-sm text-gray-300">P5</span>
            </label>
          </div>
        </div>
      </div>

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
          class="px-6 py-2 rounded-lg bg-toyota-red hover:bg-[#b80012] text-white font-bold shadow-lg flex items-center gap-2 disabled:opacity-50"
        >
          <Save size={16} /> {isSaving ? (isEditing ? 'Updating...' : 'Saving...') : (isEditing ? 'Update Part' : 'Save Part')}
        </button>
      </div>
    </div>
  </div>
{/if}

<style>
  /* Styling khusus Scrollbar */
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