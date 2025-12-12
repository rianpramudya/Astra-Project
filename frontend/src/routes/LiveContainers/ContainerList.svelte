<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "../../lib/api";
  import { 
    Download, Eye, RefreshCw 
  } from "lucide-svelte";
  import { fly } from 'svelte/transition';

  // --- Import UI Components ---
  import Button from "../../components/ui/Button.svelte";
  import PageHeader from "../../components/ui/PageHeader.svelte";
  import Pagination from "../../components/ui/Pagination.svelte";
  import SearchBar from "../../components/ui/SearchBar.svelte";

  // --- State Variables ---
  let containers: any[] = [];
  let isLoading = true;
  let searchTerm = "";

  // Pagination State
  let currentPage = 1;
  let itemsPerPage = 10;

  // --- Clock handled by PageHeader, removed manual interval ---

  onMount(() => {
    loadData();
  });

  async function loadData() {
    isLoading = true;
    try {
      const res = await api.getContainers();
      containers = res;
    } catch (e) {
      console.error(e);
    } finally {
      isLoading = false;
    }
  }

  // --- Handlers ---
  function handleSearchInput() {
    currentPage = 1; // Reset ke halaman 1 saat searching
  }

  function handlePageChange(e: CustomEvent) {
    currentPage = e.detail;
  }

  // --- Reactive Helpers (Client-side Filtering & Pagination) ---
  $: filteredContainers = containers.filter(c => 
      (c.code?.toLowerCase() || "").includes(searchTerm.toLowerCase()) ||
      (c.active_destination?.toLowerCase() || "").includes(searchTerm.toLowerCase())
  );

  $: totalPages = Math.ceil(filteredContainers.length / itemsPerPage);
  $: paginatedItems = filteredContainers.slice(
      (currentPage - 1) * itemsPerPage, 
      currentPage * itemsPerPage
  );

  // Helper untuk warna status badge
  function getStatusClass(status: string) {
      if (!status || status === 'empty') return 'bg-gray-700/50 text-gray-400 border-gray-600';
      if (status === 'active' || status === 'Yellow') return 'bg-yellow-500/20 text-yellow-500 border-yellow-500/20';
      if (status === 'Departure') return 'bg-green-500/20 text-green-400 border-green-500/20';
      return 'bg-blue-500/20 text-blue-400 border-blue-500/20';
  }
</script>

<div class="flex flex-col h-[calc(100vh-80px)] space-y-4 font-sans p-1">
  
  <PageHeader title="Container List" subtitle="Real-time Tracking">
    <div slot="actions" class="flex gap-3">
        <SearchBar 
            bind:value={searchTerm} 
            placeholder="Search container..." 
            on:input={handleSearchInput}
        />
        
        <Button 
            variant="secondary" 
            icon={RefreshCw} 
            on:click={loadData} 
            isLoading={isLoading}
        >
            Refresh
        </Button>

        <Button 
            variant="primary" 
            icon={Download}
        >
            CSV
        </Button>
    </div>
  </PageHeader>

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
            <div class="p-10 text-center text-gray-500 flex flex-col items-center gap-2">
                <div class="w-6 h-6 border-2 border-current border-t-transparent rounded-full animate-spin"></div>
                Loading containers...
            </div>
        {:else if filteredContainers.length === 0}
             <div class="p-10 text-center text-gray-500">No containers found matching "{searchTerm}".</div>
        {:else}
            {#each paginatedItems as item, i (item.id || i)}
             <div in:fly={{ y: 10, delay: i*20 }} class="grid grid-cols-[50px_150px_1.5fr_1fr_200px_100px_80px] border-b border-gray-700/50 hover:bg-[#2b2b40] transition-colors text-sm text-gray-300 items-center min-h-[60px] group">
                <div class="p-4 border-r border-gray-700/50 text-gray-500">{(currentPage - 1) * itemsPerPage + i + 1}</div>
                
                <div class="p-4 border-r border-gray-700/50">
                    <div class="font-bold text-white">{item.code}</div>
                    <div class="text-[10px] text-gray-500 uppercase">{item.type}</div>
                </div>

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

                <div class="p-4 border-r border-gray-700/50 font-medium text-white">
                    {item.active_destination || '-'}
                </div>
                
                <div class="p-4 border-r border-gray-700/50 flex items-center gap-3">
                    <div class="flex-1 h-2 bg-gray-700 rounded-full overflow-hidden">
                        <div class="h-full bg-blue-500 rounded-full transition-all duration-500" style="width: {item.active_progress || 0}%"></div>
                    </div>
                    <span class="text-xs font-mono font-bold">{item.active_progress || 0}%</span>
                </div>

                <div class="p-4 border-r border-gray-700/50">
                    <span class={`px-3 py-1 rounded-full text-xs font-bold border ${getStatusClass(item.status)} block w-fit text-center`}>
                        {item.status || 'Empty'}
                    </span>
                </div>

                <div class="p-4 flex items-center justify-center gap-2">
                    <button class="text-gray-400 hover:text-white transition-colors p-2 rounded hover:bg-white/10">
                        <Eye size={18}/>
                    </button>
                </div>
             </div>
            {/each}
        {/if}
     </div>

     <Pagination 
        currentPage={currentPage}
        totalPages={totalPages}
        totalItems={filteredContainers.length}
        itemsPerPage={itemsPerPage}
        on:change={handlePageChange}
     />
  </div>
</div>

<style>
  .custom-scrollbar::-webkit-scrollbar { width: 6px; height: 6px; }
  .custom-scrollbar::-webkit-scrollbar-track { background: #1e1e2d; }
  .custom-scrollbar::-webkit-scrollbar-thumb { background: #4b5563; border-radius: 3px; }
</style>