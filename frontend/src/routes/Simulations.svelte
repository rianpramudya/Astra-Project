<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "../lib/api";
  
  // Imports Icons (Hanya import icon yang tidak di-handle oleh komponen UI atau spesifik)
  import { 
    Plus, Save, FileBox, LayoutTemplate, 
    Edit2, Trash2, MapPin, Box,
    PlusCircle, Trash, Package, Search
  } from "lucide-svelte";
  
  import { slide } from 'svelte/transition';

  // --- Import UI Components Baru ---
  import PageHeader from "../components/ui/PageHeader.svelte";
  import Button from "../components/ui/Button.svelte";
  import Modal from "../components/ui/Modal.svelte";
  import Pagination from "../components/ui/Pagination.svelte";
  import SearchBar from "../components/ui/SearchBar.svelte";

  // --- State Variables ---
  let arrangements = []; 
  let masterContainers = []; 
  let masterPatterns = []; 
  let masterAssets = []; 
  
  let isLoading = false;
  let showModal = false;
  let isSubmitting = false;
  let editingId = null; 

  // --- State untuk Simulation Items ---
  let simulationItems = []; 

  // --- Search & Pagination State ---
  let searchQuery = "";
  let currentPage = 1;
  const itemsPerPage = 10;

  // --- Computed Helpers ---
  $: flatItems = arrangements.flatMap(arr => 
      (arr.items || []).map(item => ({ ...item, parentId: arr.id }))
  );

  $: filteredItems = flatItems.filter(item => {
      const query = searchQuery.toLowerCase();
      const dest = (item.destination || "").toLowerCase();
      const renban = (item.renban_no || "").toLowerCase();
      return dest.includes(query) || renban.includes(query);
  });

  // Reset pagination saat search berubah
  $: if(searchQuery !== null) { currentPage = 1; }

  $: totalPages = Math.ceil(filteredItems.length / itemsPerPage);
  $: paginatedItems = filteredItems.slice((currentPage - 1) * itemsPerPage, currentPage * itemsPerPage);

  $: totalContainers = arrangements.reduce((acc, curr) => acc + (curr.total_containers || 0), 0);
  $: totalDestinations = arrangements.reduce((acc, curr) => acc + (curr.total_destinations || 0), 0);

  // --- Form State ---
  let formData = {
    destination: "",
    renban_no: "",
    sa: "",
    container_size: "40 HC", 
    booking_no: "",
    start_time: "",
    t_t: 0,
    cumm: 0,
    container_id: "", 
    pattern_id: ""    
  };

  // --- Fetch Data ---
  async function loadData() {
    isLoading = true;
    try {
      const [resArr, resCont, resPat, resAssets] = await Promise.all([
        api.getArrangements(),
        api.getContainers(),
        api.getSegmentPatterns(),
        api.getAssets()
      ]);
      
      arrangements = resArr || [];
      masterContainers = resCont || []; 
      masterPatterns = resPat || [];
      masterAssets = resAssets || []; 

    } catch (error) {
      console.error("Failed to load data:", error);
    } finally {
      isLoading = false;
    }
  }

  onMount(() => {
    loadData();
  });

  // --- Handlers UI ---
  // Pagination handler menerima event dari component Pagination
  function handlePageChange(event) {
    currentPage = event.detail;
  }

  // --- Helper Part List ---
  function addSimulationItem() {
      simulationItems = [...simulationItems, { part_id: "", quantity: 1 }];
  }
  
  function removeSimulationItem(index) {
      simulationItems = simulationItems.filter((_, i) => i !== index);
  }

  // --- Open Modal (Create) ---
  async function openModal() {
    editingId = null; 
    formData = {
        destination: "", renban_no: "", sa: "", container_size: "40 HC", 
        booking_no: "", start_time: "", t_t: 0, cumm: 0, container_id: "", pattern_id: ""
    };
    simulationItems = []; 
    showModal = true;
    
    // Refresh Master Data (Silent refresh)
    try {
       const [resCont, resPat, resAssets] = await Promise.all([
           api.getContainers(), api.getSegmentPatterns(), api.getAssets()
       ]);
       masterContainers = resCont || [];
       masterPatterns = resPat || [];
       masterAssets = resAssets || [];
    } catch(e) {}
  }

  // --- Open Modal (Edit) ---
  async function handleEdit(item) {
      editingId = item.parentId; 
      formData = {
          destination: item.destination,
          renban_no: item.renban_no,
          sa: item.sa || "",
          container_size: item.container_size || "40 HC",
          booking_no: item.booking_no || "",
          start_time: item.start_time || "",
          t_t: item.t_t || 0,
          cumm: item.cumm || 0,
          container_id: item.container_id || "", 
          pattern_id: item.pattern_id || ""      
      };

      // Reset items for now (logic fetch existing items bisa ditambahkan nanti)
      simulationItems = []; 
      showModal = true;
  }

  // --- Handle Delete ---
  async function handleDelete(item) {
      if(!confirm(`Are you sure you want to delete plan Renban: ${item.renban_no}?`)) return;
      try {
          isLoading = true;
          await api.deleteArrangement(item.parentId);
          await loadData();
          if (paginatedItems.length === 1 && currentPage > 1) currentPage--;
      } catch (error) {
          alert("Failed to delete: " + error.message);
      } finally {
          isLoading = false;
      }
  }

  // --- Handle Submit ---
  async function handleSubmit() {
    if(!formData.destination || !formData.renban_no) {
        alert("Please fill required fields (Destination & Renban)");
        return;
    }
    
    const validSimulationItems = simulationItems.filter(i => i.part_id && i.quantity > 0);

    isSubmitting = true;
    try {
      const payload = {
        name: `Plan ${formData.renban_no}`,
        items: [ formData ] 
      };

      let targetId = editingId;

      if (editingId) {
          const res = await api.updateArrangement(editingId, payload);
          if(res && res.id) targetId = res.id;
      } else {
          const res = await api.createArrangement(payload);
          if(res && res.id) targetId = res.id;
      }

      if (validSimulationItems.length > 0 && targetId) {
          await api.runSimulationLogic(targetId, validSimulationItems);
      }

      showModal = false;
      await loadData(); 

    } catch (error) {
      alert("Error saving data: " + error.message);
      console.error(error);
    } finally {
      isSubmitting = false;
    }
  }
</script>

<div class="flex flex-col h-screen bg-[#1e2128] font-sans text-gray-300 p-6 overflow-hidden">
  
  <!-- 1. Implementasi PageHeader -->
  <PageHeader title="Simulation & Arrangement" subtitle="Manage vanning plans and simulations">
      <div slot="actions">
          <!-- 2. Implementasi Button (Primary Action) -->
          <Button 
            on:click={openModal} 
            variant="danger" 
            icon={Plus} 
            size="md"
          >
            New Vanning Plan
          </Button>
      </div>
  </PageHeader>

  <div class="grid grid-cols-12 gap-6 mb-6">
      <!-- Stats Cards -->
      <div class="col-span-3 bg-[#15181E] border border-gray-800 rounded-xl p-4 shadow-lg flex flex-col justify-center">
          <span class="text-xs text-gray-500 font-bold uppercase tracking-wider mb-1">Total Containers</span>
          <span class="text-3xl font-bold text-blue-400">{totalContainers}</span>
      </div>
      <div class="col-span-3 bg-[#15181E] border border-gray-800 rounded-xl p-4 shadow-lg flex flex-col justify-center">
          <span class="text-xs text-gray-500 font-bold uppercase tracking-wider mb-1">Total Destinations</span>
          <span class="text-3xl font-bold text-green-400">{totalDestinations}</span>
      </div>

      <!-- Search Area -->
      <div class="col-span-6 flex items-center justify-end">
         <!-- 3. Implementasi SearchBar -->
         <SearchBar 
            bind:value={searchQuery} 
            placeholder="Search by Destination or Renban..." 
         />
      </div>
  </div>

  <div class="flex-1 bg-[#15181E] rounded-xl border border-gray-800 shadow-2xl overflow-hidden flex flex-col">
     <div class="overflow-x-auto custom-scrollbar flex-1">
        <table class="w-full text-left border-collapse">
            <thead class="bg-[#1F222A] text-gray-500 text-xs uppercase tracking-wider sticky top-0 z-10 shadow-md">
                <tr>
                    <th class="p-4 font-semibold border-b border-gray-800">No</th>
                    <th class="p-4 font-semibold border-b border-gray-800">Destination</th>
                    <th class="p-4 font-semibold border-b border-gray-800">Renban</th>
                    <th class="p-4 font-semibold border-b border-gray-800">SA No</th>
                    <th class="p-4 font-semibold border-b border-gray-800">Size</th>
                    <th class="p-4 font-semibold border-b border-gray-800">Booking</th>
                    <th class="p-4 font-semibold text-center border-b border-gray-800 border-l border-gray-800 bg-[#252830]">Start</th>
                    <th class="p-4 font-semibold text-center border-b border-gray-800 bg-[#252830]">T/T</th>
                    <th class="p-4 font-semibold text-center border-b border-gray-800 border-r border-gray-800 bg-[#252830]">Cumm</th>
                    <th class="p-4 font-semibold border-b border-gray-800">Pattern</th>
                    <th class="p-4 font-semibold border-b border-gray-800">Container</th>
                    <th class="p-4 font-semibold text-center border-b border-gray-800">Action</th>
                </tr>
            </thead>

            <tbody class="divide-y divide-gray-800 text-sm">
                {#if isLoading}
                    <tr><td colspan="12" class="p-8 text-center text-gray-500 animate-pulse">Loading data...</td></tr>
                {:else if filteredItems.length === 0}
                    <tr><td colspan="12" class="p-8 text-center text-gray-500">No data found matching "{searchQuery}".</td></tr>
                {:else}
                    {#each paginatedItems as item, index}
                        <tr class="hover:bg-gray-800/40 transition-colors group">
                            <td class="p-4 text-gray-500 font-mono">{(currentPage - 1) * itemsPerPage + index + 1}</td>
                            <td class="p-4"><div class="flex items-center gap-2 text-gray-200 font-bold"><MapPin size={14} class="text-red-500" />{item.destination}</div></td>
                            <td class="p-4"><span class="px-2.5 py-1 rounded bg-blue-500/10 border border-blue-500/20 text-blue-400 text-xs font-mono font-bold">{item.renban_no}</span></td>
                            <td class="p-4 text-gray-400">{item.sa || '-'}</td>
                            <td class="p-4 text-gray-400">{item.container_size || '-'}</td>
                            <td class="p-4 text-gray-300 font-mono">{item.booking_no || '-'}</td>
                            <td class="p-4 text-center font-mono text-gray-400 bg-gray-900/20 border-l border-gray-800/50">{item.start_time || '-'}</td>
                            <td class="p-4 text-center text-gray-300 bg-gray-900/20">{item.t_t}</td>
                            <td class="p-4 text-center font-bold text-white bg-gray-900/20 border-r border-gray-800/50">{item.cumm}</td>
                            <td class="p-4">
                                {#if item.pattern_name}
                                    <span class="px-2 py-1 rounded bg-yellow-500/10 border border-yellow-500/20 text-yellow-500 text-xs font-medium flex items-center gap-1 w-fit"><Box size={12}/> {item.pattern_name}</span>
                                {:else} - {/if}
                            </td>
                            <td class="p-4 text-gray-400 font-mono text-xs">{item.container_code || '-'}</td>
                            <td class="p-4 text-center">
                                <div class="flex items-center justify-center gap-2 opacity-100 group-hover:opacity-100 transition-opacity">
                                    <!-- 4. Implementasi Button untuk Edit & Delete (size small) -->
                                    <Button 
                                      icon={Edit2} 
                                      size="sm" 
                                      variant="secondary" 
                                      on:click={() => handleEdit(item)}
                                    />
                                    <Button 
                                      icon={Trash2} 
                                      size="sm" 
                                      variant="danger" 
                                      on:click={() => handleDelete(item)}
                                    />
                                </div>
                            </td>
                        </tr>
                    {/each}
                {/if}
            </tbody>
        </table>
     </div>

     <!-- 5. Implementasi Pagination -->
     <Pagination 
        {currentPage}
        {totalPages}
        totalItems={filteredItems.length}
        {itemsPerPage}
        on:change={handlePageChange}
     />
  </div>
</div>

<!-- 6. Implementasi Modal -->
{#if showModal}
  <Modal 
    title={editingId ? "Edit Vanning Plan" : "Create New Plan"} 
    width="700px" 
    isLoading={isSubmitting} 
    saveLabel={editingId ? "Update" : "Save"}
    on:close={() => showModal = false}
    on:save={handleSubmit}
  >
      <!-- Konten Form di dalam Slot Modal -->
      <div class="grid grid-cols-2 gap-5">
          <div>
              <label class="block text-xs font-bold text-gray-400 mb-2 uppercase">Destination <span class="text-red-500">*</span></label>
              <input bind:value={formData.destination} type="text" placeholder="e.g. TPCAP" class="w-full bg-[#15181E] border border-gray-700 rounded-lg px-3 py-2.5 text-sm text-white focus:border-blue-500 outline-none transition-colors"/>
          </div>
          <div>
              <label class="block text-xs font-bold text-gray-400 mb-2 uppercase">Renban No <span class="text-red-500">*</span></label>
              <input bind:value={formData.renban_no} type="text" placeholder="e.g. SPD1" class="w-full bg-[#15181E] border border-gray-700 rounded-lg px-3 py-2.5 text-sm text-white focus:border-blue-500 outline-none transition-colors"/>
          </div>
      </div>

      <div class="grid grid-cols-2 gap-5">
          <div>
              <label class="block text-xs font-bold text-gray-400 mb-2 uppercase">SA No</label>
              <input bind:value={formData.sa} type="text" class="w-full bg-[#15181E] border border-gray-700 rounded-lg px-3 py-2.5 text-sm text-white focus:border-blue-500 outline-none"/>
          </div>
          <div>
              <label class="block text-xs font-bold text-gray-400 mb-2 uppercase">Booking No</label>
              <input bind:value={formData.booking_no} type="text" class="w-full bg-[#15181E] border border-gray-700 rounded-lg px-3 py-2.5 text-sm text-white focus:border-blue-500 outline-none"/>
          </div>
      </div>

      <div class="p-4 bg-[#15181E] border border-gray-800 rounded-xl space-y-4">
            <div>
              <label class="block text-xs font-bold text-blue-400 mb-2 uppercase flex items-center gap-2">
                  <FileBox size={14}/> Container Assignment
              </label>
              <select bind:value={formData.container_id} class="w-full bg-[#1e2128] border border-gray-700 rounded-lg px-3 py-2.5 text-sm text-white focus:border-blue-500 outline-none">
                  <option value="">-- No Container --</option>
                  {#each masterContainers as mc}
                      <option value={mc.id}>{mc.code} ({mc.type})</option>
                  {/each}
              </select>
          </div>
          <div>
              <label class="block text-xs font-bold text-yellow-500 mb-2 uppercase flex items-center gap-2">
                    <LayoutTemplate size={14}/> Loading Pattern
              </label>
              <select bind:value={formData.pattern_id} class="w-full bg-[#1e2128] border border-gray-700 rounded-lg px-3 py-2.5 text-sm text-white focus:border-yellow-500 outline-none">
                  <option value="">-- Select Pattern --</option>
                  {#each masterPatterns as mp}
                      <option value={mp.id}>{mp.name}</option>
                  {/each}
              </select>
          </div>
      </div>

      <div class="grid grid-cols-3 gap-4">
            <div>
              <label class="block text-xs font-bold text-gray-400 mb-2 uppercase">Start Time</label>
              <input bind:value={formData.start_time} type="time" class="w-full bg-[#15181E] border border-gray-700 rounded-lg px-3 py-2.5 text-sm text-white focus:border-blue-500 outline-none"/>
            </div>
            <div>
              <label class="block text-xs font-bold text-gray-400 mb-2 uppercase">T/T</label>
              <input bind:value={formData.t_t} type="number" class="w-full bg-[#15181E] border border-gray-700 rounded-lg px-3 py-2.5 text-sm text-white focus:border-blue-500 outline-none"/>
            </div>
            <div>
              <label class="block text-xs font-bold text-gray-400 mb-2 uppercase">Cumm</label>
              <input bind:value={formData.cumm} type="number" class="w-full bg-[#15181E] border border-gray-700 rounded-lg px-3 py-2.5 text-sm text-white focus:border-blue-500 outline-none"/>
            </div>
      </div>

      <div class="border-t border-gray-700 my-2"></div>

      <div>
          <div class="flex justify-between items-center mb-3">
              <label class="text-sm font-bold text-white flex items-center gap-2">
                  <Package size={16} class="text-green-500"/> Simulation Items (Parts)
              </label>
              <!-- Tombol kecil custom atau bisa pakai Button size="sm" juga -->
              <Button on:click={addSimulationItem} size="sm" variant="secondary" icon={PlusCircle}>
                 Add Part
              </Button>
          </div>

          <div class="space-y-3">
              {#if simulationItems.length === 0}
                  <div class="p-6 text-center border border-dashed border-gray-700 rounded-lg text-gray-500 text-xs bg-[#15181E]/50">
                      No parts added yet. Click "Add Part" to define content.
                  </div>
              {:else}
                  {#each simulationItems as simItem, i}
                      <div class="flex gap-2 items-center bg-[#15181E] p-2 rounded border border-gray-700" transition:slide>
                          <span class="text-xs text-gray-500 font-mono w-6 text-center">{i+1}.</span>
                          
                          <select bind:value={simItem.part_id} class="flex-1 bg-[#1e2128] border border-gray-600 rounded p-2 text-sm text-white outline-none focus:border-green-500">
                              <option value="">-- Select Part --</option>
                              {#each masterAssets as asset}
                                  <option value={asset.id}>{asset.sku} - {asset.name}</option>
                              {/each}
                          </select>

                          <div class="flex items-center gap-1">
                              <span class="text-[10px] text-gray-500">QTY</span>
                              <input type="number" bind:value={simItem.quantity} min="1" class="w-20 bg-[#1e2128] border border-gray-600 rounded p-2 text-sm text-white outline-none focus:border-green-500 text-center"/>
                          </div>

                          <button on:click={() => removeSimulationItem(i)} class="text-red-400 hover:text-red-300 p-2 hover:bg-red-500/10 rounded">
                              <Trash size={16}/>
                          </button>
                      </div>
                  {/each}
              {/if}
          </div>
      </div>
  </Modal>
{/if}

<style>
  .custom-scrollbar::-webkit-scrollbar { width: 8px; height: 8px; }
  .custom-scrollbar::-webkit-scrollbar-track { background: #15181E; }
  .custom-scrollbar::-webkit-scrollbar-thumb { background: #2b303b; border-radius: 4px; }
  .custom-scrollbar::-webkit-scrollbar-thumb:hover { background: #3e4452; }
</style>
