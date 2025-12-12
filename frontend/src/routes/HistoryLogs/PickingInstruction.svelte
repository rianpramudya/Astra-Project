<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "../../lib/api";
  import { 
    Plus, CheckCircle, Clock, X, 
    FileText, MapPin, RefreshCw, Zap
  } from "lucide-svelte";
  import { fly } from 'svelte/transition';

  // --- Import UI Components ---
  import Button from "../../components/ui/Button.svelte";
  import Modal from "../../components/ui/Modal.svelte";
  import PageHeader from "../../components/ui/PageHeader.svelte";
  import Pagination from "../../components/ui/Pagination.svelte";
  import SearchBar from "../../components/ui/SearchBar.svelte";

  // --- Types ---
  interface PickingInstruction {
    id: string;
    instruction_code: string;
    picking_line_code?: string;
    picking_line_id?: string;
    part_number: string;
    part_name: string;
    quantity_target: number;
    quantity_picked: number;
    status: string; // Pending, In Progress, Completed
    priority: string; // Normal, High
    created_at: string;
  }

  // --- State ---
  let items: PickingInstruction[] = [];
  let pickingLinesMaster: any[] = []; 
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
    picking_line_id: "",
    part_number: "",
    part_name: "",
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
      const res = await api.getPickingInstructions();
      items = res || [];
    } catch (e) { console.error(e); } 
    finally { isLoading = false; }
  }

  async function loadMasterData() {
    try {
        const res = await api.getPickingLines();
        pickingLinesMaster = res || [];
    } catch(e) { console.error(e); }
  }

  // --- Actions ---
  function openCreateModal() {
      const randomCode = "PICK-" + Math.floor(1000 + Math.random() * 9000);
      formData = {
          instruction_code: randomCode,
          picking_line_id: "",
          part_number: "",
          part_name: "",
          quantity_target: 10,
          priority: "Normal",
          status: "Pending"
      };
      showModal = true;
  }

  async function handleSubmit() {
      isSubmitting = true;
      try {
          await api.createPickingInstruction(formData);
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
          await api.updatePickingStatus(id, newStatus);
          await loadData();
      } catch(e) { alert("Failed update status"); }
  }

  async function generateDummy() {
      isLoading = true;
      try { await api.generateDummyPicking(); await loadData(); } 
      catch(e: any) { alert(e.message); } 
      finally { isLoading = false; }
  }

  function handlePageChange(e: CustomEvent) {
    currentPage = e.detail;
  }

  function handleSearchInput() {
    currentPage = 1;
  }

  // --- Helpers ---
  function getStatusColor(status: string) {
      switch(status) {
          case 'Completed': return 'text-green-400 bg-green-400/10 border-green-400/20';
          case 'In Progress': return 'text-blue-400 bg-blue-400/10 border-blue-400/20';
          default: return 'text-yellow-400 bg-yellow-400/10 border-yellow-400/20';
      }
  }
</script>

<div class="flex flex-col h-[calc(100vh-80px)] bg-[#1e2128] font-sans text-gray-300 p-6 overflow-hidden">

  <PageHeader title="Picking Instructions" subtitle="Work Order Logs">
    <div slot="actions" class="flex gap-2">
        <Button variant="secondary" icon={Zap} on:click={generateDummy}>
            Generate Dummy
        </Button>
        <Button variant="secondary" icon={RefreshCw} on:click={loadData} isLoading={isLoading} />
    </div>
  </PageHeader>

  <div class="grid grid-cols-3 gap-6 mb-6">
      <div class="bg-[#15181E] border border-gray-800 rounded-xl p-4 flex items-center gap-4 shadow-lg">
          <div class="p-3 bg-blue-500/10 text-blue-400 rounded-lg"><FileText size={24}/></div>
          <div>
              <span class="text-xs text-gray-500 font-bold uppercase block">Total Instructions</span>
              <span class="text-2xl font-bold text-white">{items.length}</span>
          </div>
      </div>
      <div class="bg-[#15181E] border border-gray-800 rounded-xl p-4 flex items-center gap-4 shadow-lg">
          <div class="p-3 bg-yellow-500/10 text-yellow-400 rounded-lg"><Clock size={24}/></div>
          <div>
              <span class="text-xs text-gray-500 font-bold uppercase block">Pending / Active</span>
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
            placeholder="Search Instruction Code or Part Name..." 
            on:input={handleSearchInput}
        />
      </div>

      <Button 
        on:click={openCreateModal} 
        variant="primary" 
        icon={Plus}
      >
        Create Instruction
      </Button>
  </div>

  <div class="flex-1 bg-[#15181E] rounded-xl border border-gray-800 shadow-2xl overflow-hidden flex flex-col">
     <div class="overflow-x-auto custom-scrollbar flex-1">
        <table class="w-full text-left border-collapse">
            <thead class="bg-[#1F222A] text-gray-500 text-xs uppercase tracking-wider sticky top-0 z-10 font-bold">
                <tr>
                    <th class="p-4 border-b border-gray-800">Date</th>
                    <th class="p-4 border-b border-gray-800">Code</th>
                    <th class="p-4 border-b border-gray-800">Location (Line)</th>
                    <th class="p-4 border-b border-gray-800">Part Details</th>
                    <th class="p-4 border-b border-gray-800 text-center">Qty</th>
                    <th class="p-4 border-b border-gray-800">Priority</th>
                    <th class="p-4 border-b border-gray-800">Status</th>
                    <th class="p-4 border-b border-gray-800 text-center">Action</th>
                </tr>
            </thead>
            <tbody class="divide-y divide-gray-800 text-sm">
                {#if isLoading && items.length === 0}
                    <tr><td colspan="8" class="p-8 text-center text-gray-500 animate-pulse">Loading data...</td></tr>
                {:else if filteredItems.length === 0}
                    <tr><td colspan="8" class="p-8 text-center text-gray-500">No instructions found.</td></tr>
                {:else}
                    {#each paginatedItems as item, i (item.id)}
                        <tr class="hover:bg-gray-800/40 transition-colors" in:fly={{ y: 10, delay: i * 20 }}>
                            <td class="p-4 text-gray-500 text-xs font-mono">{new Date(item.created_at).toLocaleDateString()}</td>
                            <td class="p-4 font-bold text-white font-mono text-xs">{item.instruction_code}</td>
                            <td class="p-4">
                                <span class="flex items-center gap-2 text-gray-300 text-xs">
                                    <MapPin size={12} class="text-blue-500"/>
                                    {item.picking_line_code || "Unassigned"}
                                </span>
                            </td>
                            <td class="p-4">
                                <div class="flex flex-col">
                                    <span class="text-white font-bold text-xs">{item.part_name}</span>
                                    <span class="text-gray-500 text-[10px]">{item.part_number}</span>
                                </div>
                            </td>
                            <td class="p-4 text-center">
                                <span class="text-gray-300 font-mono text-xs">{item.quantity_picked} / <span class="text-white font-bold">{item.quantity_target}</span></span>
                            </td>
                            <td class="p-4">
                                {#if item.priority === 'High'}
                                    <span class="text-[10px] font-bold text-red-400 bg-red-400/10 px-2 py-0.5 rounded border border-red-400/20">HIGH</span>
                                {:else}
                                    <span class="text-[10px] font-bold text-gray-400 bg-gray-700 px-2 py-0.5 rounded">NORMAL</span>
                                {/if}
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
                                        Done
                                    </button>
                                {:else}
                                    <span class="text-gray-600 text-[10px] italic">Archived</span>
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
    title="Create Work Order"
    width="500px"
    isLoading={isSubmitting}
    saveLabel="Create Order"
    on:close={() => showModal = false}
    on:save={handleSubmit}
  >
      <form class="space-y-4">
          <div>
              <label for="instruction_code" class="block text-xs font-bold text-gray-400 mb-1">Instruction Code</label>
              <input id="instruction_code" bind:value={formData.instruction_code} type="text" class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-white outline-none focus:border-blue-500 transition-colors"/>
          </div>

          <div>
              <label for="picking_line" class="block text-xs font-bold text-gray-400 mb-1">Picking Line (Location)</label>
              <select id="picking_line" bind:value={formData.picking_line_id} class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-white outline-none focus:border-blue-500 transition-colors">
                  <option value="">-- Select Line --</option>
                  {#each pickingLinesMaster as line}
                      <option value={line.id}>{line.code} ({line.category})</option>
                  {/each}
              </select>
          </div>

          <div class="grid grid-cols-2 gap-4">
              <div>
                  <label for="part_name" class="block text-xs font-bold text-gray-400 mb-1">Part Name</label>
                  <input id="part_name" bind:value={formData.part_name} type="text" placeholder="e.g. Bumper" class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-white outline-none focus:border-blue-500 transition-colors"/>
              </div>
              <div>
                  <label for="part_number" class="block text-xs font-bold text-gray-400 mb-1">Part Number</label>
                  <input id="part_number" bind:value={formData.part_number} type="text" placeholder="e.g. 123-ABC" class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-white outline-none focus:border-blue-500 transition-colors"/>
              </div>
          </div>

          <div class="grid grid-cols-2 gap-4">
              <div>
                  <label for="quantity" class="block text-xs font-bold text-gray-400 mb-1">Quantity</label>
                  <input id="quantity" bind:value={formData.quantity_target} type="number" min="1" class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-white outline-none focus:border-blue-500 transition-colors"/>
              </div>
              <div>
                  <label for="priority" class="block text-xs font-bold text-gray-400 mb-1">Priority</label>
                  <select id="priority" bind:value={formData.priority} class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-white outline-none focus:border-blue-500 transition-colors">
                      <option value="Normal">Normal</option>
                      <option value="High">High</option>
                  </select>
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