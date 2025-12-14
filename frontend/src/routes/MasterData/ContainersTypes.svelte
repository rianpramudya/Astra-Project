<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "../../lib/api";
  import { Plus, Trash2, Edit2, Container, Ruler } from "lucide-svelte";

  // --- Import UI Components ---
  import Button from "../../components/ui/Button.svelte";
  import Modal from "../../components/ui/Modal.svelte";
  import PageHeader from "../../components/ui/PageHeader.svelte";
  import Pagination from "../../components/ui/Pagination.svelte";
  import SearchBar from "../../components/ui/SearchBar.svelte";

  // --- Types ---
  interface ContainerData {
    id?: string;
    code: string;
    type: string;
    inner_length: number;
    inner_width: number;
    inner_height: number;
    outer_length: number;
    outer_width: number;
    outer_height: number;
    max_weight?: number;
    status: string;
  }

  // --- State ---
  let containers: ContainerData[] = [];
  let isLoading = false;
  let isSaving = false;
  let showModal = false;
  let isEditing = false;
  let searchTerm = "";

  // Pagination
  let currentPage = 1;
  let itemsPerPage = 10;

  // Form State
  let form: ContainerData = {
    code: "",
    type: "40ft",
    inner_length: 0,
    inner_width: 0,
    inner_height: 0,
    outer_length: 0,
    outer_width: 0,
    outer_height: 0,
    status: "empty",
  };

  onMount(() => {
    loadData();
  });

  async function loadData() {
    isLoading = true;
    try {
      // PERBAIKAN: Gunakan mode="master" untuk performa lebih cepat
      // Parameter: search, status_filter, mode
      const res = await api.getContainers("", "All", "master");
      containers = res;
    } catch (e) {
      console.error("Failed to load containers:", e);
    } finally {
      isLoading = false;
    }
  }

  function resetForm() {
    form = {
      code: "",
      type: "40ft",
      inner_length: 0,
      inner_width: 0,
      inner_height: 0,
      outer_length: 0,
      outer_width: 0,
      outer_height: 0,
      status: "empty",
    };
    isEditing = false;
  }

  async function handleSubmit() {
    isSaving = true;
    try {
      const payload = {
        ...form,
        inner_length: Number(form.inner_length),
        inner_width: Number(form.inner_width),
        inner_height: Number(form.inner_height),
        outer_length: Number(form.outer_length),
        outer_width: Number(form.outer_width),
        outer_height: Number(form.outer_height),
      };

      if (isEditing && form.id) {
        await api.updateContainer(form.id, payload);
      } else {
        await api.createContainer(payload);
      }
      showModal = false;
      loadData();
    } catch (e: any) {
      alert("Error: " + (e.message || "Server Error"));
    } finally {
      isSaving = false;
    }
  }

  function handleEdit(item: ContainerData) {
    form = { ...item };
    isEditing = true;
    showModal = true;
  }

  async function handleDelete(id: string) {
    if (!confirm("Hapus container ini?")) return;
    try {
      await api.deleteContainer(id);
      loadData();
    } catch (e: any) {
      alert("Error: " + e.message);
    }
  }

  function handlePageChange(e: CustomEvent) {
    currentPage = e.detail;
  }

  function handleSearchInput(e: Event) {
    currentPage = 1;
  }

  // --- Reactive Helpers ---
  $: filteredItems = containers.filter((c) =>
    c.code.toLowerCase().includes(searchTerm.toLowerCase())
  );
  $: totalPages = Math.ceil(filteredItems.length / itemsPerPage);
  $: paginatedItems = filteredItems.slice(
    (currentPage - 1) * itemsPerPage,
    currentPage * itemsPerPage
  );
</script>

<div class="flex flex-col h-[calc(100vh-80px)] space-y-4 font-sans p-1">
  <PageHeader title="Master Container" subtitle="Manage Container Types">
    <div slot="actions" class="flex gap-3">
      <SearchBar
        bind:value={searchTerm}
        placeholder="Search..."
        on:input={handleSearchInput}
      />
      <Button
        on:click={() => {
          resetForm();
          showModal = true;
        }}
        variant="primary"
        icon={Plus}
      >
        Add Container
      </Button>
    </div>
  </PageHeader>

  <div
    class="flex-1 bg-[#1e1e2d] rounded-xl border border-gray-700 overflow-hidden flex flex-col shadow-2xl relative"
  >
    <div
      class="grid grid-cols-[50px_1.5fr_3fr_3fr_80px] bg-[#2b2b40] text-[11px] font-bold text-gray-400 uppercase tracking-wider border-b border-gray-600 sticky top-0 z-10"
    >
      <div
        class="p-3 border-r border-gray-600/30 flex items-center justify-center"
      >
        No
      </div>
      <div class="p-3 border-r border-gray-600/30 flex items-center">
        Container Type
      </div>

      <div class="flex flex-col border-r border-gray-600/30">
        <div
          class="border-b border-gray-600/30 p-1 text-center bg-[#252536] text-gray-300"
        >
          Inner Dimensions (m)
        </div>
        <div class="grid grid-cols-3 h-full divide-x divide-gray-600/30">
          <div class="p-2 text-center">Length</div>
          <div class="p-2 text-center">Width</div>
          <div class="p-2 text-center">Height</div>
        </div>
      </div>

      <div class="flex flex-col border-r border-gray-600/30">
        <div
          class="border-b border-gray-600/30 p-1 text-center bg-[#252536] text-gray-300"
        >
          Outer Dimensions (m)
        </div>
        <div class="grid grid-cols-3 h-full divide-x divide-gray-600/30">
          <div class="p-2 text-center">Length</div>
          <div class="p-2 text-center">Width</div>
          <div class="p-2 text-center">Height</div>
        </div>
      </div>

      <div class="p-3 text-center">Action</div>
    </div>

    <div class="overflow-y-auto flex-1 custom-scrollbar">
      {#if isLoading}
        <div
          class="flex items-center justify-center h-full text-gray-500 text-xs"
        >
          Loading...
        </div>
      {:else if paginatedItems.length === 0}
        <div
          class="flex items-center justify-center h-full text-gray-600 text-sm gap-2"
        >
          <Container size={32} /> No containers found
        </div>
      {:else}
        {#each paginatedItems as item, i (item.id)}
          <div
            class="grid grid-cols-[50px_1.5fr_3fr_3fr_80px] border-b border-gray-700/50 hover:bg-[#2b2b40] transition-colors text-xs text-gray-300 min-h-[44px] items-center"
          >
            <div
              class="p-3 text-center text-gray-500 border-r border-gray-700/50"
            >
              {(currentPage - 1) * itemsPerPage + i + 1}
            </div>
            <div class="p-3 font-bold text-white border-r border-gray-700/50">
              {item.code}
            </div>

            <div
              class="grid grid-cols-3 h-full divide-x divide-gray-700/50 border-r border-gray-700/50 font-mono text-gray-400"
            >
              <div class="flex items-center justify-center">
                {item.inner_length}
              </div>
              <div class="flex items-center justify-center">
                {item.inner_width}
              </div>
              <div class="flex items-center justify-center">
                {item.inner_height}
              </div>
            </div>

            <div
              class="grid grid-cols-3 h-full divide-x divide-gray-700/50 border-r border-gray-700/50 font-mono text-white font-medium bg-[#2b2b40]/30"
            >
              <div class="flex items-center justify-center">
                {item.outer_length}
              </div>
              <div class="flex items-center justify-center">
                {item.outer_width}
              </div>
              <div class="flex items-center justify-center">
                {item.outer_height}
              </div>
            </div>

            <div class="p-2 flex items-center justify-center gap-2">
              <button
                on:click={() => handleEdit(item)}
                class="text-gray-500 hover:text-white transition-colors"
                ><Edit2 size={14} /></button
              >
              <button
                on:click={() => item.id && handleDelete(item.id)}
                class="text-gray-500 hover:text-red-500 transition-colors"
                ><Trash2 size={14} /></button
              >
            </div>
          </div>
        {/each}
      {/if}
    </div>

    <Pagination
      {currentPage}
      {totalPages}
      totalItems={filteredItems.length}
      {itemsPerPage}
      on:change={handlePageChange}
    />
  </div>
</div>

{#if showModal}
  <Modal
    title={isEditing ? "Edit Container" : "New Container"}
    width="600px"
    isLoading={isSaving}
    saveLabel={isEditing ? "Update" : "Save Container"}
    on:close={() => (showModal = false)}
    on:save={handleSubmit}
  >
    <form class="space-y-6">
      <div class="space-y-1">
        <label class="text-xs text-gray-400 font-bold uppercase"
          >Container Type</label
        >
        <input
          bind:value={form.code}
          class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2.5 text-white focus:border-white outline-none transition-colors"
          placeholder="e.g. 40 HC"
          required
        />
      </div>

      <div class="space-y-2">
        <h4
          class="text-xs font-bold text-gray-500 uppercase border-b border-gray-700 pb-1 flex items-center gap-2"
        >
          <Ruler size={12} /> Inner Dimensions (m)
        </h4>
        <div class="grid grid-cols-3 gap-3">
          <div>
            <label class="text-[10px] text-gray-600 block">Length</label><input
              type="number"
              step="0.01"
              bind:value={form.inner_length}
              class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-white text-right font-mono outline-none focus:border-gray-500"
            />
          </div>
          <div>
            <label class="text-[10px] text-gray-600 block">Width</label><input
              type="number"
              step="0.01"
              bind:value={form.inner_width}
              class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-white text-right font-mono outline-none focus:border-gray-500"
            />
          </div>
          <div>
            <label class="text-[10px] text-gray-600 block">Height</label><input
              type="number"
              step="0.01"
              bind:value={form.inner_height}
              class="w-full bg-[#2b2b40] border border-gray-600 rounded p-2 text-white text-right font-mono outline-none focus:border-gray-500"
            />
          </div>
        </div>
      </div>

      <div class="space-y-2">
        <h4
          class="text-xs font-bold text-white uppercase border-b border-gray-700 pb-1 flex items-center gap-2"
        >
          <Container size={12} /> Outer Dimensions (m)
        </h4>
        <div class="grid grid-cols-3 gap-3">
          <div>
            <label class="text-[10px] text-gray-600 block">Length</label><input
              type="number"
              step="0.01"
              bind:value={form.outer_length}
              class="w-full bg-[#151521] border border-gray-600 rounded p-2 text-white text-right font-mono font-bold outline-none focus:border-gray-500"
            />
          </div>
          <div>
            <label class="text-[10px] text-gray-600 block">Width</label><input
              type="number"
              step="0.01"
              bind:value={form.outer_width}
              class="w-full bg-[#151521] border border-gray-600 rounded p-2 text-white text-right font-mono font-bold outline-none focus:border-gray-500"
            />
          </div>
          <div>
            <label class="text-[10px] text-gray-600 block">Height</label><input
              type="number"
              step="0.01"
              bind:value={form.outer_height}
              class="w-full bg-[#151521] border border-gray-600 rounded p-2 text-white text-right font-mono font-bold outline-none focus:border-gray-500"
            />
          </div>
        </div>
      </div>
    </form>
  </Modal>
{/if}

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
</style>
