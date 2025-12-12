<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "../lib/api";
  import { 
    Search, Plus, X, Save, FileBox, LayoutTemplate, 
    Edit2, Trash2, MapPin, Box, ChevronLeft, ChevronRight,
    PlusCircle, Trash, Package // Icon Package untuk section part
  } from "lucide-svelte";
  import { fade, scale, slide } from 'svelte/transition'; // slide untuk animasi list

  // --- State Variables ---
  let arrangements = []; 
  let masterContainers = []; 
  let masterPatterns = []; 
  let masterAssets = []; // List Master Part
  
  let isLoading = false;
  let showModal = false;
  let isSubmitting = false;
  let editingId = null; 

  // --- State untuk Simulation Items (List Part dalam Modal) ---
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

  $: if(searchQuery !== null) { /* Trigger reactive */ }

  $: totalPages = Math.ceil(filteredItems.length / itemsPerPage);
  $: paginatedItems = filteredItems.slice((currentPage - 1) * itemsPerPage, currentPage * itemsPerPage);
  $: startRecord = filteredItems.length === 0 ? 0 : (currentPage - 1) * itemsPerPage + 1;
  $: endRecord = Math.min(currentPage * itemsPerPage, filteredItems.length);

  $: totalContainers = arrangements.reduce((acc, curr) => acc + (curr.total_containers || 0), 0);
  $: totalDestinations = arrangements.reduce((acc, curr) => acc + (curr.total_destinations || 0), 0);
  $: dateString = new Date().toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });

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
  function handleSearchInput() { currentPage = 1; }
  function nextPage() { if (currentPage < totalPages) currentPage++; }
  function prevPage() { if (currentPage > 1) currentPage--; }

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
    simulationItems = []; // Reset part list
    showModal = true;
    
    // Refresh Master Data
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

      // TODO: Idealnya kita fetch existing Items dari backend jika user mau edit part
      // Untuk sekarang kita reset dulu atau biarkan kosong untuk diisi ulang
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

  // --- Handle Submit (Save Header + Run Simulation) ---
  async function handleSubmit() {
    if(!formData.destination || !formData.renban_no) {
        alert("Please fill required fields (Destination & Renban)");
        return;
    }
    
    // Validasi Part List jika user sudah mengisi
    const validSimulationItems = simulationItems.filter(i => i.part_id && i.quantity > 0);

    isSubmitting = true;
    try {
      const payload = {
        name: `Plan ${formData.renban_no}`,
        items: [ formData ] 
      };

      let targetId = editingId;

      // 1. Simpan Header (Arrangement)
      if (editingId) {
          // Update Mode
          const res = await api.updateArrangement(editingId, payload);
          // Update Arrangement API return object, ambil ID nya jika perlu
          if(res && res.id) targetId = res.id;
      } else {
          // Create Mode
          const res = await api.createArrangement(payload);
          if(res && res.id) targetId = res.id;
      }

      // 2. Jika ada part yang dipilih, jalankan logic Run Simulation ke ID tersebut
      if (validSimulationItems.length > 0 && targetId) {
          await api.runSimulationLogic(targetId, validSimulationItems);
      }

      showModal = false;
      await loadData(); 
      // alert("Plan & Simulation Items Saved Successfully!");

    } catch (error) {
      alert("Error saving data: " + error.message);
      console.error(error);
    } finally {
      isSubmitting = false;
    }
  }
</script>

<div class="flex flex-col h-screen bg-[#1e2128] font-sans text-gray-300 p-6 overflow-hidden">
  
  <div class="flex justify-between items-end mb-6 border-b border-gray-800 pb-4">
      <div>
        <h1 class="text-2xl font-bold text-white tracking-wide">Simulation & Arrangement</h1>
        <div class="flex items-center gap-2 mt-1">
            <span class="w-2 h-2 rounded-full bg-green-500"></span>
            <span class="text-sm text-gray-500 font-mono">{dateString}</span>
        </div>
      </div>
  </div>

  <div class="grid grid-cols-12 gap-6 mb-6">
      <div class="col-span-3 bg-[#15181E] border border-gray-800 rounded-xl p-4 shadow-lg flex flex-col justify-center">
          <span class="text-xs text-gray-500 font-bold uppercase tracking-wider mb-1">Total Containers</span>
          <span class="text-3xl font-bold text-blue-400">{totalContainers}</span>
      </div>
      <div class="col-span-3 bg-[#15181E] border border-gray-800 rounded-xl p-4 shadow-lg flex flex-col justify-center">
          <span class="text-xs text-gray-500 font-bold uppercase tracking-wider mb-1">Total Destinations</span>
          <span class="text-3xl font-bold text-green-400">{totalDestinations}</span>
      </div>

      <div class="col-span-6 flex items-center justify-end gap-3">
        <div class="relative group w-full max-w-md">
            <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
               <Search size={16} class="text-gray-500 group-focus-within:text-blue-500 transition-colors"/>
            </div>
            <input 
                bind:value={searchQuery}
                on:input={handleSearchInput}
                type="text" 
                placeholder="Search by Destination or Renban..." 
                class="w-full bg-[#15181E] border border-gray-700 text-sm rounded-lg pl-10 pr-4 py-3 text-gray-200 focus:border-blue-500 focus:ring-1 focus:ring-blue-500 outline-none transition-all placeholder-gray-600 shadow-sm"
            />
         </div>

         <button on:click={openModal} class="bg-red-600 hover:bg-red-500 text-white px-5 py-3 rounded-lg text-sm font-bold flex items-center gap-2 shadow-lg transition-all active:scale-95 whitespace-nowrap">
            <Plus size={16}/> New Vanning Plan
         </button>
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
                                    <button on:click={() => handleEdit(item)} class="p-2 rounded-lg bg-gray-800 text-blue-400 hover:bg-blue-600 hover:text-white transition-all shadow-sm" title="Edit Plan & Parts">
                                        <Edit2 size={16}/>
                                    </button>
                                    <button on:click={() => handleDelete(item)} class="p-2 rounded-lg bg-gray-800 text-red-400 hover:bg-red-600 hover:text-white transition-all shadow-sm" title="Delete">
                                        <Trash2 size={16}/>
                                    </button>
                                </div>
                            </td>
                        </tr>
                    {/each}
                {/if}
            </tbody>
        </table>
     </div>

     <div class="p-3 border-t border-gray-800 bg-[#1F222A] flex justify-between items-center text-xs text-gray-500">
        <div>Showing <span class="font-bold text-gray-300">{startRecord}</span> to <span class="font-bold text-gray-300">{endRecord}</span> of <span class="font-bold text-gray-300">{filteredItems.length}</span> entries</div>
        <div class="flex items-center gap-2">
            <button on:click={prevPage} disabled={currentPage === 1} class="p-1.5 rounded-lg border border-gray-700 hover:bg-gray-700 text-gray-400 hover:text-white disabled:opacity-30 disabled:cursor-not-allowed transition-all"><ChevronLeft size={16}/></button>
            <span class="bg-[#15181E] border border-gray-700 px-3 py-1.5 rounded text-gray-300 font-mono">{currentPage}</span>
            <button on:click={nextPage} disabled={currentPage >= totalPages || totalPages === 0} class="p-1.5 rounded-lg border border-gray-700 hover:bg-gray-700 text-gray-400 hover:text-white disabled:opacity-30 disabled:cursor-not-allowed transition-all"><ChevronRight size={16}/></button>
        </div>
     </div>
  </div>
</div>

{#if showModal}
<div class="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-sm" transition:fade>
    <div class="bg-[#1e2128] w-[700px] rounded-2xl border border-gray-700 shadow-2xl flex flex-col max-h-[90vh]" transition:scale>
        
        <div class="flex justify-between items-center p-5 border-b border-gray-700 bg-[#15181E]">
            <h3 class="text-lg font-bold text-white flex items-center gap-2">
                {#if editingId}
                    <div class="p-1.5 bg-blue-500/20 rounded text-blue-500"><Edit2 size={18}/></div>
                    Edit Vanning Plan
                {:else}
                    <div class="p-1.5 bg-red-500/20 rounded text-red-500"><Plus size={18}/></div>
                    Create New Plan
                {/if}
            </h3>
            <button on:click={() => showModal = false} class="text-gray-400 hover:text-white transition-colors">
                <X size={20}/>
            </button>
        </div>

        <div class="p-6 space-y-5 overflow-y-auto custom-scrollbar flex-1">
            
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
                    <button on:click={addSimulationItem} class="text-xs bg-green-600 hover:bg-green-500 text-white px-3 py-1.5 rounded flex items-center gap-1 shadow">
                        <PlusCircle size={14}/> Add Part
                    </button>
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

        </div>

        <div class="p-5 border-t border-gray-700 bg-[#15181E] flex justify-end gap-3">
            <button on:click={() => showModal = false} class="px-5 py-2.5 text-sm font-bold text-gray-400 hover:text-white transition-colors">Cancel</button>
            <button on:click={handleSubmit} disabled={isSubmitting} class="bg-blue-600 hover:bg-blue-500 px-6 py-2.5 rounded-lg text-sm font-bold text-white shadow-lg flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed">
                {#if isSubmitting} 
                    Saving... 
                {:else} 
                    <Save size={16}/> 
                    {editingId ? "Update Plan & Parts" : "Save Plan & Parts"} 
                {/if}
            </button>
        </div>
    </div>
</div>
{/if}

<style>
  .custom-scrollbar::-webkit-scrollbar { width: 8px; height: 8px; }
  .custom-scrollbar::-webkit-scrollbar-track { background: #15181E; }
  .custom-scrollbar::-webkit-scrollbar-thumb { background: #2b303b; border-radius: 4px; }
  .custom-scrollbar::-webkit-scrollbar-thumb:hover { background: #3e4452; }
</style>