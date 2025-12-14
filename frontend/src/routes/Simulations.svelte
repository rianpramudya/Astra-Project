<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "../lib/api";

  // Imports Icons
  import {
    Plus,
    Save,
    FileBox,
    LayoutTemplate,
    Edit2,
    Trash2,
    MapPin,
    Box,
    PlusCircle,
    Play,
    Trash,
    Package,
    Search,
    Info,
  } from "lucide-svelte";

  import { slide } from "svelte/transition";

  // --- Import UI Components ---
  import PageHeader from "../components/ui/PageHeader.svelte";
  import Button from "../components/ui/Button.svelte";
  import Modal from "../components/ui/Modal.svelte";
  import Pagination from "../components/ui/Pagination.svelte";
  import SearchBar from "../components/ui/SearchBar.svelte";

  // --- State Variables ---
  let arrangements = [];
  let masterContainers = [];
  let masterPatterns = [];
  let masterAssets = [];

  let isLoading = false;
  let showModal = false;
  let isSubmitting = false;
  let editingId = null;

  // --- State untuk Simulation Items ---
  let simulationItems = [];

  // ✅ STATE BARU UNTUK WARNING MODAL
  let showWarningModal = false;
  let simulationWarnings = []; // List barang gagal dari backend

  // --- ✅ State untuk Part Assignment ---
  let expandedItemId = null;
  let itemParts = {};
  let isLoadingParts = false;
  let showPartModal = false;
  let selectedItemId = null;
  let partForm = {
    asset_id: "",
    target_segment: "A",
    quantity: 1,
    priority: 0,
  };

  // ✅ Pattern-based segment filtering
  let selectedPattern = null;

  // --- Search & Pagination State ---
  let searchQuery = "";
  let currentPage = 1;
  const itemsPerPage = 10;

  // --- Computed Helpers ---
  $: flatItems = arrangements.flatMap((arr) =>
    (arr.items || []).map((item) => ({ ...item, parentId: arr.id }))
  );

  $: filteredItems = flatItems.filter((item) => {
    const query = searchQuery.toLowerCase();
    const dest = (item.destination || "").toLowerCase();
    const renban = (item.renban_no || "").toLowerCase();
    return dest.includes(query) || renban.includes(query);
  });

  // ✅ Get active segments from selected pattern
  $: availableSegments =
    selectedPattern?.pattern_config?.filter((code) => code && code !== "-") ||
    [];

  $: if (searchQuery !== null) {
    currentPage = 1;
  }

  $: totalPages = Math.ceil(filteredItems.length / itemsPerPage);
  $: paginatedItems = filteredItems.slice(
    (currentPage - 1) * itemsPerPage,
    currentPage * itemsPerPage
  );

  $: totalContainers = arrangements.reduce(
    (acc, curr) => acc + (curr.total_containers || 0),
    0
  );
  $: totalDestinations = arrangements.reduce(
    (acc, curr) => acc + (curr.total_destinations || 0),
    0
  );

  // --- Form State ---
  let formData = {
    destination: "",
    renban_no: "",
    sa: "",
    container_size: "40 HC",
    booking_no: "",
    start_time: "",
    t_t: 0,
    cumm: 0,
    container_id: "",
    pattern_id: "",
    position: 0, // ✅ Tambahkan ini
  };

  // --- Fetch Data ---
  async function loadData() {
    isLoading = true;
    try {
      const [resArr, resCont, resPat, resAssets] = await Promise.all([
        api.getArrangements(),
        api.getContainers(),
        api.getSegmentPatterns(),
        api.getAssets(),
      ]);

      arrangements = resArr || [];
      masterContainers = resCont || [];
      masterPatterns = resPat || [];
      masterAssets = resAssets || [];
    } catch (error) {
      console.error("Failed to load data:", error);
    } finally {
      isLoading = false;
    }
  }

  onMount(() => {
    loadData();
  });

  // --- ✅ Part Assignment Functions ---
  async function loadPartsForItem(itemId) {
    isLoadingParts = true;
    try {
      const parts = await api.getPartsInContainerItem(itemId);
      itemParts[itemId] = parts || [];
    } catch (error) {
      console.error("Failed to load parts:", error);
      itemParts[itemId] = [];
    } finally {
      isLoadingParts = false;
    }
  }

  async function toggleExpandItem(itemId) {
    if (expandedItemId === itemId) {
      expandedItemId = null;
    } else {
      expandedItemId = itemId;
      if (!itemParts[itemId]) {
        await loadPartsForItem(itemId);
      }
    }
  }

  // ✅ Updated: Load pattern when opening modal
  function openPartModal(itemId) {
    selectedItemId = itemId;
    partForm = { asset_id: "", target_segment: "A", quantity: 1, priority: 0 };

    // Load pattern dari container item
    const item = flatItems.find((i) => i.id === itemId);
    if (item && item.pattern_id) {
      selectedPattern = masterPatterns.find((p) => p.id === item.pattern_id);

      // Auto-select first available segment
      if (availableSegments.length > 0) {
        partForm.target_segment = String.fromCharCode(65); // "A"
      }
    } else {
      selectedPattern = null;
    }

    showPartModal = true;
  }

  async function handleAddPart() {
    if (!partForm.asset_id) {
      alert("Please select a part");
      return;
    }

    try {
      isSubmitting = true;
      await api.addPartToContainerItem(selectedItemId, partForm);
      showPartModal = false;
      await loadPartsForItem(selectedItemId);
    } catch (error) {
      alert("Failed to add part: " + error.message);
    } finally {
      isSubmitting = false;
    }
  }

  async function handleDeletePart(partId, itemId) {
    if (!confirm("Remove this part from container?")) return;
    try {
      await api.deletePartAssignment(partId);
      await loadPartsForItem(itemId);
    } catch (error) {
      alert("Failed to delete part: " + error.message);
    }
  }

  // --- Handlers UI ---
  function handlePageChange(event) {
    currentPage = event.detail;
  }

  // ✅ Updated: Add target_segment field
  function addSimulationItem() {
    simulationItems = [
      ...simulationItems,
      {
        part_id: "",
        quantity: 1,
        target_segment: "A", // Default segment
      },
    ];
  }

  function removeSimulationItem(index) {
    simulationItems = simulationItems.filter((_, i) => i !== index);
  }

  async function openModal() {
    editingId = null;
    formData = {
      destination: "",
      renban_no: "",
      sa: "",
      container_size: "40 HC",
      booking_no: "",
      start_time: "",
      t_t: 0,
      cumm: 0,
      container_id: "",
      pattern_id: "",
      position: 0, // ✅ Tambahkan ini
    };
    simulationItems = [];
    showModal = true;

    try {
      const [resCont, resPat, resAssets] = await Promise.all([
        api.getContainers(),
        api.getSegmentPatterns(),
        api.getAssets(),
      ]);
      masterContainers = resCont || [];
      masterPatterns = resPat || [];
      masterAssets = resAssets || [];
    } catch (e) {}
  }

  async function handleEdit(item) {
    editingId = item.parentId;

    // 1. Load Data Form Utama
    formData = {
      destination: item.destination,
      renban_no: item.renban_no,
      sa: item.sa || "",
      container_size: item.container_size || "40 HC",
      booking_no: item.booking_no || "",
      start_time: item.start_time || "",
      t_t: item.t_t || 0,
      cumm: item.cumm || 0,
      container_id: item.container_id || "",
      pattern_id: item.pattern_id || "",
      position: item.position || 0,
    };

    // 2. PERBAIKAN: Load Parts yang sudah ada ke dalam Modal
    // Backend sudah mengirim 'simulation_parts' di dalam object item
    if (item.simulation_parts && item.simulation_parts.length > 0) {
      simulationItems = item.simulation_parts.map((part) => ({
        part_id: part.asset_id,
        quantity: part.quantity,
        target_segment: part.target_segment || "A",
      }));
    } else {
      // Fallback: Cek jika data ada di variable state itemParts (yang diload saat expand row)
      const parts = itemParts[item.id];
      if (parts && parts.length > 0) {
        simulationItems = parts.map((part) => ({
          part_id: part.asset_id,
          quantity: part.quantity,
          target_segment: part.target_segment || "A",
        }));
      } else {
        // Jika benar-benar kosong
        simulationItems = [];
      }
    }

    showModal = true;
  }

  async function handleDelete(item) {
    if (
      !confirm(
        `Are you sure you want to delete plan Renban: ${item.renban_no}?`
      )
    )
      return;
    try {
      isLoading = true;
      await api.deleteArrangement(item.parentId);
      await loadData();
      if (paginatedItems.length === 1 && currentPage > 1) currentPage--;
    } catch (error) {
      alert("Failed to delete: " + error.message);
    } finally {
      isLoading = false;
    }
  }

  // ==========================================
  // 1. FUNGSI HANDLE RUN SIMULATION (PLAY BUTTON)
  // ==========================================
  async function handleRunSimulation(arrangementId, item) {
    if (
      !confirm(
        `Run 3D simulation for ${item.renban_no}? This will calculate box positions.`
      )
    )
      return;

    try {
      isLoading = true;

      // ... (Logika load parts TETAP SAMA seperti sebelumnya) ...
      let parts = itemParts[item.id];
      if (!parts) {
        parts = await api.getPartsInContainerItem(item.id);
        itemParts[item.id] = parts || [];
      }
      if (!parts || parts.length === 0) {
        alert("No parts assigned to this plan. Please add parts first.");
        return;
      }

      const simulationPayload = {
        items: parts.map((p) => ({
          part_id: p.asset_id,
          quantity: p.quantity,
        })),
      };

      // 3. Panggil API Run
      const res = await api.runSimulationLogic(
        arrangementId,
        simulationPayload
      );

      // ✅ LOGIKA BARU UNTUK WARNING
      if (res.skipped_items && res.skipped_items.length > 0) {
        simulationWarnings = res.skipped_items;
        showWarningModal = true; // Tampilkan Pop-up Warning
      } else {
        alert(
          res.message || "Simulation complete! All items loaded successfully."
        );
      }
    } catch (e) {
      console.error(e);
      alert("Simulation failed: " + e.message);
    } finally {
      isLoading = false;
    }
  }

  // ==========================================
  // 2. FUNGSI HANDLE SUBMIT (SAVE / EDIT)
  // ==========================================
  async function handleSubmit() {
    // 1. Validasi Input Utama
    if (!formData.destination || !formData.renban_no) {
      alert("Please fill required fields (Destination & Renban)");
      return;
    }

    // 2. Filter item yang valid (harus ada Part ID & Qty > 0)
    const validSimulationItems = simulationItems.filter(
      (i) => i.part_id && i.quantity > 0
    );

    // 3. Mapping data agar sesuai dengan Schema Backend
    const mappedParts = validSimulationItems.map((item) => ({
      asset_id: item.part_id,
      target_segment: item.target_segment || "A",
      quantity: item.quantity,
      priority: 0,
    }));

    // 4. Gabungkan data Form dengan Simulation Parts
    // ✅ FIX: Mengubah string kosong "" menjadi null agar UUID valid
    const itemPayload = {
      ...formData,
      container_id: formData.container_id || null, // Perbaikan di sini
      pattern_id: formData.pattern_id || null, // Perbaikan di sini
      simulation_parts: mappedParts,
    };

    isSubmitting = true;
    try {
      // 5. Bungkus dalam payload utama Arrangement
      const payload = {
        name: `Plan ${formData.renban_no}`,
        items: [itemPayload],
      };

      let targetId = editingId;

      // 6. Kirim ke API (Create / Update)
      if (editingId) {
        const res = await api.updateArrangement(editingId, payload);
        if (res && res.id) targetId = res.id;
      } else {
        const res = await api.createArrangement(payload);
        if (res && res.id) targetId = res.id;
      }

      // 7. Auto-Run Simulation (Opsional)
      if (validSimulationItems.length > 0 && targetId) {
        const simulationPayload = {
          items: validSimulationItems.map((p) => ({
            part_id: p.part_id,
            quantity: p.quantity,
          })),
        };
        await api.runSimulationLogic(targetId, simulationPayload);
      }

      showModal = false;
      await loadData(); // Reload tabel utama
    } catch (error) {
      alert("Error saving data: " + error.message);
      console.error(error);
    } finally {
      isSubmitting = false;
    }
  }
</script>

<div
  class="flex flex-col h-screen bg-[#1e2128] font-sans text-gray-300 p-6 overflow-hidden"
>
  <PageHeader
    title="Simulation & Arrangement"
    subtitle="Manage vanning plans and simulations"
  >
    <div slot="actions">
      <Button on:click={openModal} variant="danger" icon={Plus} size="md">
        New Vanning Plan
      </Button>
    </div>
  </PageHeader>

  <div class="grid grid-cols-12 gap-6 mb-6">
    <div
      class="col-span-3 bg-[#15181E] border border-gray-800 rounded-xl p-4 shadow-lg flex flex-col justify-center"
    >
      <span
        class="text-xs text-gray-500 font-bold uppercase tracking-wider mb-1"
        >Total Containers</span
      >
      <span class="text-3xl font-bold text-blue-400">{totalContainers}</span>
    </div>
    <div
      class="col-span-3 bg-[#15181E] border border-gray-800 rounded-xl p-4 shadow-lg flex flex-col justify-center"
    >
      <span
        class="text-xs text-gray-500 font-bold uppercase tracking-wider mb-1"
        >Total Destinations</span
      >
      <span class="text-3xl font-bold text-green-400">{totalDestinations}</span>
    </div>

    <div class="col-span-6 flex items-center justify-end">
      <SearchBar
        bind:value={searchQuery}
        placeholder="Search by Destination or Renban..."
      />
    </div>
  </div>

  <div
    class="flex-1 bg-[#15181E] rounded-xl border border-gray-800 shadow-2xl overflow-hidden flex flex-col"
  >
    <div class="overflow-x-auto custom-scrollbar flex-1">
      <table class="w-full text-left border-collapse">
        <thead
          class="bg-[#1F222A] text-gray-500 text-xs uppercase tracking-wider sticky top-0 z-10 shadow-md"
        >
          <tr>
            <th class="p-4 font-semibold border-b border-gray-800">No</th>
            <th class="p-4 font-semibold border-b border-gray-800"
              >Destination</th
            >
            <th class="p-4 font-semibold border-b border-gray-800">Renban</th>
            <th class="p-4 font-semibold border-b border-gray-800">SA No</th>
            <th class="p-4 font-semibold border-b border-gray-800">Size</th>
            <th class="p-4 font-semibold border-b border-gray-800">Booking</th>
            <th
              class="p-4 font-semibold text-center border-b border-gray-800 border-l border-gray-800 bg-[#252830]"
              >Start</th
            >
            <th
              class="p-4 font-semibold text-center border-b border-gray-800 bg-[#252830]"
              >T/T</th
            >
            <th
              class="p-4 font-semibold text-center border-b border-gray-800 border-r border-gray-800 bg-[#252830]"
              >Cumm</th
            >
            <th class="p-4 font-semibold border-b border-gray-800">Pattern</th>
            <th class="p-4 font-semibold border-b border-gray-800">Container</th
            >
            <th class="p-4 font-semibold text-center border-b border-gray-800"
              >Action</th
            >
          </tr>
        </thead>

        <tbody class="divide-y divide-gray-800 text-sm">
          {#if isLoading}
            <tr
              ><td
                colspan="12"
                class="p-8 text-center text-gray-500 animate-pulse"
                >Loading data...</td
              ></tr
            >
          {:else if filteredItems.length === 0}
            <tr
              ><td colspan="12" class="p-8 text-center text-gray-500"
                >No data found matching "{searchQuery}".</td
              ></tr
            >
          {:else}
            {#each paginatedItems as item, index}
              <!-- Main Row -->
              <tr class="hover:bg-gray-800/40 transition-colors group">
                <td class="p-4 text-gray-500 font-mono"
                  >{(currentPage - 1) * itemsPerPage + index + 1}</td
                >
                <td class="p-4">
                  <div class="flex items-center gap-2 text-gray-200 font-bold">
                    <MapPin size={14} class="text-red-500" />
                    {item.destination}
                  </div>
                </td>
                <td class="p-4">
                  <span
                    class="px-2.5 py-1 rounded bg-blue-500/10 border border-blue-500/20 text-blue-400 text-xs font-mono font-bold"
                  >
                    {item.renban_no}
                  </span>
                </td>
                <td class="p-4 text-gray-400">{item.sa || "-"}</td>
                <td class="p-4 text-gray-400">{item.container_size || "-"}</td>
                <td class="p-4 text-gray-300 font-mono"
                  >{item.booking_no || "-"}</td
                >
                <td
                  class="p-4 text-center font-mono text-gray-400 bg-gray-900/20 border-l border-gray-800/50"
                  >{item.start_time || "-"}</td
                >
                <td class="p-4 text-center text-gray-300 bg-gray-900/20"
                  >{item.t_t}</td
                >
                <td
                  class="p-4 text-center font-bold text-white bg-gray-900/20 border-r border-gray-800/50"
                  >{item.cumm}</td
                >
                <td class="p-4">
                  {#if item.pattern_name}
                    <span
                      class="px-2 py-1 rounded bg-yellow-500/10 border border-yellow-500/20 text-yellow-500 text-xs font-medium flex items-center gap-1 w-fit"
                    >
                      <Box size={12} />
                      {item.pattern_name}
                    </span>
                  {:else}
                    -
                  {/if}
                </td>
                <td class="p-4 text-gray-400 font-mono text-xs"
                  >{item.container_code || "-"}</td
                >
                <td class="p-4 text-center">
                  <div class="flex items-center justify-center gap-2">
                    <Button
                      icon={Play}
                      size="sm"
                      variant="success"
                      title="Run Simulation"
                      on:click={() => handleRunSimulation(item.parentId, item)}
                    />

                    <Button
                      icon={Package}
                      size="sm"
                      variant={expandedItemId === item.id
                        ? "primary"
                        : "secondary"}
                      on:click={() => toggleExpandItem(item.id)}
                    />

                    <Button
                      icon={Edit2}
                      size="sm"
                      variant="secondary"
                      on:click={() => handleEdit(item)}
                    />

                    <Button
                      icon={Trash2}
                      size="sm"
                      variant="danger"
                      on:click={() => handleDelete(item)}
                    />
                  </div>
                </td>
              </tr>

              <!-- ✅ Expanded Row: Show Parts -->
              {#if expandedItemId === item.id}
                <tr transition:slide>
                  <td colspan="12" class="p-0 bg-[#1a1d24]">
                    <div class="p-4 border-l-4 border-blue-500">
                      <div class="flex justify-between items-center mb-3">
                        <h4
                          class="text-sm font-bold text-white flex items-center gap-2"
                        >
                          <Package size={16} class="text-blue-400" />
                          Parts Assigned to this Container
                        </h4>
                        <Button
                          size="sm"
                          variant="primary"
                          icon={Plus}
                          on:click={() => openPartModal(item.id)}
                        >
                          Add Part
                        </Button>
                      </div>

                      {#if isLoadingParts}
                        <div class="text-center py-4 text-gray-500 text-xs">
                          Loading parts...
                        </div>
                      {:else if !itemParts[item.id] || itemParts[item.id].length === 0}
                        <div
                          class="text-center py-6 text-gray-600 text-xs border border-dashed border-gray-700 rounded-lg"
                        >
                          No parts assigned yet. Click "Add Part" to start.
                        </div>
                      {:else}
                        <div class="grid grid-cols-1 gap-2">
                          {#each itemParts[item.id] as part}
                            <div
                              class="bg-[#15181E] border border-gray-700 rounded-lg p-3 flex items-center justify-between hover:border-blue-500/50 transition-colors"
                            >
                              <div class="flex items-center gap-4">
                                <span
                                  class="px-2 py-1 rounded bg-green-500/10 border border-green-500/20 text-green-400 text-[10px] font-bold"
                                >
                                  {part.asset_tag ||
                                    part.asset_id.substring(0, 8)}
                                </span>
                                <span class="text-sm text-gray-300"
                                  >{part.asset_name || "Unknown Part"}</span
                                >
                                <span class="text-xs text-gray-500"
                                  >Dims: {part.asset_dimensions || "N/A"}</span
                                >
                              </div>
                              <div class="flex items-center gap-4">
                                <span
                                  class="px-2 py-1 rounded bg-blue-500/10 border border-blue-500/20 text-blue-400 text-xs font-bold"
                                >
                                  Segment: {part.target_segment}
                                </span>
                                <span class="text-xs text-gray-400">
                                  Qty: <span class="font-bold text-white"
                                    >{part.quantity}</span
                                  >
                                </span>
                                <Button
                                  icon={Trash2}
                                  size="sm"
                                  variant="danger"
                                  on:click={() =>
                                    handleDeletePart(part.id, item.id)}
                                />
                              </div>
                            </div>
                          {/each}
                        </div>
                      {/if}
                    </div>
                  </td>
                </tr>
              {/if}
            {/each}
          {/if}
        </tbody>
      </table>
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

<!-- Create/Edit Vanning Plan Modal -->
{#if showModal}
  <Modal
    title={editingId ? "Edit Vanning Plan" : "Create New Plan"}
    width="700px"
    isLoading={isSubmitting}
    saveLabel={editingId ? "Update" : "Save"}
    on:close={() => (showModal = false)}
    on:save={handleSubmit}
  >
    <div class="grid grid-cols-2 gap-5">
      <div>
        <label class="block text-xs font-bold text-gray-400 mb-2 uppercase"
          >Destination <span class="text-red-500">*</span></label
        >
        <input
          bind:value={formData.destination}
          type="text"
          placeholder="e.g. TPCAP"
          class="w-full bg-[#15181E] border border-gray-700 rounded-lg px-3 py-2.5 text-sm text-white focus:border-blue-500 outline-none transition-colors"
        />
      </div>
      <div>
        <label class="block text-xs font-bold text-gray-400 mb-2 uppercase"
          >Renban No <span class="text-red-500">*</span></label
        >
        <input
          bind:value={formData.renban_no}
          type="text"
          placeholder="e.g. SPD1"
          class="w-full bg-[#15181E] border border-gray-700 rounded-lg px-3 py-2.5 text-sm text-white focus:border-blue-500 outline-none transition-colors"
        />
      </div>
    </div>

    <div class="grid grid-cols-2 gap-5">
      <div>
        <label class="block text-xs font-bold text-gray-400 mb-2 uppercase"
          >SA No</label
        >
        <input
          bind:value={formData.sa}
          type="text"
          class="w-full bg-[#15181E] border border-gray-700 rounded-lg px-3 py-2.5 text-sm text-white focus:border-blue-500 outline-none"
        />
      </div>
      <div>
        <label class="block text-xs font-bold text-gray-400 mb-2 uppercase"
          >Booking No</label
        >
        <input
          bind:value={formData.booking_no}
          type="text"
          class="w-full bg-[#15181E] border border-gray-700 rounded-lg px-3 py-2.5 text-sm text-white focus:border-blue-500 outline-none"
        />
      </div>
    </div>

    <div class="p-4 bg-[#15181E] border border-gray-800 rounded-xl space-y-4">
      <div>
        <label
          class="block text-xs font-bold text-blue-400 mb-2 uppercase flex items-center gap-2"
        >
          <FileBox size={14} /> Container Assignment
        </label>
        <select
          bind:value={formData.container_id}
          class="w-full bg-[#1e2128] border border-gray-700 rounded-lg px-3 py-2.5 text-sm text-white focus:border-blue-500 outline-none"
        >
          <option value="">-- No Container --</option>
          {#each masterContainers as mc}
            <option value={mc.id}>{mc.code} ({mc.type})</option>
          {/each}
        </select>
      </div>
      <div>
        <label
          class="block text-xs font-bold text-yellow-500 mb-2 uppercase flex items-center gap-2"
        >
          <LayoutTemplate size={14} /> Loading Pattern
        </label>
        <select
          bind:value={formData.pattern_id}
          class="w-full bg-[#1e2128] border border-gray-700 rounded-lg px-3 py-2.5 text-sm text-white focus:border-yellow-500 outline-none"
        >
          <option value="">-- Select Pattern --</option>
          {#each masterPatterns as mp}
            <option value={mp.id}>{mp.name}</option>
          {/each}
        </select>
      </div>
    </div>

    <div class="grid grid-cols-3 gap-4">
      <div>
        <label class="block text-xs font-bold text-gray-400 mb-2 uppercase"
          >Start Time</label
        >
        <input
          bind:value={formData.start_time}
          type="time"
          class="w-full bg-[#15181E] border border-gray-700 rounded-lg px-3 py-2.5 text-sm text-white focus:border-blue-500 outline-none"
        />
      </div>
      <div>
        <label class="block text-xs font-bold text-gray-400 mb-2 uppercase"
          >T/T</label
        >
        <input
          bind:value={formData.t_t}
          type="number"
          class="w-full bg-[#15181E] border border-gray-700 rounded-lg px-3 py-2.5 text-sm text-white focus:border-blue-500 outline-none"
        />
      </div>
      <div>
        <label class="block text-xs font-bold text-gray-400 mb-2 uppercase"
          >Cumm</label
        >
        <input
          bind:value={formData.cumm}
          type="number"
          class="w-full bg-[#15181E] border border-gray-700 rounded-lg px-3 py-2.5 text-sm text-white focus:border-blue-500 outline-none"
        />
      </div>
    </div>

    <div class="border-t border-gray-700 my-2"></div>

    <!-- ✅ UPDATED: Simulation Items with Segment Filtering -->
    <div>
      <div class="flex justify-between items-center mb-3">
        <label class="text-sm font-bold text-white flex items-center gap-2">
          <Package size={16} class="text-green-500" /> Simulation Items (Parts)
        </label>
        <Button
          on:click={addSimulationItem}
          size="sm"
          variant="secondary"
          icon={PlusCircle}
        >
          Add Part
        </Button>
      </div>

      <!-- ✅ Pattern Info Banner (di Create Plan Modal) -->
      {#if formData.pattern_id}
        {@const selectedFormPattern = masterPatterns.find(
          (p) => p.id === formData.pattern_id
        )}
        {#if selectedFormPattern}
          {@const activeSegments =
            selectedFormPattern.pattern_config?.filter((c) => c && c !== "-") ||
            []}
          <div
            class="bg-yellow-500/10 border border-yellow-500/30 rounded-lg p-2 mb-3 flex items-center gap-2"
          >
            <LayoutTemplate size={14} class="text-yellow-500" />
            <div class="flex-1">
              <p class="text-xs text-yellow-500 font-bold">
                {selectedFormPattern.name}
              </p>
              <p class="text-[10px] text-gray-400">
                Active Segments:
                {#each activeSegments as seg, idx}
                  <span
                    class="inline-flex items-center gap-1 px-1.5 py-0.5 bg-yellow-500/20 rounded text-yellow-400 font-mono"
                  >
                    {String.fromCharCode(65 + idx)}:{seg}
                  </span>
                {/each}
              </p>
            </div>
          </div>
        {/if}
      {/if}

      <div class="space-y-3">
        {#if simulationItems.length === 0}
          <div
            class="p-6 text-center border border-dashed border-gray-700 rounded-lg text-gray-500 text-xs bg-[#15181E]/50"
          >
            No parts added yet. Click "Add Part" to define content.
          </div>
        {:else}
          {#each simulationItems as simItem, i}
            <div
              class="flex gap-2 items-center bg-[#15181E] p-2 rounded border border-gray-700"
              transition:slide
            >
              <span class="text-xs text-gray-500 font-mono w-6 text-center"
                >{i + 1}.</span
              >

              <!-- Part Selection -->
              <select
                bind:value={simItem.part_id}
                class="flex-1 bg-[#1e2128] border border-gray-600 rounded p-2 text-sm text-white outline-none focus:border-green-500"
              >
                <option value="">-- Select Part --</option>
                {#each masterAssets as asset}
                  <option value={asset.id}>{asset.sku} - {asset.name}</option>
                {/each}
              </select>

              <!-- ✅ Dynamic Segment Selection -->
              {#if formData.pattern_id}
                {@const selectedFormPattern = masterPatterns.find(
                  (p) => p.id === formData.pattern_id
                )}
                {@const formAvailableSegments =
                  selectedFormPattern?.pattern_config?.filter(
                    (c) => c && c !== "-"
                  ) || []}

                {#if formAvailableSegments.length > 0}
                  <select
                    bind:value={simItem.target_segment}
                    class="w-32 bg-[#1e2128] border border-gray-600 rounded p-2 text-xs text-white outline-none focus:border-yellow-500"
                  >
                    {#each formAvailableSegments as segCode, idx}
                      <option value={String.fromCharCode(65 + idx)}>
                        Seg {String.fromCharCode(65 + idx)}: {segCode}
                      </option>
                    {/each}
                  </select>
                {:else}
                  <span class="text-[10px] text-orange-500 w-32 text-center"
                    >No active segments</span
                  >
                {/if}
              {:else}
                <span class="text-[10px] text-gray-600 italic w-32 text-center"
                  >Select pattern first</span
                >
              {/if}

              <!-- Quantity -->
              <div class="flex items-center gap-1">
                <span class="text-[10px] text-gray-500">QTY</span>
                <input
                  type="number"
                  bind:value={simItem.quantity}
                  min="1"
                  class="w-16 bg-[#1e2128] border border-gray-600 rounded p-2 text-sm text-white outline-none focus:border-green-500 text-center"
                />
              </div>

              <!-- Delete Button -->
              <button
                on:click={() => removeSimulationItem(i)}
                class="text-red-400 hover:text-red-300 p-2 hover:bg-red-500/10 rounded"
              >
                <Trash size={16} />
              </button>
            </div>
          {/each}
        {/if}
      </div>
    </div>
  </Modal>
{/if}

<!-- ✅ Add Part Modal (with Pattern-based Segment Filtering) -->
{#if showPartModal}
  <Modal
    title="Add Part to Container"
    width="550px"
    isLoading={isSubmitting}
    saveLabel="Add Part"
    on:close={() => (showPartModal = false)}
    on:save={handleAddPart}
  >
    <div class="space-y-4">
      <!-- ✅ Pattern Info Banner (di Add Part Modal) -->
      {#if selectedPattern}
        <div
          class="bg-yellow-500/10 border border-yellow-500/30 rounded-lg p-3 flex items-center gap-2"
        >
          <LayoutTemplate size={16} class="text-yellow-500" />
          <div class="flex-1">
            <p class="text-xs font-bold text-yellow-500">
              {selectedPattern.name}
            </p>
            <p class="text-[10px] text-gray-400">
              Active segments:
              {#each availableSegments as seg, idx}
                <span
                  class="inline-flex items-center gap-1 px-1.5 py-0.5 bg-yellow-500/20 rounded text-yellow-400 font-mono text-[9px]"
                >
                  {String.fromCharCode(65 + idx)}:{seg}
                </span>
              {/each}
            </p>
          </div>
        </div>
      {/if}

      <!-- Part Selection -->
      <div>
        <label class="block text-xs font-bold text-gray-400 mb-2 uppercase">
          Select Part <span class="text-red-500">*</span>
        </label>
        <select
          bind:value={partForm.asset_id}
          class="w-full bg-[#15181E] border border-gray-700 rounded-lg px-3 py-2.5 text-sm text-white focus:border-blue-500 outline-none"
        >
          <option value="">-- Select Part --</option>
          {#each masterAssets as asset}
            <option value={asset.id}>
              {asset.asset_tag || asset.sku} - {asset.name} ({asset.length}x{asset.width}x{asset.height})
            </option>
          {/each}
        </select>
      </div>

      <div class="grid grid-cols-2 gap-4">
        <!-- ✅ Dynamic Segment Dropdown -->
        <div>
          <label class="block text-xs font-bold text-gray-400 mb-2 uppercase"
            >Target Segment</label
          >
          <select
            bind:value={partForm.target_segment}
            class="w-full bg-[#15181E] border border-gray-700 rounded-lg px-3 py-2.5 text-sm text-white focus:border-blue-500 outline-none"
          >
            {#if availableSegments.length > 0}
              <!-- ✅ Show actual segment codes from pattern -->
              {#each availableSegments as segCode, idx}
                <option value={String.fromCharCode(65 + idx)}>
                  Segment {String.fromCharCode(65 + idx)}: {segCode}
                </option>
              {/each}
            {:else}
              <!-- Fallback: Show all segments if no pattern -->
              {#each ["A", "B", "C", "D", "E", "F", "G", "H"] as seg}
                <option value={seg}>Segment {seg}</option>
              {/each}
            {/if}
          </select>

          {#if selectedPattern}
            <p class="text-[10px] text-gray-400 mt-1">
              Selected pattern has {availableSegments.length} active segment(s)
            </p>
          {:else}
            <p class="text-[10px] text-orange-500 mt-1 italic">
              ⚠ No pattern assigned. All segments available.
            </p>
          {/if}
        </div>

        <div>
          <label class="block text-xs font-bold text-gray-400 mb-2 uppercase"
            >Quantity</label
          >
          <input
            type="number"
            bind:value={partForm.quantity}
            min="1"
            class="w-full bg-[#15181E] border border-gray-700 rounded-lg px-3 py-2.5 text-sm text-white focus:border-blue-500 outline-none"
          />
        </div>
      </div>

      <div>
        <label class="block text-xs font-bold text-gray-400 mb-2 uppercase"
          >Priority (Optional)</label
        >
        <input
          type="number"
          bind:value={partForm.priority}
          min="0"
          class="w-full bg-[#15181E] border border-gray-700 rounded-lg px-3 py-2.5 text-sm text-white focus:border-blue-500 outline-none"
        />
        <p class="text-[10px] text-gray-500 mt-1">
          Higher priority parts will be loaded first
        </p>
      </div>
    </div>
  </Modal>
{/if}

{#if showWarningModal}
  <div
    class="fixed inset-0 z-[60] flex items-center justify-center bg-black/90 backdrop-blur-md p-4 transition-all"
  >
    <div
      class="bg-[#1e1e2d] border border-red-500/50 rounded-2xl w-full max-w-lg shadow-[0_0_50px_rgba(239,68,68,0.2)] overflow-hidden animate-in fade-in zoom-in duration-300"
    >
      <div
        class="bg-gradient-to-r from-red-900/40 to-transparent p-5 border-b border-red-500/20 flex items-center gap-4"
      >
        <div
          class="bg-red-500/20 p-3 rounded-full shadow-[0_0_15px_rgba(239,68,68,0.4)]"
        >
          <Trash2 size={28} class="text-red-500" />
        </div>
        <div>
          <h3 class="text-xl font-bold text-white tracking-tight">
            Capacity Overflow
          </h3>
          <p class="text-xs text-red-300 font-medium mt-0.5">
            Some items exceed segment capacity.
          </p>
        </div>
      </div>

      <div class="p-5 max-h-[60vh] overflow-y-auto custom-scrollbar space-y-4">
        <div
          class="bg-red-500/10 border border-red-500/20 rounded-lg p-3 text-xs text-red-200 flex gap-2"
        >
          <Info size={16} class="shrink-0" />
          <p>
            The container physically cannot fit these items in their designated
            segments. Please reduce quantities as suggested below.
          </p>
        </div>

        <div class="space-y-3">
          {#each simulationWarnings as warn}
            <div
              class="bg-[#15151a] p-4 rounded-xl border border-gray-700 flex flex-col gap-3 group hover:border-red-500/50 transition-colors"
            >
              <div class="flex justify-between items-start">
                <div>
                  <div
                    class="text-sm font-bold text-white mb-1 group-hover:text-red-400 transition-colors"
                  >
                    {warn.part_name}
                  </div>
                  <div class="flex items-center gap-2">
                    <span
                      class="text-[10px] uppercase tracking-wider text-gray-500 font-bold"
                      >Target</span
                    >
                    <span
                      class="text-[10px] bg-blue-500/20 text-blue-400 px-1.5 py-0.5 rounded border border-blue-500/30 font-mono"
                    >
                      {warn.target_segment}
                    </span>
                  </div>
                </div>

                <div class="text-right flex flex-col items-end gap-1">
                  <div class="flex items-center gap-3 text-xs">
                    <span class="text-gray-500"
                      >Req: <s class="decoration-red-500"
                        >{warn.requested_qty}</s
                      ></span
                    >
                    <span
                      class="text-red-400 font-bold bg-red-500/10 px-1.5 rounded"
                      >-{warn.failed_qty}</span
                    >
                  </div>

                  <div class="flex items-center gap-2 mt-1">
                    <span class="text-[10px] text-gray-400 uppercase font-bold"
                      >Max Cap:</span
                    >
                    <span
                      class="text-sm font-mono font-bold text-green-400 bg-green-500/10 px-2 py-0.5 rounded border border-green-500/30 shadow-[0_0_10px_rgba(74,222,128,0.2)]"
                    >
                      {warn.loaded_qty}
                    </span>
                  </div>
                </div>
              </div>

              {#if warn.recommendation}
                <div
                  class="flex items-start gap-2 bg-gray-800/50 p-2 rounded-lg border border-gray-700/50 animate-pulse-slow"
                >
                  <div class="mt-0.5 text-yellow-500">
                    <svg
                      xmlns="http://www.w3.org/2000/svg"
                      width="14"
                      height="14"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2"
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      ><path
                        d="M15 14c.2-1 .7-1.7 1.5-2.5 1-1 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"
                      /><path d="M9 18h6" /><path d="M10 22h4" /></svg
                    >
                  </div>
                  <div class="flex-1">
                    <span
                      class="text-[10px] font-bold text-gray-400 uppercase tracking-wide"
                      >AI Suggestion:</span
                    >
                    <p
                      class="text-xs text-yellow-100 mt-0.5 leading-snug font-medium"
                    >
                      {warn.recommendation}
                    </p>
                  </div>
                </div>
              {/if}
            </div>
          {/each}
        </div>
      </div>

      <div
        class="p-4 bg-[#15151a] border-t border-gray-800 flex justify-between items-center gap-3"
      >
        <span class="text-[10px] text-gray-600 italic pl-2"
          >Please adjust your plan manually.</span
        >
        <div class="flex gap-2">
          <button
            on:click={() => (showWarningModal = false)}
            class="px-4 py-2 bg-gray-700 hover:bg-gray-600 text-white text-sm font-medium rounded-lg transition-colors border border-gray-600"
          >
            Edit Plan
          </button>
          <button
            on:click={() => {
              showWarningModal = false;
              // Opsional: Redirect ke 3D view
            }}
            class="px-4 py-2 bg-gradient-to-r from-red-600 to-red-500 hover:from-red-500 hover:to-red-400 text-white text-sm font-bold rounded-lg transition-all shadow-lg shadow-red-900/20"
          >
            Ignore & Proceed
          </button>
        </div>
      </div>
    </div>
  </div>
{/if}

<style>
  .custom-scrollbar::-webkit-scrollbar {
    width: 8px;
    height: 8px;
  }
  .custom-scrollbar::-webkit-scrollbar-track {
    background: #15181e;
  }
  .custom-scrollbar::-webkit-scrollbar-thumb {
    background: #2b303b;
    border-radius: 4px;
  }
  .custom-scrollbar::-webkit-scrollbar-thumb:hover {
    background: #3e4452;
  }
</style>
