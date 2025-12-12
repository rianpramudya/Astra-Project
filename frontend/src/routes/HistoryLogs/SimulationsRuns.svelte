<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "../../lib/api"; 
  import { 
    Download, Eye, Calendar 
  } from "lucide-svelte";
  import { fly } from "svelte/transition";

  // --- Import UI Components ---
  import Button from "../../components/ui/Button.svelte";
  import PageHeader from "../../components/ui/PageHeader.svelte";
  import Pagination from "../../components/ui/Pagination.svelte";
  import SearchBar from "../../components/ui/SearchBar.svelte";

  // --- STATE ---
  let historyData: any[] = [];
  let isLoading = false;
  let searchQuery = "";
  
  // Pagination State
  let currentPage = 1;
  let itemsPerPage = 10;
  
  // Date Dummy (Visual Mockup)
  let dateRange = "01/01/25 - 31/01/25";

  // --- FETCH DATA ---
  // Note: PageHeader now handles the clock logic.
  onMount(async () => {
    await loadHistory();
  });

  async function loadHistory() {
    isLoading = true;
    try {
      const data = await api.getSimulationRuns();
      
      historyData = data.map((item: any) => ({
        id: item.id, 
        displayId: `SM-${item.id.replace(/\D/g, '').slice(0, 10)}`, 
        totalDestination: item.total_destinations,
        totalContainer: item.total_containers,
        timestamp: new Date(item.created_at),
        originalData: item
      }));
    } catch (error) {
      console.error("Failed to load simulation runs:", error);
    } finally {
      isLoading = false;
    }
  }

  // --- FORMATTERS ---
  function formatDate(dateObj: Date) {
    const datePart = dateObj.toLocaleDateString('en-GB', { 
      day: '2-digit', month: 'short', year: 'numeric' 
    });
    const timePart = dateObj.toLocaleTimeString('en-GB', { 
      hour: '2-digit', minute: '2-digit' 
    });
    return `${datePart}, ${timePart}`;
  }

  // --- FILTER & PAGINATION LOGIC ---
  function handleSearchInput() {
    currentPage = 1;
  }

  function handlePageChange(e: CustomEvent) {
    currentPage = e.detail;
  }

  $: filteredItems = historyData.filter(item => 
    item.displayId.toLowerCase().includes(searchQuery.toLowerCase())
  );

  $: totalPages = Math.ceil(filteredItems.length / itemsPerPage);
  $: paginatedItems = filteredItems.slice(
    (currentPage - 1) * itemsPerPage, 
    currentPage * itemsPerPage
  );
</script>

<div class="flex flex-col h-[calc(100vh-80px)] space-y-4 font-sans p-1">
  
  <PageHeader title="History Container Arrangement" subtitle="Simulation Logs">
    <div slot="actions" class="flex gap-3 items-center">
        <button class="bg-[#2b2b40] flex items-center gap-2 px-3 py-2.5 rounded-lg text-sm text-gray-300 border border-gray-600 hover:border-gray-500 transition-colors">
            <Calendar size={16} />
            <span>{dateRange}</span>
        </button>

        <SearchBar 
            bind:value={searchQuery} 
            placeholder="Search ID..." 
            on:input={handleSearchInput}
        />

        <Button 
            variant="secondary" 
            icon={Download}
        >
            Download
        </Button>
    </div>
  </PageHeader>

  <div class="flex-1 bg-[#1e1e2d] rounded-xl border border-gray-700 overflow-hidden flex flex-col shadow-2xl relative">
    
    <div class="grid grid-cols-[60px_1.5fr_1fr_1fr_1.5fr_80px] bg-[#2b2b40] text-[11px] font-bold text-gray-400 uppercase tracking-wider border-b border-gray-600 sticky top-0 z-10">
        <div class="p-4 border-r border-gray-600/30 text-center">No</div>
        <div class="p-4 border-r border-gray-600/30">Simulation ID</div>
        <div class="p-4 border-r border-gray-600/30 text-center">Total Dest.</div>
        <div class="p-4 border-r border-gray-600/30 text-center">Total Cont.</div>
        <div class="p-4 border-r border-gray-600/30">Time</div>
        <div class="p-4 text-center">Action</div>
    </div>

    <div class="overflow-y-auto flex-1 custom-scrollbar">
        {#if isLoading}
            <div class="flex flex-col items-center justify-center h-full text-gray-500 gap-2">
                <div class="animate-spin w-6 h-6 border-2 border-current border-t-transparent rounded-full"></div>
                Loading history data...
            </div>
        {:else if filteredItems.length === 0}
            <div class="flex flex-col items-center justify-center h-full text-gray-600 gap-2">
                <span>No data found matching "{searchQuery}".</span>
            </div>
        {:else}
            {#each paginatedItems as item, i (item.id)}
                <div class="grid grid-cols-[60px_1.5fr_1fr_1fr_1.5fr_80px] border-b border-gray-700/50 hover:bg-[#2b2b40] transition-colors text-sm text-gray-300 items-center min-h-[50px] group">
                    
                    <div class="p-4 text-center text-gray-500 border-r border-gray-700/50">
                        {(currentPage - 1) * itemsPerPage + i + 1}
                    </div>
                    
                    <div class="p-4 font-bold text-white font-mono border-r border-gray-700/50">
                        {item.displayId}
                    </div>
                    
                    <div class="p-4 text-center text-gray-300 border-r border-gray-700/50">
                        {item.totalDestination}
                    </div>
                    
                    <div class="p-4 text-center text-gray-300 border-r border-gray-700/50">
                        {item.totalContainer}
                    </div>
                    
                    <div class="p-4 text-gray-400 border-r border-gray-700/50">
                        {formatDate(item.timestamp)}
                    </div>
                    
                    <div class="p-4 flex justify-center">
                        <button class="text-gray-400 hover:text-white p-2 rounded-lg hover:bg-white/10 transition-colors" title="View Details">
                            <Eye size={18} />
                        </button>
                    </div>
                </div>
            {/each}
        {/if}
    </div>

    <div class="bg-[#2b2b40] border-t border-gray-700">
        <Pagination 
            currentPage={currentPage}
            totalPages={totalPages}
            totalItems={filteredItems.length}
            itemsPerPage={itemsPerPage}
            on:change={handlePageChange}
        />
        
        <div class="flex justify-end px-3 pb-2 text-xs text-gray-500 -mt-1">
            <div class="flex items-center gap-2">
                <span>Rows:</span>
                <select bind:value={itemsPerPage} class="bg-[#1e1e2d] border border-gray-600 rounded text-white text-xs p-1 outline-none">
                    <option value={10}>10</option>
                    <option value={20}>20</option>
                    <option value={50}>50</option>
                </select>
            </div>
        </div>
    </div>
  </div>
</div>

<style>
  .custom-scrollbar::-webkit-scrollbar { width: 6px; }
  .custom-scrollbar::-webkit-scrollbar-track { background: #1e1e2d; }
  .custom-scrollbar::-webkit-scrollbar-thumb { background: #3e3e52; border-radius: 3px; }
  .custom-scrollbar::-webkit-scrollbar-thumb:hover { background: #555; }
</style>