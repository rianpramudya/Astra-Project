<!-- frontend/src/routes/LiveContainers/ContainerList.svelte -->
<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "../../lib/api";
  import { 
    Search, Download, ChevronLeft, ChevronRight, Eye, ChevronDown, RefreshCw 
  } from "lucide-svelte";
  import { fly } from 'svelte/transition';

  let containers = [];
  let isLoading = true;

  onMount(() => {
    loadData();
  });

  async function loadData() {
    isLoading = true;
    try {
      const res = await api.getContainers();
      containers = res;
      // Data 'active_destination' dll sekarang sudah ada di 'res' (dari backend)
    } catch (e) {
      console.error(e);
    } finally {
      isLoading = false;
    }
  }

  // Helper untuk warna status badge
  function getStatusClass(status) {
      if (!status || status === 'empty') return 'bg-gray-700/50 text-gray-400 border-gray-600';
      if (status === 'active' || status === 'Yellow') return 'bg-yellow-500/20 text-yellow-500 border-yellow-500/20';
      if (status === 'Departure') return 'bg-green-500/20 text-green-400 border-green-500/20';
      return 'bg-blue-500/20 text-blue-400 border-blue-500/20';
  }
</script>

<div class="flex flex-col h-[calc(100vh-140px)] space-y-6 font-sans">
  
  <!-- Header & Toolbar -->
  <div class="flex flex-col gap-4">
      <div class="flex justify-between items-end">
          <h2 class="text-2xl font-bold text-white tracking-wide">Container List</h2>
          <div class="flex items-center gap-4">
             <button on:click={loadData} class="text-gray-500 hover:text-white transition-colors" title="Refresh Data"><RefreshCw size={16}/></button>
             <span class="text-xs text-gray-500">Real-time Data</span>
          </div>
      </div>

      <!-- Toolbar Filter -->
      <div class="flex flex-wrap items-center justify-between gap-4">
          <div class="flex gap-3 flex-1">
              <div class="relative group w-64">
                 <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                    <Search size={16} class="text-gray-500"/>
                 </div>
                 <input type="text" placeholder="Search container..." class="w-full bg-[#1e1e2d] border border-gray-700 text-sm rounded-lg pl-9 pr-3 py-2.5 text-gray-300 focus:border-blue-500 outline-none placeholder-gray-600 shadow-sm"/>
              </div>
          </div>

          <button class="bg-white hover:bg-gray-200 text-black px-4 py-2.5 rounded-lg text-sm font-bold flex items-center gap-2 shadow-lg transition-transform">
             Download CSV <Download size={16}/>
          </button>
      </div>
  </div>

  <!-- Data Table -->
  <div class="flex-1 bg-[#1e1e2d] rounded-xl border border-gray-700 overflow-hidden flex flex-col shadow-2xl relative">
     
     <div class="grid grid-cols-[50px_150px_1.5fr_1fr_200px_100px_80px] bg-[#2b2b40] text-sm font-bold text-gray-300 border-b border-gray-600 sticky top-0 z-10">
        <div class="p-4 border-r border-gray-700">No</div>
        <div class="p-4 border-r border-gray-700">Container</div>
        <div class="p-4 border-r border-gray-700">Active Segments (Pattern)</div>
        <div class="p-4 border-r border-gray-700">Destination</div>
        <div class="p-4 border-r border-gray-700">Progress</div>
        <div class="p-4 border-r border-gray-700">Status</div>
        <div class="p-4 text-center">Action</div>
     </div>

     <div class="overflow-y-auto flex-1 custom-scrollbar">
        {#if isLoading}
            <div class="p-10 text-center text-gray-500">Loading containers...</div>
        {:else if containers.length === 0}
             <div class="p-10 text-center text-gray-500">No containers found.</div>
        {:else}
            {#each containers as item, i}
             <div in:fly={{ y: 10, delay: i*20 }} class="grid grid-cols-[50px_150px_1.5fr_1fr_200px_100px_80px] border-b border-gray-700/50 hover:bg-[#2b2b40] transition-colors text-sm text-gray-300 items-center min-h-[60px] group">
                <div class="p-4 border-r border-gray-700/50 text-gray-500">{i+1}</div>
                
                <!-- Container Code & Type -->
                <div class="p-4 border-r border-gray-700/50">
                    <div class="font-bold text-white">{item.code}</div>
                    <div class="text-[10px] text-gray-500 uppercase">{item.type}</div>
                </div>

                <!-- SEGMENTS VISUALIZATION (REAL DATA) -->
                <div class="p-4 border-r border-gray-700/50">
                    {#if item.active_segments && item.active_segments.length > 0}
                        <div class="flex gap-1 mb-1">
                            {#each item.active_segments as seg}
                                <div class="h-6 flex-1 rounded-sm flex items-center justify-center text-[9px] font-bold border border-white/10
                                    {seg && seg !== '-' ? 'bg-blue-600 text-white' : 'bg-gray-700 text-gray-500'}"
                                    title={seg}
                                >
                                    {seg && seg !== '-' ? seg : ''}
                                </div>
                            {/each}
                        </div>
                        <div class="text-[10px] text-gray-400 italic">Pattern: {item.active_pattern_name}</div>
                    {:else}
                        <span class="text-gray-600 italic text-xs">- No Active Pattern -</span>
                    {/if}
                </div>

                <!-- Destination -->
                <div class="p-4 border-r border-gray-700/50 font-medium text-white">
                    {item.active_destination || '-'}
                </div>
                
                <!-- Progress Bar -->
                <div class="p-4 border-r border-gray-700/50 flex items-center gap-3">
                    <div class="flex-1 h-2 bg-gray-700 rounded-full overflow-hidden">
                        <div class="h-full bg-blue-500 rounded-full" style="width: {item.active_progress || 0}%"></div>
                    </div>
                    <span class="text-xs font-mono font-bold">{item.active_progress || 0}%</span>
                </div>

                <!-- Status Badge -->
                <div class="p-4 border-r border-gray-700/50">
                    <span class={`px-3 py-1 rounded-full text-xs font-bold border ${getStatusClass(item.status)} block w-fit text-center`}>
                        {item.status || 'Empty'}
                    </span>
                </div>

                <!-- Actions -->
                <div class="p-4 flex items-center justify-center gap-2 text-gray-400">
                    <button class="hover:text-white transition-colors"><Eye size={18}/></button>
                </div>
             </div>
            {/each}
        {/if}
     </div>
  </div>
</div>

<style>
  .custom-scrollbar::-webkit-scrollbar { width: 6px; height: 6px; }
  .custom-scrollbar::-webkit-scrollbar-track { background: #1e1e2d; }
  .custom-scrollbar::-webkit-scrollbar-thumb { background: #4b5563; border-radius: 3px; }
</style>
