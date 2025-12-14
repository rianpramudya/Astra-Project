<script lang="ts">
  import { onMount } from "svelte";
  // FIX PATH IMPORT: dari ../../ menjadi ../ karena file ini ada di src/routes/
  import { api } from "../lib/api";
  import { Plus, Trash2, Edit2, Package, Cuboid, Scale } from "lucide-svelte";

  // FIX PATH IMPORT: dari ../../ menjadi ../
  import Button from "../components/ui/Button.svelte";
  import Modal from "../components/ui/Modal.svelte";
  import PageHeader from "../components/ui/PageHeader.svelte";
  import Pagination from "../components/ui/Pagination.svelte";
  import SearchBar from "../components/ui/SearchBar.svelte";

  // --- Types ---
  interface ShippingBox {
    id?: string;
    box_code: string; // Kunci penting untuk mapping
    name: string;
    length: number;
    width: number;
    height: number;
    max_weight?: number;
    color_hex?: string;
    type?: string;
  }

  // --- State ---
  let boxes: ShippingBox[] = [];
  let isLoading = false;
  let isSaving = false;
  let showModal = false;
  let isEditing = false;
  let searchTerm = "";

  // Pagination
  let currentPage = 1;
  let itemsPerPage = 10;

  // Form Default
  let form: ShippingBox = {
    box_code: "",
    name: "",
    length: 0,
    width: 0,
    height: 0,
    max_weight: 0,
    color_hex: "#3b82f6", // Default Blue
    type: "Standard",
  };

  onMount(() => {
    loadData();
  });

  async function loadData() {
    isLoading = true;
    try {
      const res = await api.getBoxes();
      boxes = res || [];
    } catch (e) {
      console.error("Failed to load boxes:", e);
    } finally {
      isLoading = false;
    }
  }

  function resetForm() {
    form = {
      box_code: "",
      name: "",
      length: 0,
      width: 0,
      height: 0,
      max_weight: 0,
      color_hex: "#3b82f6",
      type: "Standard",
    };
    isEditing = false;
  }

  async function handleSubmit() {
    isSaving = true;
    try {
      // Validasi sederhana
      if (
        !form.box_code ||
        form.length <= 0 ||
        form.width <= 0 ||
        form.height <= 0
      ) {
        alert("Mohon lengkapi kode box dan dimensi (P x L x T) dengan benar.");
        isSaving = false;
        return;
      }

      if (isEditing && form.id) {
        await api.updateBox(form.id, form);
      } else {
        await api.createBox(form);
      }
      showModal = false;
      loadData();
    } catch (e: any) {
      alert("Gagal menyimpan box: " + (e.message || "Server Error"));
    } finally {
      isSaving = false;
    }
  }

  function handleEdit(box: ShippingBox) {
    form = { ...box };
    isEditing = true;
    showModal = true;
  }

  async function handleDelete(id: string) {
    if (
      !confirm(
        "Hapus Box ini? Jika box ini digunakan dalam Segment Pattern, pattern tersebut mungkin akan error."
      )
    )
      return;
    try {
      await api.deleteBox(id);
      loadData();
    } catch (e: any) {
      alert("Gagal menghapus: " + e.message);
    }
  }

  // --- Helpers ---
  // Menghitung volume dalam m3 untuk display
  const getVolume = (l: number, w: number, h: number) =>
    ((l * w * h) / 1000000000).toFixed(4); // asumsi input mm

  // --- Filtering ---
  $: filteredBoxes = boxes.filter(
    (b) =>
      b.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      b.box_code.toLowerCase().includes(searchTerm.toLowerCase())
  );

  $: totalPages = Math.ceil(filteredBoxes.length / itemsPerPage);
  $: paginatedItems = filteredBoxes.slice(
    (currentPage - 1) * itemsPerPage,
    currentPage * itemsPerPage
  );
</script>

<div class="flex flex-col h-[calc(100vh-80px)] space-y-4 font-sans p-1">
  <PageHeader title="Master Data" subtitle="Shipping Box Registry">
    <div slot="actions" class="flex gap-3">
      <SearchBar bind:value={searchTerm} placeholder="Search boxes..." />
      <Button
        on:click={() => {
          resetForm();
          showModal = true;
        }}
        variant="primary"
        icon={Plus}
      >
        Add Box
      </Button>
    </div>
  </PageHeader>

  <div
    class="flex-1 bg-[#1e1e2d] rounded-xl border border-gray-700 overflow-hidden flex flex-col shadow-2xl"
  >
    <div
      class="grid grid-cols-[80px_1fr_1fr_150px_100px_100px] bg-[#2b2b40] text-[11px] font-bold text-gray-400 uppercase tracking-wider border-b border-gray-600 sticky top-0 z-10 p-3"
    >
      <div class="flex items-center">Color</div>
      <div class="flex items-center">Box Name</div>
      <div class="flex items-center">Code (ID)</div>
      <div class="flex items-center gap-1">
        <Cuboid size={12} /> Dimensions (mm)
      </div>
      <div class="flex items-center gap-1"><Scale size={12} /> Weight</div>
      <div class="text-right">Action</div>
    </div>

    <div class="overflow-y-auto flex-1 custom-scrollbar">
      {#if isLoading}
        <div
          class="flex flex-col items-center justify-center h-full text-gray-500 gap-2"
        >
          <div
            class="animate-spin rounded-full h-8 w-8 border-b-2 border-white"
          ></div>
          <span class="text-xs">Loading Boxes...</span>
        </div>
      {:else if filteredBoxes.length === 0}
        <div
          class="flex flex-col items-center justify-center h-full text-gray-600 gap-2 opacity-50"
        >
          <Package size={40} />
          <span class="text-sm">No boxes registered yet.</span>
        </div>
      {:else}
        {#each paginatedItems as item (item.id)}
          <div
            class="grid grid-cols-[80px_1fr_1fr_150px_100px_100px] border-b border-gray-700/50 hover:bg-[#2b2b40] transition-colors text-xs text-gray-300 min-h-[50px] items-center p-3"
          >
            <div>
              <div
                class="w-8 h-8 rounded border border-gray-500 shadow-sm"
                style="background-color: {item.color_hex || '#3b82f6'};"
              ></div>
            </div>

            <div class="font-bold text-white text-sm">{item.name}</div>

            <div
              class="font-mono text-blue-400 bg-blue-900/20 px-2 py-1 rounded w-fit border border-blue-900/50"
            >
              {item.box_code}
            </div>

            <div class="flex flex-col">
              <span class="font-mono text-white"
                >{item.length} x {item.width} x {item.height}</span
              >
              <span class="text-[10px] text-gray-500"
                >Vol: {getVolume(item.length, item.width, item.height)} m³</span
              >
            </div>

            <div class="text-gray-400">
              {item.max_weight ? `${item.max_weight} kg` : "-"}
            </div>

            <div class="flex items-center justify-end gap-2">
              <button
                on:click={() => handleEdit(item)}
                class="p-1.5 rounded hover:bg-blue-600/20 text-gray-500 hover:text-blue-400 transition-all"
              >
                <Edit2 size={16} />
              </button>
              <button
                on:click={() => item.id && handleDelete(item.id)}
                class="p-1.5 rounded hover:bg-red-600/20 text-gray-500 hover:text-red-400 transition-all"
              >
                <Trash2 size={16} />
              </button>
            </div>
          </div>
        {/each}
      {/if}
    </div>

    <Pagination
      {currentPage}
      {totalPages}
      totalItems={filteredBoxes.length}
      {itemsPerPage}
      on:change={(e) => (currentPage = e.detail)}
    />
  </div>
</div>

{#if showModal}
  <Modal
    title={isEditing ? "Edit Shipping Box" : "Register New Box"}
    width="500px"
    isLoading={isSaving}
    saveLabel="Save Box"
    on:close={() => (showModal = false)}
    on:save={handleSubmit}
  >
    <form class="space-y-4">
      <div class="grid grid-cols-2 gap-4">
        <div class="space-y-1">
          <label class="text-xs text-gray-400 uppercase font-bold"
            >Box Name</label
          >
          <input
            bind:value={form.name}
            class="input-dark"
            placeholder="e.g. Small Parts Box"
            required
          />
        </div>
        <div class="space-y-1">
          <label class="text-xs text-gray-400 uppercase font-bold"
            >Box Code (ID)</label
          >
          <input
            bind:value={form.box_code}
            class="input-dark font-mono text-yellow-400"
            placeholder="e.g. BX-01"
            required
          />
          <p class="text-[9px] text-gray-500">Used in Segment Config</p>
        </div>
      </div>

      <div class="bg-[#151521] p-3 rounded border border-gray-700">
        <label
          class="text-xs text-gray-400 uppercase font-bold flex items-center gap-2 mb-2"
        >
          <Cuboid size={14} class="text-blue-500" /> Dimensions (mm)
        </label>
        <div class="grid grid-cols-3 gap-3">
          <div class="space-y-1">
            <span class="text-[10px] text-gray-500 uppercase">Length</span>
            <input
              type="number"
              bind:value={form.length}
              class="input-dark text-right"
              placeholder="0"
            />
          </div>
          <div class="space-y-1">
            <span class="text-[10px] text-gray-500 uppercase">Width</span>
            <input
              type="number"
              bind:value={form.width}
              class="input-dark text-right"
              placeholder="0"
            />
          </div>
          <div class="space-y-1">
            <span class="text-[10px] text-gray-500 uppercase">Height</span>
            <input
              type="number"
              bind:value={form.height}
              class="input-dark text-right"
              placeholder="0"
            />
          </div>
        </div>
      </div>

      <div class="grid grid-cols-2 gap-4">
        <div class="space-y-1">
          <label class="text-xs text-gray-400 uppercase font-bold"
            >Max Weight (kg)</label
          >
          <input
            type="number"
            bind:value={form.max_weight}
            class="input-dark"
            placeholder="Optional"
          />
        </div>
        <div class="space-y-1">
          <label class="text-xs text-gray-400 uppercase font-bold"
            >Color Identifier</label
          >
          <div class="flex gap-2">
            <input
              type="color"
              bind:value={form.color_hex}
              class="h-[38px] w-[50px] bg-transparent border-none cursor-pointer p-0"
            />
            <input
              bind:value={form.color_hex}
              class="input-dark flex-1 uppercase"
              placeholder="#HEX"
            />
          </div>
        </div>
      </div>
    </form>
  </Modal>
{/if}

<style>
  .input-dark {
    width: 100%;
    background-color: #2b2b40;
    border: 1px solid #4b5563;
    border-radius: 0.375rem; /* rounded-md */
    padding: 0.5rem 0.75rem;
    color: white;
    font-size: 0.875rem; /* text-sm */
    outline: none;
    transition: border-color 0.2s;
  }
  .input-dark:focus {
    border-color: #3b82f6; /* blue-500 */
  }

  .custom-scrollbar::-webkit-scrollbar {
    width: 6px;
    height: 6px;
  }
  .custom-scrollbar::-webkit-scrollbar-track {
    background: #1e1e2d;
  }
  .custom-scrollbar::-webkit-scrollbar-thumb {
    background: #3e3e52;
    border-radius: 3px;
  }
  .custom-scrollbar::-webkit-scrollbar-thumb:hover {
    background: #5e5e72;
  }
</style>
