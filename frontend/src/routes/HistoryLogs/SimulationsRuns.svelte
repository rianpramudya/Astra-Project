<script>
  import { onMount } from "svelte";
  import { api } from "../../lib/api"; // Sesuaikan path relative api.js
  import { 
    Search, Download, Eye, ChevronLeft, ChevronRight, Calendar 
  } from "lucide-svelte";
  import { fly } from "svelte/transition";

  // --- STATE ---
  let historyData = [];
  let isLoading = false;
  let searchQuery = "";
  
  // Pagination State
  let currentPage = 1;
  let itemsPerPage = 10;
  
  // Date Dummy (Visual Mockup)
  let dateRange = "01/01/25 - 31/01/25";

  // --- FETCH DATA ---
  onMount(async () => {
    await loadHistory();
  });

  async function loadHistory() {
    isLoading = true;
    try {
      const data = await api.getSimulationRuns();
      
      // Mapping data backend ke format UI Mockup
      historyData = data.map((item, index) => ({
        id: item.id, // UUID Asli
        // Generate Fake ID "SM-xxxx" dari UUID agar mirip mockup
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
  function formatDate(dateObj) {
    // Format: "01 Jan 2025, 07:10"
    const datePart = dateObj.toLocaleDateString('en-GB', { 
      day: '2-digit', month: 'short', year: 'numeric' 
    });
    const timePart = dateObj.toLocaleTimeString('en-GB', { 
      hour: '2-digit', minute: '2-digit' 
    });
    return `${datePart}, ${timePart}`;
  }

  // --- FILTER & PAGINATION LOGIC ---
  $: filteredItems = historyData.filter(item => 
    item.displayId.toLowerCase().includes(searchQuery.toLowerCase())
  );

  $: totalPages = Math.ceil(filteredItems.length / itemsPerPage);
  $: paginatedItems = filteredItems.slice(
    (currentPage - 1) * itemsPerPage, 
    currentPage * itemsPerPage
  );

  // Helper untuk Pagination text "Showing 1-10 of 100"
  $: startItem = (currentPage - 1) * itemsPerPage + 1;
  $: endItem = Math.min(currentPage * itemsPerPage, filteredItems.length);

  function handlePageChange(newPage) {
    if (newPage >= 1 && newPage <= totalPages) {
      currentPage = newPage;
    }
  }
</script>

<div class="flex flex-col h-full space-y-6" in:fly={{ y: 20, duration: 400 }}>
  
  <div class="flex flex-col gap-1">
    <div class="flex items-center gap-3">
        <h1 class="text-xl font-bold text-white">History Container Arrangement</h1>
        <span class="text-xs text-gray-500 mt-1">22 October 2024 - 12:52:22</span> </div>

    <div class="flex justify-between items-center mt-4 bg-white/5 p-2 rounded-xl border border-white/5">
        <div class="flex items-center gap-3">
            <div class="relative">
                <Search size={16} class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" />
                <input 
                    type="text" 
                    bind:value={searchQuery}
                    placeholder="Search..." 
                    class="bg-dark-surface pl-9 pr-4 py-2 rounded-lg text-sm text-white placeholder-gray-500 border border-white/10 focus:outline-none focus:border-toyota-red/50 w-64"
                />
            </div>

            <div class="relative">
                <button class="bg-dark-surface flex items-center gap-2 px-4 py-2 rounded-lg text-sm text-gray-300 border border-white/10 hover:border-white/20 transition-colors">
                    <Calendar size={16} />
                    <span>{dateRange}</span>
                </button>
            </div>
        </div>

        <button class="bg-white/10 hover:bg-white/20 text-white flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-colors border border-white/10">
            <span>Download</span>
            <Download size={16} />
        </button>
    </div>
  </div>

  <div class="flex-1 overflow-auto rounded-xl border border-white/10 bg-white/5">
    <table class="w-full text-left border-collapse">
        <thead class="bg-white/5 text-gray-400 text-xs uppercase font-semibold tracking-wider sticky top-0 z-10 backdrop-blur-md">
            <tr>
                <th class="p-4 border-b border-white/10 w-16">No</th>
                <th class="p-4 border-b border-white/10">Simulation ID</th>
                <th class="p-4 border-b border-white/10">Total Destination</th>
                <th class="p-4 border-b border-white/10">Total Container</th>
                <th class="p-4 border-b border-white/10">Time</th>
                <th class="p-4 border-b border-white/10 text-right">Action</th>
            </tr>
        </thead>
        <tbody class="text-sm divide-y divide-white/5">
            {#if isLoading}
                <tr>
                    <td colspan="6" class="p-8 text-center text-gray-500">Loading history data...</td>
                </tr>
            {:else if paginatedItems.length === 0}
                <tr>
                    <td colspan="6" class="p-8 text-center text-gray-500">No data found.</td>
                </tr>
            {:else}
                {#each paginatedItems as item, i}
                    <tr class="hover:bg-white/5 transition-colors group">
                        <td class="p-4 text-gray-400">{(currentPage - 1) * itemsPerPage + i + 1}</td>
                        <td class="p-4 font-medium text-white">{item.displayId}</td>
                        <td class="p-4 text-gray-300">{item.totalDestination}</td>
                        <td class="p-4 text-gray-300">{item.totalContainer}</td>
                        <td class="p-4 text-gray-400">{formatDate(item.timestamp)}</td>
                        <td class="p-4 text-right">
                            <button class="text-gray-400 hover:text-white bg-white/5 hover:bg-white/10 p-2 rounded-lg transition-all" title="View Details">
                                <Eye size={16} />
                            </button>
                        </td>
                    </tr>
                {/each}
            {/if}
        </tbody>
    </table>
  </div>

  <div class="flex items-center justify-between pt-2">
    <div class="flex items-center gap-2">
        <button 
            on:click={() => handlePageChange(currentPage - 1)}
            disabled={currentPage === 1}
            class="p-2 rounded-lg bg-white/5 border border-white/10 text-gray-400 hover:text-white disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
            <ChevronLeft size={18} />
        </button>
        
        {#each Array(totalPages) as _, i}
            {#if i + 1 === 1 || i + 1 === totalPages || (i + 1 >= currentPage - 1 && i + 1 <= currentPage + 1)}
                <button 
                    on:click={() => handlePageChange(i + 1)}
                    class="w-9 h-9 flex items-center justify-center rounded-lg text-sm font-medium transition-colors border 
                    {currentPage === i + 1 ? 'bg-white/10 border-white/20 text-white' : 'bg-transparent border-transparent text-gray-500 hover:text-gray-300 hover:bg-white/5'}"
                >
                    {i + 1}
                </button>
            {:else if i + 1 === currentPage - 2 || i + 1 === currentPage + 2}
                <span class="text-gray-600 px-1">...</span>
            {/if}
        {/each}

        <button 
            on:click={() => handlePageChange(currentPage + 1)}
            disabled={currentPage === totalPages || totalPages === 0}
            class="p-2 rounded-lg bg-white/5 border border-white/10 text-gray-400 hover:text-white disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
            <ChevronRight size={18} />
        </button>
    </div>

    <div class="flex items-center gap-3">
        <span class="text-xs text-gray-500">
            Showing {filteredItems.length > 0 ? startItem : 0}-{endItem} of {filteredItems.length}
        </span>
        
        <select 
            bind:value={itemsPerPage}
            class="bg-white/5 border border-white/10 text-white text-xs rounded-lg px-2 py-1.5 focus:outline-none focus:border-white/30 cursor-pointer"
        >
            <option value={10}>10</option>
            <option value={20}>20</option>
            <option value={50}>50</option>
        </select>
    </div>
  </div>
</div>