<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "../../lib/api";
  import { Download, Eye, RefreshCw, Filter, Clock } from "lucide-svelte";
  import { fly } from "svelte/transition";

  // --- Components ---
  import Button from "../../components/ui/Button.svelte";
  import PageHeader from "../../components/ui/PageHeader.svelte";
  import Pagination from "../../components/ui/Pagination.svelte";
  import SearchBar from "../../components/ui/SearchBar.svelte";

  // --- State ---
  let containers: any[] = [];
  let isLoading = true;

  // Filter State
  let searchTerm = "";
  let statusFilter = "All";
  const statusOptions = ["All", "Loading", "Full", "In Transit", "Empty"];

  // Pagination (Client Side for now, as backend pagination logic requires count)
  let currentPage = 1;
  let itemsPerPage = 10;

  onMount(() => {
    loadData();
  });

  // --- Fetch Data (Server Side Filtering) ---
  async function loadData() {
    isLoading = true;
    try {
      // Panggil API dengan parameter search & status
      const res = await api.getContainers(searchTerm, statusFilter);
      containers = res;
      currentPage = 1; // Reset halaman saat data baru dimuat
    } catch (e) {
      console.error(e);
    } finally {
      isLoading = false;
    }
  }

  // --- Handlers ---
  function handleSearch() {
    loadData(); // Trigger server fetch
  }

  function handleStatusChange(e) {
    statusFilter = e.target.value;
    loadData(); // Trigger server fetch
  }

  function handlePageChange(e: CustomEvent) {
    currentPage = e.detail;
  }

  // --- Helpers ---
  $: totalPages = Math.ceil(containers.length / itemsPerPage);
  $: paginatedItems = containers.slice(
    (currentPage - 1) * itemsPerPage,
    currentPage * itemsPerPage
  );

  function getStatusClass(status: string) {
    if (!status || status === "Empty" || status === "empty")
      return "bg-gray-700/50 text-gray-400 border-gray-600";
    if (status === "Loading")
      return "bg-blue-500/20 text-blue-400 border-blue-500/20";
    if (status === "Full")
      return "bg-yellow-500/20 text-yellow-500 border-yellow-500/20";
    if (status === "In Transit")
      return "bg-green-500/20 text-green-400 border-green-500/20";
    return "bg-gray-700 text-white";
  }

  function formatDate(dateStr) {
    if (!dateStr) return "-";
    const date = new Date(dateStr);
    return new Intl.DateTimeFormat("id-ID", {
      day: "2-digit",
      month: "short",
      hour: "2-digit",
      minute: "2-digit",
    }).format(date);
  }
</script>

<div class="flex flex-col h-[calc(100vh-80px)] space-y-4 font-sans p-1">
  <PageHeader
    title="Container Monitoring"
    subtitle="Real-time Tracking & Utilization"
  >
    <div slot="actions" class="flex gap-3">
      <div class="relative">
        <select
          bind:value={statusFilter}
          on:change={handleStatusChange}
          class="appearance-none bg-[#1e1e2d] text-gray-300 text-xs font-bold px-4 py-2.5 pr-8 rounded-xl border border-gray-700 focus:border-blue-500 outline-none cursor-pointer h-[42px]"
        >
          {#each statusOptions as opt}
            <option value={opt}>{opt}</option>
          {/each}
        </select>
        <Filter
          size={14}
          class="absolute right-3 top-3.5 text-gray-500 pointer-events-none"
        />
      </div>

      <SearchBar
        bind:value={searchTerm}
        placeholder="Search container..."
        on:input={() => {}}
        on:keydown={(e) => e.key === "Enter" && handleSearch()}
      />
      <Button variant="secondary" on:click={handleSearch} class="!px-3"
        >Go</Button
      >

      <Button
        variant="secondary"
        icon={RefreshCw}
        on:click={loadData}
        {isLoading}
      >
        Refresh
      </Button>
    </div>
  </PageHeader>

  <div
    class="flex-1 bg-[#1e1e2d] rounded-xl border border-gray-700 overflow-hidden flex flex-col shadow-2xl relative"
  >
    <div
      class="grid grid-cols-[50px_160px_1.2fr_1fr_220px_120px_100px_80px] bg-[#2b2b40] text-xs font-bold text-gray-400 uppercase tracking-wider border-b border-gray-600 sticky top-0 z-10"
    >
      <div class="p-4 border-r border-gray-700/50">No</div>
      <div class="p-4 border-r border-gray-700/50">Container Info</div>
      <div class="p-4 border-r border-gray-700/50">Active Pattern</div>
      <div class="p-4 border-r border-gray-700/50">Destination</div>
      <div class="p-4 border-r border-gray-700/50">Volume Utilization</div>
      <div class="p-4 border-r border-gray-700/50">Last Update</div>
      <div class="p-4 border-r border-gray-700/50 text-center">Status</div>
      <div class="p-4 text-center">Action</div>
    </div>

    <div class="overflow-y-auto flex-1 custom-scrollbar bg-[#15151a]">
      {#if isLoading}
        <div
          class="flex flex-col items-center justify-center h-64 text-gray-500 gap-3"
        >
          <div
            class="w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full animate-spin"
          ></div>
          <span class="text-xs font-mono">Syncing live data...</span>
        </div>
      {:else if containers.length === 0}
        <div
          class="flex flex-col items-center justify-center h-64 text-gray-600 gap-2"
        >
          <div class="text-4xl opacity-20">📦</div>
          <span class="text-sm">No containers found.</span>
        </div>
      {:else}
        {#each paginatedItems as item, i (item.id)}
          <div
            in:fly={{ y: 10, delay: i * 30 }}
            class="grid grid-cols-[50px_160px_1.2fr_1fr_220px_120px_100px_80px] border-b border-gray-800 hover:bg-[#1f1f26] transition-colors text-sm text-gray-300 items-center min-h-[70px] group"
          >
            <div
              class="p-4 border-r border-gray-800 text-gray-600 font-mono text-xs"
            >
              {(currentPage - 1) * itemsPerPage + i + 1}
            </div>

            <div class="p-4 border-r border-gray-800">
              <div class="font-bold text-white text-base tracking-tight">
                {item.code}
              </div>
              <div
                class="text-[10px] text-blue-400 font-mono bg-blue-500/10 px-1.5 py-0.5 rounded w-fit mt-1"
              >
                {item.type}
              </div>
            </div>

            <div class="p-4 border-r border-gray-800">
              {#if item.active_segments && item.active_segments.length > 0}
                <div class="flex gap-0.5 mb-1.5 h-4 w-full max-w-[150px]">
                  {#each item.active_segments as seg}
                    <div
                      class="flex-1 rounded-[1px] flex items-center justify-center text-[7px] font-bold
                                    {seg && seg !== '-'
                        ? 'bg-blue-600 text-white shadow-sm'
                        : 'bg-gray-800 text-gray-600 border border-gray-700'}"
                      title={seg}
                    ></div>
                  {/each}
                </div>
                <div class="text-[10px] text-gray-400 font-medium truncate">
                  {item.active_pattern_name}
                </div>
              {:else}
                <span class="text-gray-600 italic text-xs">- Idle -</span>
              {/if}
            </div>

            <div
              class="p-4 border-r border-gray-800 text-xs font-medium text-gray-300"
            >
              {item.active_destination || "-"}
            </div>

            <div
              class="p-4 border-r border-gray-800 flex flex-col justify-center gap-1.5"
            >
              <div class="flex justify-between items-end">
                <span class="text-[10px] text-gray-500 font-mono"
                  >{item.volume_used} / {item.volume_total} m³</span
                >
                <span
                  class="text-xs font-bold {item.active_progress > 95
                    ? 'text-red-400'
                    : 'text-green-400'}">{item.active_progress}%</span
                >
              </div>
              <div
                class="w-full h-1.5 bg-gray-800 rounded-full overflow-hidden relative"
              >
                <div
                  class="h-full rounded-full transition-all duration-700 ease-out relative z-10
                            {item.active_progress > 90
                    ? 'bg-gradient-to-r from-orange-500 to-red-500'
                    : 'bg-gradient-to-r from-blue-600 to-cyan-400'}"
                  style="width: {item.active_progress}%"
                ></div>
              </div>
            </div>

            <div class="p-4 border-r border-gray-800">
              <div class="flex items-center gap-1.5 text-xs text-gray-400">
                <Clock size={12} class="text-gray-600" />
                {formatDate(item.last_activity)}
              </div>
            </div>

            <div class="p-4 border-r border-gray-800 flex justify-center">
              <span
                class={`px-2.5 py-1 rounded-md text-[10px] uppercase font-bold tracking-wider border ${getStatusClass(item.status)}`}
              >
                {item.status || "Empty"}
              </span>
            </div>

            <div class="p-4 flex items-center justify-center gap-2">
              <button
                class="text-gray-500 hover:text-white transition-all p-2 rounded-lg hover:bg-white/5 active:scale-95 group-hover:text-blue-400"
              >
                <Eye size={18} />
              </button>
            </div>
          </div>
        {/each}
      {/if}
    </div>

    <Pagination
      {currentPage}
      {totalPages}
      totalItems={containers.length}
      {itemsPerPage}
      on:change={handlePageChange}
    />
  </div>
</div>

<style>
  .custom-scrollbar::-webkit-scrollbar {
    width: 5px;
    height: 5px;
  }
  .custom-scrollbar::-webkit-scrollbar-track {
    background: #15151a;
  }
  .custom-scrollbar::-webkit-scrollbar-thumb {
    background: #333;
    border-radius: 3px;
  }
  .custom-scrollbar::-webkit-scrollbar-thumb:hover {
    background: #444;
  }
</style>
