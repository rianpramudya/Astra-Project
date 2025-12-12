<script>
  import { onMount } from "svelte";
  import { api } from "../lib/api";
  import { fly } from "svelte/transition";
  
  // Import Icons
  import { 
    Download, FileSpreadsheet, RefreshCw, Upload, Calculator
  } from "lucide-svelte";

  // --- Import UI Components Baru ---
  import PageHeader from "../components/ui/PageHeader.svelte";
  import Button from "../components/ui/Button.svelte";
  import SearchBar from "../components/ui/SearchBar.svelte";
  import Pagination from "../components/ui/Pagination.svelte";
  import Modal from "../components/ui/Modal.svelte";

  // --- State Variables ---
  let headers = [];
  let isLoading = false;
  let searchTerm = "";
  
  // Pagination State
  let currentPage = 1;
  const itemsPerPage = 10;

  // Modal State
  let showUploadModal = false;
  let isUploading = false;

  // Statistik Mockup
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
      calculateStats();
    } catch (e) {
      console.error("Failed to load headers:", e);
    } finally {
      isLoading = false;
    }
  }

  function calculateStats() {
      stats.totalHeader = headers.length;
      stats.totalItem = headers.reduce((acc, curr) => acc + (curr.total_items || 0), 0);
      stats.totalPcs = headers.reduce((acc, curr) => acc + (curr.total_pcs || 0), 0);
      const uniqueDest = new Set(headers.map(h => h.destination));
      stats.destCode = uniqueDest.size;
  }

  // Format Tanggal
  function formatDate(dateString) {
    if (!dateString) return "-";
    const d = new Date(dateString);
    return d.toLocaleDateString("en-GB", { day: '2-digit', month: '2-digit', year: 'numeric' });
  }

  // --- Reactive Logic ---

  // 1. Filter Data
  $: filteredHeaders = headers.filter(h => 
    (h.header_id || "").toLowerCase().includes(searchTerm.toLowerCase()) || 
    (h.destination || "").toLowerCase().includes(searchTerm.toLowerCase())
  );

  // 2. Reset halaman jika search berubah
  $: if(searchTerm !== null) { currentPage = 1; }

  // 3. Logic Pagination (Slicing Data)
  $: totalPages = Math.ceil(filteredHeaders.length / itemsPerPage);
  $: paginatedHeaders = filteredHeaders.slice(
      (currentPage - 1) * itemsPerPage, 
      currentPage * itemsPerPage
  );

  // Handler Pagination
  function handlePageChange(event) {
      currentPage = event.detail;
  }

  // Handler Upload (Simulasi)
  async function handleUpload() {
      isUploading = true;
      // Simulasi delay API
      await new Promise(r => setTimeout(r, 1500));
      isUploading = false;
      showUploadModal = false;
      loadData(); // Reload data setelah upload
  }
</script>

<div class="flex flex-col h-[calc(100vh-80px)] font-sans space-y-6 p-2">
  
  <!-- 1. Implementasi PageHeader -->
  <PageHeader title="Header" subtitle="Manage Shipment Manifests">
      <div slot="actions">
          <Button 
            variant="secondary" 
            size="sm" 
            icon={RefreshCw} 
            on:click={loadData} 
            isLoading={isLoading}
          >
            Refresh
          </Button>
      </div>
  </PageHeader>

  <!-- Stats Grid (Tetap dipertahankan layoutnya) -->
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

  <!-- Action Bar -->
  <div class="flex flex-col md:flex-row justify-between items-center gap-4 bg-[#15151a] p-2 rounded-xl border border-gray-800">
      
      <div class="flex gap-3 flex-1 w-full md:w-auto items-center">
          <!-- 2. Implementasi SearchBar -->
          <SearchBar 
            bind:value={searchTerm} 
            placeholder="Search Header ID or Destination..." 
          />
          
          <select class="bg-[#2b2b40] border border-gray-600 text-gray-300 text-sm rounded-lg px-4 py-2.5 outline-none focus:border-white cursor-pointer h-[42px]">
              <option>All Destination</option>
              <option>Port of Manila</option>
              <option>Toyota Thailand</option>
          </select>
      </div>

      <div class="flex gap-2 w-full md:w-auto overflow-x-auto items-center">
          <!-- 3. Implementasi Button -->
          <Button variant="secondary" size="sm">
              View Rejected Part
          </Button>
          
          <Button variant="secondary" size="sm" icon={FileSpreadsheet} on:click={() => showUploadModal = true}>
              Upload Header
          </Button>

          <Button variant="secondary" size="sm" icon={Download}>
              Download
          </Button>

          <Button variant="primary" size="sm" icon={Calculator}>
              Calculate
          </Button>
      </div>
  </div>

  <!-- Table Container -->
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
                <span>No shipment headers found.</span>
             </div>
        {:else}
            <!-- Menggunakan paginatedHeaders bukan filteredHeaders -->
            {#each paginatedHeaders as item, i}
             <div in:fly={{ y: 10, delay: i*30 }} class="grid grid-cols-[50px_1.5fr_2fr_1.5fr_1fr_1.5fr] border-b border-gray-700/50 hover:bg-[#252536] transition-colors text-xs text-gray-300 min-h-[50px] items-center group cursor-pointer">
                
                <div class="p-4 border-r border-gray-700/50 text-gray-500 font-mono text-center">
                    {(currentPage - 1) * itemsPerPage + i + 1}
                </div>
                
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

     <!-- 4. Implementasi Pagination -->
     <Pagination 
        {currentPage}
        {totalPages}
        totalItems={filteredHeaders.length}
        {itemsPerPage}
        on:change={handlePageChange}
     />
  </div>
</div>

<!-- 5. Implementasi Modal (Contoh untuk Upload) -->
{#if showUploadModal}
    <Modal 
        title="Upload Shipment Header" 
        width="500px" 
        isLoading={isUploading}
        saveLabel="Upload"
        on:close={() => showUploadModal = false}
        on:save={handleUpload}
    >
        <div class="flex flex-col items-center justify-center border-2 border-dashed border-gray-600 rounded-xl p-10 bg-[#15151a] hover:bg-[#1a1a20] transition-colors cursor-pointer group">
            <Upload size={40} class="text-gray-500 group-hover:text-white transition-colors mb-3"/>
            <p class="text-sm text-gray-400 font-medium">Drag & Drop excel file here</p>
            <p class="text-xs text-gray-600 mt-1">or click to browse</p>
        </div>
        <div class="text-xs text-gray-500 mt-2">
            Supported formats: .xlsx, .csv
        </div>
    </Modal>
{/if}

<style>
  .custom-scrollbar::-webkit-scrollbar { width: 6px; }
  .custom-scrollbar::-webkit-scrollbar-track { background: #1e1e2d; }
  .custom-scrollbar::-webkit-scrollbar-thumb { background: #3e3e52; border-radius: 3px; }
  .custom-scrollbar::-webkit-scrollbar-thumb:hover { background: #555570; }
</style>
