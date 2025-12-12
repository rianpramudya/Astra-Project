<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "../../lib/api";
  import { 
    Search, Plus, CheckCircle, Clock, X, 
    FileText, Box, RefreshCw, Zap, MapPin, Package
  } from "lucide-svelte";
  import { fly, fade } from 'svelte/transition';

  // --- Types ---
  interface PackingInstruction {
    id: string;
    instruction_code: string;
    packing_line_code?: string;
    packing_line_id?: string;
    part_number: string;
    part_name: string;
    box_type: string;
    quantity_target: number;
    quantity_packed: number;
    status: string; 
    priority: string;
    created_at: string;
  }

  // --- State ---
  let items: PackingInstruction[] = [];
  let packingLinesMaster = []; // Dropdown data
  let isLoading = false;
  let showModal = false;
  let isSubmitting = false;
  let searchTerm = "";

  // --- Form State ---
  let formData = {
    instruction_code: "",
    packing_line_id: "",
    part_number: "",
    part_name: "",
    box_type: "Standard Box",
    quantity_target: 1,
    priority: "Normal",
    status: "Pending"
  };

  // --- Computed Stats ---
  $: pendingCount = items.filter(i => i.status !== 'Completed').length;
  $: completedCount = items.filter(i => i.status === 'Completed').length;
  $: filteredItems = items.filter(i => 
      i.instruction_code.toLowerCase().includes(searchTerm.toLowerCase()) ||
      i.part_name.toLowerCase().includes(searchTerm.toLowerCase())
  );

  onMount(() => {
    loadData();
    loadMasterData();
  });

  async function loadData() {
    isLoading = true;
    try {
      const res = await api.getPackingInstructions();
      items = res || [];
    } catch (e) { console.error(e); } 
    finally { isLoading = false; }
  }

  async function loadMasterData() {
    try {
        const res = await api.getPackingLines();
        packingLinesMaster = res || [];
    } catch(e) { console.error(e); }
  }

  function openCreateModal() {
      // Auto generate code
      const randomCode = "PACK-" + Math.floor(1000 + Math.random() * 9000);
      formData = {
          instruction_code: randomCode,
          packing_line_id: "",
          part_number: "",
          part_name: "",
          box_type: "Standard Box",
          quantity_target: 5,
          priority: "Normal",
          status: "Pending"
      };
      showModal = true;
  }

  async function handleSubmit() {
      isSubmitting = true;
      try {
          await api.createPackingInstruction(formData);
          showModal = false;
          await loadData();
      } catch(e) {
          alert("Error: " + e.message);
      } finally {
          isSubmitting = false;
      }
  }

  async function updateStatus(id: string, newStatus: string) {
      try {
          await api.updatePackingStatus(id, newStatus);
          await loadData();
      } catch(e) { alert("Failed update status"); }
  }

  async function generateDummy() {
      isLoading = true;
      try { await api.generateDummyPacking(); await loadData(); } 
      catch(e) { alert(e.message); } 
      finally { isLoading = false; }
  }

  async function handleDelete(id: string) {
      if(!confirm("Delete this instruction?")) return;
      try { await api.deletePackingInstruction(id); loadData(); } catch(e) {}
  }

  function getStatusColor(status: string) {
      switch(status) {
          case 'Completed': return 'text-green-400 bg-green-400/10 border-green-400/20';
          case 'Packing': return 'text-blue-400 bg-blue-400/10 border-blue-400/20';
          default: return 'text-yellow-400 bg-yellow-400/10 border-yellow-400/20';
      }
  }
</script>

<div class="flex flex-col h-screen bg-[#1e2128] font-sans text-gray-300 p-6 overflow-hidden">

  <div class="flex justify-between items-end mb-6 border-b border-gray-800 pb-4">
      <div>
        <h1 class="text-2xl font-bold text-white tracking-wide">Packing Instructions</h1>
        <div class="flex items-center gap-2 mt-1">
            <span class="w-2 h-2 rounded-full bg-blue-500"></span>
            <span class="text-sm text-gray-500 font-mono">Packaging Work Orders</span>
        </div>
      </div>
      
      <div class="flex gap-2">
          <button on:click={generateDummy} class="p-2 bg-gray-800 hover:bg-gray-700 text-yellow-400 rounded-lg border border-gray-700 transition-colors" title="Generate Dummy Data">
            <Zap size={18} />
          </button>
          <button on:click={loadData} class="p-2 bg-gray-800 hover:bg-gray-700 text-gray-300 rounded-lg border border-gray-700 transition-colors" title="Refresh">
            <RefreshCw size={18} class={isLoading ? "animate-spin" : ""}/>
          </button>
      </div>
  </div>

  <div class="grid grid-cols-3 gap-6 mb-6">
      <div class="bg-[#15181E] border border-gray-800 rounded-xl p-4 flex items-center gap-4 shadow-lg">
          <div class="p-3 bg-purple-500/10 text-purple-400 rounded-lg"><Box size={24}/></div>
          <div>
              <span class="text-xs text-gray-500 font-bold uppercase block">Total Orders</span>
              <span class="text-2xl font-bold text-white">{items.length}</span>
          </div>
      </div>
      <div class="bg-[#15181E] border border-gray-800 rounded-xl p-4 flex items-center gap-4 shadow-lg">
          <div class="p-3 bg-yellow-500/10 text-yellow-400 rounded-lg"><Clock size={24}/></div>
          <div>
              <span class="text-xs text-gray-500 font-bold uppercase block">Active Packing</span>
              <span class="text-2xl font-bold text-white">{pendingCount}</span>
          </div>
      </div>
      <div class="bg-[#15181E] border border-gray-800 rounded-xl p-4 flex items-center gap-4 shadow-lg">
          <div class="p-3 bg-green-500/10 text-green-400 rounded-lg"><CheckCircle size={24}/></div>
          <div>
              <span class="text-xs text-gray-500 font-bold uppercase block">Completed</span>
              <span class="text-2xl font-bold text-white">{completedCount}</span>
          </div>
      </div>
  </div>

  <div class="flex justify-between items-center mb-4">
      <div class="relative group w-96">
        <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
           <Search size={16} class="text-gray-500"/>
        </div>
        <input 
            type="text" 
            bind:value={searchTerm}
            placeholder="Search Order Code or Item..." 
            class="w-full bg-[#15181E] border border-gray-700 text-sm rounded-lg pl-10 pr-4 py-2.5 text-gray-200 focus:border-blue-500 outline-none transition-all shadow-sm"
        />
      </div>

      <button on:click={openCreateModal} class="bg-blue-600 hover:bg-blue-500 text-white px-4 py-2.5 rounded-lg text-sm font-bold flex items-center gap-2 shadow-lg transition-transform active:scale-95">
          <Plus size={16}/> Create Order
      </button>
  </div>

  <div class="flex-1 bg-[#15181E] rounded-xl border border-gray-800 shadow-2xl overflow-hidden flex flex-col">
     <div class="overflow-x-auto custom-scrollbar flex-1">
        <table class="w-full text-left border-collapse">
            <thead class="bg-[#1F222A] text-gray-500 text-xs uppercase tracking-wider sticky top-0 z-10 font-bold">
                <tr>
                    <th class="p-4 border-b border-gray-800">Date</th>
                    <th class="p-4 border-b border-gray-800">Code</th>
                    <th class="p-4 border-b border-gray-800">Packing Line</th>
                    <th class="p-4 border-b border-gray-800">Item Details</th>
                    <th class="p-4 border-b border-gray-800">Box Type</th>
                    <th class="p-4 border-b border-gray-800 text-center">Qty</th>
                    <th class="p-4 border-b border-gray-800">Status</th>
                    <th class="p-4 border-b border-gray-800 text-center">Action</th>
                </tr>
            </thead>
            <tbody class="divide-y divide-gray-800 text-sm">
                {#if isLoading && items.length === 0}
                    <tr><td colspan="8" class="p-8 text-center text-gray-500 animate-pulse">Loading data...</td></tr>
                {:else if filteredItems.length === 0}
                    <tr><td colspan="8" class="p-8 text-center text-gray-500">No packing orders found.</td></tr>
                {:else}
                    {#each filteredItems as item}
                        <tr class="hover:bg-gray-800/40 transition-colors group">
                            <td class="p-4 text-gray-500 text-xs font-mono">{new Date(item.created_at).toLocaleDateString()}</td>
                            <td class="p-4 font-bold text-white font-mono text-xs">{item.instruction_code}</td>
                            <td class="p-4">
                                <span class="flex items-center gap-2 text-gray-300 text-xs">
                                    <MapPin size={12} class="text-blue-500"/>
                                    {item.packing_line_code || "Unassigned"}
                                </span>
                            </td>
                            <td class="p-4">
                                <div class="flex flex-col">
                                    <span class="text-white font-bold text-xs">{item.part_name}</span>
                                    <span class="text-gray-500 text-[10px]">{item.part_number}</span>
                                </div>
                            </td>
                            <td class="p-4">
                                <span class="flex items-center gap-1 text-gray-400 text-xs">
                                    <Package size={12}/> {item.box_type || "-"}
                                </span>
                            </td>
                            <td class="p-4 text-center">
                                <span class="text-gray-300 font-mono text-xs">{item.quantity_packed} / <span class="text-white font-bold">{item.quantity_target}</span></span>
                            </td>
                            <td class="p-4">
                                <span class={`px-2 py-1 rounded border text-[10px] font-bold uppercase ${getStatusColor(item.status)}`}>
                                    {item.status}
                                </span>
                            </td>
                            <td class="p-4 text-center">
                                {#if item.status !== 'Completed'}
                                    <button 
                                        on:click={() => updateStatus(item.id, 'Completed')}
                                        class="text-xs bg-green-600 hover:bg-green-500 text-white px-3 py-1 rounded shadow transition-colors"
                                    >
                                        Finish
                                    </button>
                                {:else}
                                    <button on:click={() => handleDelete(item.id)} class="text-gray-600 hover:text-red-500 transition-colors text-[10px]">
                                        Delete
                                    </button>
                                {/if}
                            </td>
                        </tr>
                    {/each}
                {/if}
            </tbody>
        </table>
     </div>
  </div>
</div>

{#if showModal}
<div class="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-sm" transition:fade>
    <div class="bg-[#1e1e2d] w-[500px] border border-gray-700 rounded-xl shadow-2xl flex flex-col" transition:fly={{y:20}}>
        <div class="p-5 border-b border-gray-700 bg-[#252536] rounded-t-xl flex justify-between items-center">
            <h3 class="text-lg font-bold text-white">Create Packing Order</h3>
            <button on:click={() => showModal = false} class="text-gray-400 hover:text-white"><X size={20}/></button>
        </div>
        
        <div class="p-6 space-y-4">
            <div>
                <label class="block text-xs font-bold text-gray-400 mb-1">Order Code</label>
                <input bind:value={formData.instruction_code} type="text" class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-white outline-none"/>
            </div>

            <div>
                <label class="block text-xs font-bold text-gray-400 mb-1">Packing Line (Location)</label>
                <select bind:value={formData.packing_line_id} class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-white outline-none">
                    <option value="">-- Select Line --</option>
                    {#each packingLinesMaster as line}
                        <option value={line.id}>{line.code} ({line.category})</option>
                    {/each}
                </select>
            </div>

            <div class="grid grid-cols-2 gap-4">
                <div>
                    <label class="block text-xs font-bold text-gray-400 mb-1">Item Name</label>
                    <input bind:value={formData.part_name} type="text" placeholder="e.g. Engine Kit" class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-white outline-none"/>
                </div>
                <div>
                    <label class="block text-xs font-bold text-gray-400 mb-1">Item No / SKU</label>
                    <input bind:value={formData.part_number} type="text" placeholder="e.g. ENG-001" class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-white outline-none"/>
                </div>
            </div>

            <div class="grid grid-cols-2 gap-4">
                <div>
                    <label class="block text-xs font-bold text-gray-400 mb-1">Box / Package Type</label>
                    <input bind:value={formData.box_type} type="text" placeholder="e.g. Carton A" class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-white outline-none"/>
                </div>
                <div>
                    <label class="block text-xs font-bold text-gray-400 mb-1">Quantity</label>
                    <input bind:value={formData.quantity_target} type="number" min="1" class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-white outline-none"/>
                </div>
            </div>
        </div>

        <div class="p-5 border-t border-gray-700 bg-[#252536] rounded-b-xl flex justify-end gap-3">
            <button on:click={() => showModal = false} class="px-4 py-2 text-sm text-gray-400 hover:text-white">Cancel</button>
            <button on:click={handleSubmit} disabled={isSubmitting} class="bg-blue-600 hover:bg-blue-500 px-6 py-2 rounded-lg text-sm font-bold text-white shadow-lg">
                {isSubmitting ? "Saving..." : "Create Order"}
            </button>
        </div>
    </div>
</div>
{/if}

<style>
  .custom-scrollbar::-webkit-scrollbar { width: 6px; }
  .custom-scrollbar::-webkit-scrollbar-track { background: #1e1e2d; }
  .custom-scrollbar::-webkit-scrollbar-thumb { background: #3e3e52; border-radius: 3px; }
</style>