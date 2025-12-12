<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "../../lib/api";
  import { 
    FileText, Package, Truck, Calendar, Layers, RefreshCw, Zap 
  } from "lucide-svelte";
  import { fly } from 'svelte/transition';

  // --- Import UI Components ---
  import Button from "../../components/ui/Button.svelte";
  import SearchBar from "../../components/ui/SearchBar.svelte";

  // --- State ---
  let mappings = [];
  let isLoading = false;
  let isGenerating = false;
  let searchQuery = "";
  
  // --- Computed Stats ---
  $: totalItems = mappings.reduce((acc, curr) => acc + (curr.quantity || 0), 0);
  $: totalParts = mappings.length;
  $: uniqueContainers = [...new Set(mappings.map(m => m.container_number))].length;

  // --- Formatters ---
  const formatDate = (dateStr) => {
    if (!dateStr) return "-";
    return new Date(dateStr).toLocaleDateString("en-GB", {
      day: "numeric",
      month: "short",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit"
    });
  };

  // --- API Functions ---
  async function loadData() {
    isLoading = true;
    try {
      const res = await api.getItemMappings(searchQuery);
      mappings = res || [];
    } catch (error) {
      console.error("Failed to load mappings:", error);
    } finally {
      isLoading = false;
    }
  }

  async function generateData() {
    isGenerating = true;
    try {
      const arrs = await api.getArrangements();
      if (arrs && arrs.length > 0) {
        const targetId = arrs[0].id;
        await api.generateDummyMapping(targetId);
        await loadData();
        alert("Success! Dummy simulation data generated.");
      } else {
        alert("Please create at least one Vanning Plan in Simulation menu first.");
      }
    } catch (error) {
      alert("Error generating data: " + error.message);
    } finally {
      isGenerating = false;
    }
  }

  let timer;
  const handleSearch = () => {
    clearTimeout(timer);
    timer = setTimeout(() => {
      loadData();
    }, 500);
  };

  onMount(() => {
    loadData();
  });
</script>

<div class="flex flex-col h-[calc(100vh-80px)] bg-[#1e2128] font-sans text-gray-300 p-4 overflow-hidden">
  
  <div class="flex justify-between items-end mb-4 border-b border-gray-800 pb-3">
    <div>
      <h1 class="text-2xl font-bold text-white tracking-wide">Item Mappings History</h1>
      <div class="flex items-center gap-2 mt-1">
        <span class="w-2 h-2 rounded-full bg-blue-500"></span>
        <span class="text-xs text-gray-500 font-mono">Traceability &amp; Allocation Log</span>
      </div>
    </div>
    
    <div class="flex items-center gap-2">
      <SearchBar 
        bind:value={searchQuery} 
        placeholder="Search Part/Container..." 
        on:input={handleSearch}
      />

      <Button 
        variant="secondary" 
        icon={RefreshCw} 
        on:click={loadData} 
        isLoading={isLoading} 
      />

      <Button 
        variant="secondary" 
        icon={Zap} 
        on:click={generateData} 
        isLoading={isGenerating}
      >
        Simulate Data
      </Button>
    </div>
  </div>

  <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
    <div class="bg-[#14171d] border border-gray-800/80 rounded-lg p-4 shadow relative overflow-hidden">
      <div class="absolute right-3 top-3 opacity-10">
        <Package size={40} />
      </div>
      <div class="relative">
        <div class="text-[10px] text-gray-500 font-bold uppercase tracking-[0.18em] mb-1">
          Parts Mapped
        </div>
        <div class="text-2xl font-bold text-white">{totalParts}</div>
        <div class="text-[11px] text-blue-400 mt-1 font-mono">Total rows</div>
      </div>
    </div>

    <div class="bg-[#14171d] border border-gray-800/80 rounded-lg p-4 shadow relative overflow-hidden">
      <div class="absolute right-3 top-3 opacity-10">
        <Layers size={40} />
      </div>
      <div class="relative">
        <div class="text-[10px] text-gray-500 font-bold uppercase tracking-[0.18em] mb-1">
          Total Quantity
        </div>
        <div class="text-2xl font-bold text-white">{totalItems}</div>
        <div class="text-[11px] text-green-400 mt-1 font-mono">Pcs / Units</div>
      </div>
    </div>

    <div class="bg-[#14171d] border border-gray-800/80 rounded-lg p-4 shadow relative overflow-hidden">
      <div class="absolute right-3 top-3 opacity-10">
        <Truck size={40} />
      </div>
      <div class="relative">
        <div class="text-[10px] text-gray-500 font-bold uppercase tracking-[0.18em] mb-1">
          Containers
        </div>
        <div class="text-2xl font-bold text-white">{uniqueContainers}</div>
        <div class="text-[11px] text-yellow-400 mt-1 font-mono">Involved</div>
      </div>
    </div>
  </div>

  <div class="flex-1 bg-[#15181E] rounded-xl border border-gray-800 shadow-2xl overflow-hidden flex flex-col">
    
    <div class="overflow-x-auto custom-scrollbar flex-1">
      <table class="w-full text-left border-collapse">
        <thead class="bg-[#1F222A] text-gray-500 text-[11px] uppercase tracking-wider sticky top-0 z-10 shadow font-semibold">
          <tr>
            <th class="px-4 py-2.5 border-b border-gray-800 w-[150px]">Date Mapped</th>
            <th class="px-4 py-2.5 border-b border-gray-800 w-[150px]">Container No</th>
            <th class="px-4 py-2.5 border-b border-gray-800 w-[120px]">Box ID</th>
            <th class="px-4 py-2.5 border-b border-gray-800">Part Number</th>
            <th class="px-4 py-2.5 border-b border-gray-800">Part Name</th>
            <th class="px-4 py-2.5 border-b border-gray-800 text-center w-[90px]">Qty</th>
          </tr>
        </thead>

        <tbody class="divide-y divide-gray-800 text-sm">
          {#if isLoading}
            <tr>
              <td colspan="6" class="py-10 text-center text-gray-500 flex flex-col items-center gap-2">
                <div class="w-6 h-6 border-2 border-gray-600 border-t-transparent rounded-full animate-spin"></div>
                Fetching traceability logs...
              </td>
            </tr>
          {:else if mappings.length === 0}
            <tr>
              <td colspan="6" class="py-12 px-4 text-center text-gray-500">
                <div class="flex flex-col items-center justify-center gap-3">
                  <div class="p-4 bg-gray-800/50 rounded-full">
                    <FileText size={28} class="opacity-40" />
                  </div>
                  <div class="flex flex-col gap-1">
                    <span class="text-sm font-semibold text-gray-400">No History Found</span>
                    <span class="text-[11px] text-gray-600 max-w-xs mx-auto">
                      Simulations results will appear here. Click <b>"Simulate Data"</b> above to generate test records.
                    </span>
                  </div>
                </div>
              </td>
            </tr>
          {:else}
            {#each mappings as item, i}
              <tr class="hover:bg-gray-800/40 transition-colors" in:fly={{ y: 10, duration: 250, delay: i * 20 }}>
                <td class="px-4 py-2.5 text-gray-500 font-mono text-xs border-r border-gray-800/30">
                  <div class="flex items-center gap-2">
                    <Calendar size={12} />
                    {formatDate(item.created_at)}
                  </div>
                </td>
                
                <td class="px-4 py-2.5 border-r border-gray-800/30">
                  <span class="px-2.5 py-1 rounded bg-blue-500/10 text-blue-400 border border-blue-500/20 text-[11px] font-mono font-semibold inline-flex items-center gap-2">
                    <Truck size={12} />
                    {item.container_number}
                  </span>
                </td>

                <td class="px-4 py-2.5 text-gray-400 font-mono text-xs border-r border-gray-800/30">
                  {item.box_id}
                </td>

                <td class="px-4 py-2.5 border-r border-gray-800/30">
                  <span class="text-white font-semibold tracking-wide text-xs">
                    {item.part_number}
                  </span>
                </td>

                <td class="px-4 py-2.5 text-gray-400 border-r border-gray-800/30">
                  <span class="text-xs">{item.part_name || '-'}</span>
                </td>

                <td class="px-4 py-2.5 text-center">
                  <span class="text-white font-mono bg-gray-800 px-2 py-1 rounded border border-gray-700 text-xs">
                    {item.quantity}
                  </span>
                </td>
              </tr>
            {/each}
          {/if}
        </tbody>
      </table>
    </div>

    <div class="px-4 py-2 border-t border-gray-800 bg-[#1F222A] flex justify-between items-center text-[11px] text-gray-500">
      <span>Showing {mappings.length} records</span>
      <span class="opacity-60">Auto-synced with Simulation Engine</span>
    </div>
  </div>
</div>

<style>
  .custom-scrollbar::-webkit-scrollbar { width: 6px; height: 6px; }
  .custom-scrollbar::-webkit-scrollbar-track { background: #15181E; }
  .custom-scrollbar::-webkit-scrollbar-thumb { background: #2b303b; border-radius: 3px; }
  .custom-scrollbar::-webkit-scrollbar-thumb:hover { background: #3e4452; }
</style>