<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "../../lib/api";
  import { Download, Eye, Calendar } from "lucide-svelte";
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
  onMount(async () => {
    await loadHistory();
  });

  async function loadHistory() {
    isLoading = true;
    try {
      // Mengambil data dari endpoint logs/history (bukan lagi simulation-3d root)
      const data = await api.getSimulationRuns();

      // ✅ UPDATE MAPPING DATA SESUAI LOG BACKEND
      historyData = data.map((item: any) => ({
        id: item.id,
        displayId: `RUN-${item.id.substring(0, 8).toUpperCase()}`,
        arrangementName: item.arrangement_name || "Unknown Plan",
        status: item.status || "Unknown",
        totalItems: item.total_items,
        successItems: item.success_items,
        failedItems: item.failed_items,
        execTime: item.execution_time
          ? `${item.execution_time.toFixed(0)} ms`
          : "0 ms",
        timestamp: new Date(item.timestamp),
        originalData: item,
      }));
    } catch (error) {
      console.error("Failed to load history:", error);
    } finally {
      isLoading = false;
    }
  }

  // --- FORMATTERS ---
  function formatDate(dateObj: Date) {
    if (!dateObj || isNaN(dateObj.getTime())) return "-";
    const datePart = dateObj.toLocaleDateString("en-GB", {
      day: "2-digit",
      month: "short",
      year: "numeric",
    });
    const timePart = dateObj.toLocaleTimeString("en-GB", {
      hour: "2-digit",
      minute: "2-digit",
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

  $: filteredItems = historyData.filter((item) => {
    const q = searchQuery.toLowerCase();
    return (
      item.displayId.toLowerCase().includes(q) ||
      item.arrangementName.toLowerCase().includes(q)
    );
  });

  $: totalPages = Math.ceil(filteredItems.length / itemsPerPage);
  $: paginatedItems = filteredItems.slice(
    (currentPage - 1) * itemsPerPage,
    currentPage * itemsPerPage
  );
</script>

<div class="flex flex-col h-[calc(100vh-80px)] space-y-4 font-sans p-1">
  <PageHeader
    title="Simulation History"
    subtitle="Execution Logs & Performance"
  >
    <div slot="actions" class="flex gap-3 items-center">
      <button
        class="bg-[#2b2b40] flex items-center gap-2 px-3 py-2.5 rounded-lg text-sm text-gray-300 border border-gray-600 hover:border-gray-500 transition-colors"
      >
        <Calendar size={16} />
        <span>{dateRange}</span>
      </button>

      <SearchBar
        bind:value={searchQuery}
        placeholder="Search Run ID or Plan Name..."
        on:input={handleSearchInput}
      />

      <Button variant="secondary" icon={Download}>Download CSV</Button>
    </div>
  </PageHeader>

  <div
    class="flex-1 bg-[#1e1e2d] rounded-xl border border-gray-700 overflow-hidden flex flex-col shadow-2xl relative"
  >
    <div
      class="grid grid-cols-[50px_120px_1.5fr_100px_120px_100px_120px_80px] bg-[#2b2b40] text-[11px] font-bold text-gray-400 uppercase tracking-wider border-b border-gray-600 sticky top-0 z-10"
    >
      <div class="p-4 border-r border-gray-600/30 text-center">No</div>
      <div class="p-4 border-r border-gray-600/30">Run ID</div>
      <div class="p-4 border-r border-gray-600/30">Plan Name</div>
      <div class="p-4 border-r border-gray-600/30 text-center">Status</div>
      <div class="p-4 border-r border-gray-600/30 text-center">
        Stats (OK/Fail)
      </div>
      <div class="p-4 border-r border-gray-600/30 text-center">Duration</div>
      <div class="p-4 border-r border-gray-600/30">Time</div>
      <div class="p-4 text-center">Action</div>
    </div>

    <div class="overflow-y-auto flex-1 custom-scrollbar">
      {#if isLoading}
        <div
          class="flex flex-col items-center justify-center h-full text-gray-500 gap-2"
        >
          <div
            class="animate-spin w-6 h-6 border-2 border-current border-t-transparent rounded-full"
          ></div>
          Loading history logs...
        </div>
      {:else if filteredItems.length === 0}
        <div
          class="flex flex-col items-center justify-center h-full text-gray-600 gap-2"
        >
          <span>No history found matching "{searchQuery}".</span>
        </div>
      {:else}
        {#each paginatedItems as item, i (item.id)}
          <div
            class="grid grid-cols-[50px_120px_1.5fr_100px_120px_100px_120px_80px] border-b border-gray-700/50 hover:bg-[#2b2b40] transition-colors text-sm text-gray-300 items-center min-h-[50px] group"
          >
            <div
              class="p-4 text-center text-gray-500 border-r border-gray-700/50"
            >
              {(currentPage - 1) * itemsPerPage + i + 1}
            </div>

            <div
              class="p-4 font-bold text-white font-mono border-r border-gray-700/50 text-xs"
            >
              {item.displayId}
            </div>

            <div
              class="p-4 text-gray-300 border-r border-gray-700/50 font-medium truncate"
              title={item.arrangementName}
            >
              {item.arrangementName}
            </div>

            <div class="p-4 text-center border-r border-gray-700/50">
              <span
                class={`px-2 py-0.5 rounded text-[10px] font-bold border 
                            ${
                              item.status === "Success"
                                ? "bg-green-500/10 text-green-400 border-green-500/20"
                                : "bg-yellow-500/10 text-yellow-400 border-yellow-500/20"
                            }`}
              >
                {item.status}
              </span>
            </div>

            <div
              class="p-4 text-center text-gray-300 border-r border-gray-700/50 text-xs font-mono"
            >
              <span class="text-green-400 font-bold">{item.successItems}</span>
              <span class="text-gray-600">/</span>
              <span class="text-red-400 font-bold">{item.failedItems}</span>
            </div>

            <div
              class="p-4 text-center text-gray-400 border-r border-gray-700/50 font-mono text-xs"
            >
              {item.execTime}
            </div>

            <div class="p-4 text-gray-400 border-r border-gray-700/50 text-xs">
              {formatDate(item.timestamp)}
            </div>

            <div class="p-4 flex justify-center">
              <button
                class="text-gray-400 hover:text-white p-2 rounded-lg hover:bg-white/10 transition-colors"
                title="View Details"
              >
                <Eye size={18} />
              </button>
            </div>
          </div>
        {/each}
      {/if}
    </div>

    <div class="bg-[#2b2b40] border-t border-gray-700">
      <Pagination
        {currentPage}
        {totalPages}
        totalItems={filteredItems.length}
        {itemsPerPage}
        on:change={handlePageChange}
      />

      <div class="flex justify-end px-3 pb-2 text-xs text-gray-500 -mt-1">
        <div class="flex items-center gap-2">
          <span>Rows:</span>
          <select
            bind:value={itemsPerPage}
            class="bg-[#1e1e2d] border border-gray-600 rounded text-white text-xs p-1 outline-none"
          >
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
  .custom-scrollbar::-webkit-scrollbar {
    width: 6px;
  }
  .custom-scrollbar::-webkit-scrollbar-track {
    background: #1e1e2d;
  }
  .custom-scrollbar::-webkit-scrollbar-thumb {
    background: #3e3e52;
    border-radius: 3px;
  }
  .custom-scrollbar::-webkit-scrollbar-thumb:hover {
    background: #555;
  }
</style>
