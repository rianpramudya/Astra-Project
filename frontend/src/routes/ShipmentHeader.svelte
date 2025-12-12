<script>
  import { onMount } from "svelte";
  import { api } from "../lib/api";
  import { 
    Search, Download, Plus, Calculator, FileSpreadsheet, Trash2, Eye, RefreshCw 
  } from "lucide-svelte";
  import { fly } from "svelte/transition";

  // --- State Variables ---
  let headers = [];
  let isLoading = false;
  let searchTerm = "";
  
  // Statistik Mockup (Akan dihitung dari data real)
  let stats = {
    destGroupCode: 0,
    destCode: 0,
    totalHeader: 0,
    totalItem: 0,
    totalPcs: 0
  };

  onMount(() => {
    loadData();
  });

  async function loadData() {
    isLoading = true;
    try {
      const res = await api.getShipmentHeaders();
      headers = res || [];
      
      // Hitung Statistik Sederhana dari Data yang masuk
      stats.totalHeader = headers.length;
      // Asumsi data total_items & total_pcs ada di database (sesuai model)
      stats.totalItem = headers.reduce((acc, curr) => acc + (curr.total_items || 0), 0);
      stats.totalPcs = headers.reduce((acc, curr) => acc + (curr.total_pcs || 0), 0);
      
      // Hitung jumlah unik destination (Logic sederhana)
      const uniqueDest = new Set(headers.map(h => h.destination));
      stats.destCode = uniqueDest.size;

    } catch (e) {
      console.error("Failed to load headers:", e);
    } finally {
      isLoading = false;
    }
  }

  // Format Tanggal (DD-MM-YYYY)
  function formatDate(dateString) {
    if (!dateString) return "-";
    const d = new Date(dateString);
    return d.toLocaleDateString("en-GB", { day: '2-digit', month: '2-digit', year: 'numeric' });
  }

  // Filter Data Tabel
  $: filteredHeaders = headers.filter(h => 
    h.header_id.toLowerCase().includes(searchTerm.toLowerCase()) || 
    h.destination.toLowerCase().includes(searchTerm.toLowerCase())
  );
</script>

<div class="flex flex-col h-[calc(100vh-80px)] font-sans space-y-6 p-2">
  
  <div class="flex justify-between items-center">
    <div>
        <h1 class="text-2xl font-bold text-white tracking-wide">Header</h1>
        <p class="text-xs text-gray-500 mt-1">Manage Shipment Manifests</p>
    </div>
    <button on:click={loadData} class="p-2 bg-[#2b2b40] rounded hover:bg-[#3e3e52] text-gray-400 hover:text-white transition-colors">
        <RefreshCw size={16} class={isLoading ? 'animate-spin' : ''}/>
    </button>
  </div>

  <div class="grid grid-cols-2 md:grid-cols-5 gap-4">
      <div class="bg-[#1e1e2d] border border-gray-700/50 rounded-lg p-4 flex flex-col gap-1 shadow-md">
          <span class="text-[10px] text-gray-400 uppercase tracking-wider font-bold">Destination Group Code</span>
          <span class="text-2xl font-bold text-white">{stats.destGroupCode}</span>
      </div>
      <div class="bg-[#1e1e2d] border border-gray-700/50 rounded-lg p-4 flex flex-col gap-1 shadow-md">
          <span class="text-[10px] text-gray-400 uppercase tracking-wider font-bold">Destination Code</span>
          <span class="text-2xl font-bold text-white">{stats.destCode}</span>
      </div>
      <div class="bg-[#1e1e2d] border border-gray-700/50 rounded-lg p-4 flex flex-col gap-1 shadow-md">
          <span class="text-[10px] text-gray-400 uppercase tracking-wider font-bold">Total Header</span>
          <span class="text-2xl font-bold text-white">{stats.totalHeader}</span>
      </div>
      <div class="bg-[#1e1e2d] border border-gray-700/50 rounded-lg p-4 flex flex-col gap-1 shadow-md">
          <span class="text-[10px] text-gray-400 uppercase tracking-wider font-bold">Total Item</span>
          <span class="text-2xl font-bold text-white">{stats.totalItem}</span>
      </div>
      <div class="bg-[#1e1e2d] border border-gray-700/50 rounded-lg p-4 flex flex-col gap-1 shadow-md">
          <span class="text-[10px] text-gray-400 uppercase tracking-wider font-bold">Total PCS</span>
          <span class="text-2xl font-bold text-white">{stats.totalPcs}</span>
      </div>
  </div>

  <div class="flex flex-col md:flex-row justify-between items-center gap-4 bg-[#15151a] p-2 rounded-xl border border-gray-800">
      
      <div class="flex gap-3 flex-1 w-full md:w-auto">
          <div class="relative group w-64">
             <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                <Search size={16} class="text-gray-500"/>
             </div>
             <input 
                type="text" 
                bind:value={searchTerm} 
                placeholder="Search..." 
                class="w-full bg-[#1e1e2d] border border-gray-700 text-sm rounded-lg pl-9 pr-3 py-2.5 text-gray-300 focus:border-white outline-none placeholder-gray-600 shadow-sm transition-colors"
             />
          </div>
          
          <select class="bg-[#1e1e2d] border border-gray-700 text-gray-300 text-sm rounded-lg px-4 py-2.5 outline-none focus:border-white cursor-pointer">
              <option>All Destination</option>
              <option>Port of Manila</option>
              <option>Toyota Thailand</option>
          </select>
      </div>

      <div class="flex gap-2 w-full md:w-auto overflow-x-auto">
          <button class="bg-[#2b2b40] hover:bg-[#3e3e52] text-gray-300 px-4 py-2.5 rounded-lg text-xs font-bold border border-gray-600 transition-all whitespace-nowrap">
              View Rejected Part
          </button>
          
          <button class="bg-[#2b2b40] hover:bg-[#3e3e52] text-gray-300 px-4 py-2.5 rounded-lg text-xs font-bold border border-gray-600 transition-all flex items-center gap-2 whitespace-nowrap">
              Upload Header <FileSpreadsheet size={14}/>
          </button>

          <button class="bg-[#2b2b40] hover:bg-[#3e3e52] text-gray-300 px-4 py-2.5 rounded-lg text-xs font-bold border border-gray-600 transition-all flex items-center gap-2 whitespace-nowrap">
              Download <Download size={14}/>
          </button>

          <button class="bg-white hover:bg-gray-200 text-black px-5 py-2.5 rounded-lg text-xs font-bold shadow-lg transition-transform hover:scale-105 whitespace-nowrap">
              Calculate
          </button>
      </div>
  </div>

  <div class="flex-1 bg-[#1e1e2d] rounded-xl border border-gray-700 overflow-hidden flex flex-col shadow-2xl relative">
     
     <div class="grid grid-cols-[50px_1.5fr_2fr_1.5fr_1fr_1.5fr] bg-[#2b2b40] text-[11px] font-bold text-white uppercase tracking-wider border-b border-gray-600 sticky top-0 z-10">
        <div class="p-4 border-r border-gray-600/50 text-center">No</div>
        <div class="p-4 border-r border-gray-600/50">Headers ID</div>
        <div class="p-4 border-r border-gray-600/50">Destination</div>
        <div class="p-4 border-r border-gray-600/50">Lead Time</div>
        <div class="p-4 border-r border-gray-600/50">Volume</div>
        <div class="p-4">Shipping Box (Suggestion)</div>
     </div>

     <div class="overflow-y-auto flex-1 custom-scrollbar bg-[#1e1e2d]">
        {#if isLoading}
            <div class="p-10 text-center text-gray-500 flex flex-col items-center gap-2">
                <div class="w-6 h-6 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                Loading data...
            </div>
        {:else if filteredHeaders.length === 0}
             <div class="p-10 text-center text-gray-500 flex flex-col items-center gap-2">
                <FileSpreadsheet size={32} class="opacity-20"/>
                <span>No shipment headers found. Upload or Create one.</span>
             </div>
        {:else}
            {#each filteredHeaders as item, i}
             <div in:fly={{ y: 10, delay: i*30 }} class="grid grid-cols-[50px_1.5fr_2fr_1.5fr_1fr_1.5fr] border-b border-gray-700/50 hover:bg-[#252536] transition-colors text-xs text-gray-300 min-h-[50px] items-center group cursor-pointer">
                
                <div class="p-4 border-r border-gray-700/50 text-gray-500 font-mono text-center">{i+1}</div>
                
                <div class="p-4 border-r border-gray-700/50 font-bold text-white">
                    {item.header_id}
                </div>

                <div class="p-4 border-r border-gray-700/50">
                    {item.destination}
                </div>

                <div class="p-4 border-r border-gray-700/50 font-mono">
                    {formatDate(item.lead_time)}
                </div>
                
                <div class="p-4 border-r border-gray-700/50 font-mono text-white">
                    {item.volume ? item.volume.toFixed(2) : "0.00"}
                </div>

                <div class="p-4 text-gray-500 italic">
                    {item.shipping_box_suggestion || '-'}
                </div>

             </div>
            {/each}
        {/if}
     </div>

     <div class="bg-[#2b2b40] border-t border-gray-700 p-3 flex justify-between items-center text-xs text-gray-400">
        <div class="flex gap-2">
            <button class="px-2 py-1 bg-[#1e1e2d] border border-gray-600 rounded hover:bg-gray-600 transition-colors">&lt;</button>
            <button class="px-2 py-1 bg-white text-black font-bold rounded">1</button>
            <button class="px-2 py-1 bg-[#1e1e2d] border border-gray-600 rounded hover:bg-gray-600 transition-colors">2</button>
            <button class="px-2 py-1 bg-[#1e1e2d] border border-gray-600 rounded hover:bg-gray-600 transition-colors">3</button>
            <span class="px-2 py-1">...</span>
            <button class="px-2 py-1 bg-[#1e1e2d] border border-gray-600 rounded hover:bg-gray-600 transition-colors">10</button>
            <button class="px-2 py-1 bg-[#1e1e2d] border border-gray-600 rounded hover:bg-gray-600 transition-colors">&gt;</button>
        </div>
        
        <div class="hidden md:flex items-center gap-2 bg-[#1e1e2d] border border-green-900/50 text-green-400 px-3 py-1.5 rounded-lg shadow-lg">
            <div class="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
            <span>Ready to proceed</span>
        </div>
     </div>

  </div>
</div>

<style>
  .custom-scrollbar::-webkit-scrollbar { width: 6px; }
  .custom-scrollbar::-webkit-scrollbar-track { background: #1e1e2d; }
  .custom-scrollbar::-webkit-scrollbar-thumb { background: #3e3e52; border-radius: 3px; }
  .custom-scrollbar::-webkit-scrollbar-thumb:hover { background: #555570; }
</style>