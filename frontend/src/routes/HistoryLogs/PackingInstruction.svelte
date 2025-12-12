<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "../../lib/api";
  import { 
    Plus, CheckCircle, Clock, X, Box, RefreshCw, Zap, MapPin, Package
  } from "lucide-svelte";
  import { fly, fade } from 'svelte/transition';

  // --- Import UI Components ---
  import Button from "../../components/ui/Button.svelte";
  import Modal from "../../components/ui/Modal.svelte";
  import PageHeader from "../../components/ui/PageHeader.svelte";
  import Pagination from "../../components/ui/Pagination.svelte";
  import SearchBar from "../../components/ui/SearchBar.svelte";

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
  let packingLinesMaster: any[] = []; 
  let isLoading = false;
  let showModal = false;
  let isSubmitting = false;
  let searchTerm = "";

  // Pagination
  let currentPage = 1;
  let itemsPerPage = 10;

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

  // --- Computed Stats & Pagination ---
  $: pendingCount = items.filter(i => i.status !== 'Completed').length;
  $: completedCount = items.filter(i => i.status === 'Completed').length;
  
  $: filteredItems = items.filter(i => 
      i.instruction_code.toLowerCase().includes(searchTerm.toLowerCase()) ||
      i.part_name.toLowerCase().includes(searchTerm.toLowerCase())
  );

  $: totalPages = Math.ceil(filteredItems.length / itemsPerPage);
  $: paginatedItems = filteredItems.slice(
      (currentPage - 1) * itemsPerPage, 
      currentPage * itemsPerPage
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
      } catch(e: any) {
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
      catch(e: any) { alert(e.message); } 
      finally { isLoading = false; }
  }

  async function handleDelete(id: string) {
      if(!confirm("Delete this instruction?")) return;
      try { await api.deletePackingInstruction(id); loadData(); } catch(e) {}
  }

  function handlePageChange(e: CustomEvent) {
    currentPage = e.detail;
  }

  function handleSearchInput() {
    currentPage = 1;
  }

  function getStatusColor(status: string) {
      switch(status) {
          case 'Completed': return 'text-green-400 bg-green-400/10 border-green-400/20';
          case 'Packing': return 'text-blue-400 bg-blue-400/10 border-blue-400/20';
          default: return 'text-yellow-400 bg-yellow-400/10 border-yellow-400/20';
      }
  }
</script>

<div class="flex flex-col h-[calc(100vh-80px)] bg-[#1e2128] font-sans text-gray-300 p-6 overflow-hidden">

  <PageHeader title="Packing Instructions" subtitle="Packaging Work Orders">
    <div slot="actions" class="flex gap-2">
        <Button variant="secondary" icon={Zap} on:click={generateDummy}>
            Generate Dummy
        </Button>
        <Button variant="secondary" icon={RefreshCw} on:click={loadData} isLoading={isLoading} />
    </div>
  </PageHeader>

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
      <div class="w-96">
        <SearchBar 
            bind:value={searchTerm} 
            placeholder="Search Order Code or Item..." 
            on:input={handleSearchInput}
        />
      </div>

      <Button 
        on:click={openCreateModal} 
        variant="primary" 
        icon={Plus}
      >
        Create Order
      </Button>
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
                    {#each paginatedItems as item, i (item.id)}
                        <tr class="hover:bg-gray-800/40 transition-colors group" in:fly={{ y: 10, delay: i * 20 }}>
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

     <Pagination 
        currentPage={currentPage}
        totalPages={totalPages}
        totalItems={filteredItems.length}
        itemsPerPage={itemsPerPage}
        on:change={handlePageChange}
     />
  </div>
</div>

{#if showModal}
  <Modal 
    title="Create Packing Order"
    width="500px"
    isLoading={isSubmitting}
    saveLabel="Create Order"
    on:close={() => showModal = false}
    on:save={handleSubmit}
  >
      <form class="space-y-4">
          <div>
              <label for="order_code" class="block text-xs font-bold text-gray-400 mb-1">Order Code</label>
              <input id="order_code" bind:value={formData.instruction_code} type="text" class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-white outline-none focus:border-blue-500 transition-colors"/>
          </div>

          <div>
              <label for="packing_line" class="block text-xs font-bold text-gray-400 mb-1">Packing Line (Location)</label>
              <select id="packing_line" bind:value={formData.packing_line_id} class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-white outline-none focus:border-blue-500 transition-colors">
                  <option value="">-- Select Line --</option>
                  {#each packingLinesMaster as line}
                      <option value={line.id}>{line.code} ({line.category})</option>
                  {/each}
              </select>
          </div>

          <div class="grid grid-cols-2 gap-4">
              <div>
                  <label for="part_name" class="block text-xs font-bold text-gray-400 mb-1">Item Name</label>
                  <input id="part_name" bind:value={formData.part_name} type="text" placeholder="e.g. Engine Kit" class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-white outline-none focus:border-blue-500 transition-colors"/>
              </div>
              <div>
                  <label for="part_number" class="block text-xs font-bold text-gray-400 mb-1">Item No / SKU</label>
                  <input id="part_number" bind:value={formData.part_number} type="text" placeholder="e.g. ENG-001" class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-white outline-none focus:border-blue-500 transition-colors"/>
              </div>
          </div>

          <div class="grid grid-cols-2 gap-4">
              <div>
                  <label for="box_type" class="block text-xs font-bold text-gray-400 mb-1">Box / Package Type</label>
                  <input id="box_type" bind:value={formData.box_type} type="text" placeholder="e.g. Carton A" class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-white outline-none focus:border-blue-500 transition-colors"/>
              </div>
              <div>
                  <label for="qty" class="block text-xs font-bold text-gray-400 mb-1">Quantity</label>
                  <input id="qty" bind:value={formData.quantity_target} type="number" min="1" class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-white outline-none focus:border-blue-500 transition-colors"/>
              </div>
          </div>
      </form>
  </Modal>
{/if}

<style>
  .custom-scrollbar::-webkit-scrollbar { width: 6px; }
  .custom-scrollbar::-webkit-scrollbar-track { background: #1e1e2d; }
  .custom-scrollbar::-webkit-scrollbar-thumb { background: #3e3e52; border-radius: 3px; }
</style>