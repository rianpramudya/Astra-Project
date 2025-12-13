<script>
  import { createEventDispatcher } from 'svelte';
  import { X, Search, Plus } from 'lucide-svelte';
  import { api } from '../lib/api';
  
  export let isOpen = false;
  export let containerData = null;
  
  const dispatch = createEventDispatcher();
  
  let assets = [];
  let filteredAssets = [];
  let searchQuery = '';
  let selectedAsset = null;
  let isLoading = false;
  let errorMessage = '';
  
  // Form state
  let formData = {
    x: 0,
    y: 0,
    z: 0,
    rotation: '0'
  };
  
  $: if (isOpen) {
    loadAssets();
    resetForm();
  }
  
  $: filteredAssets = assets.filter(a => 
    a.asset_tag.toLowerCase().includes(searchQuery.toLowerCase()) ||
    a.name.toLowerCase().includes(searchQuery.toLowerCase())
  );
  
  async function loadAssets() {
    try {
      isLoading = true;
      assets = await api.getAvailableAssets();
    } catch (e) {
      errorMessage = e.message;
    } finally {
      isLoading = false;
    }
  }
  
  function resetForm() {
    selectedAsset = null;
    formData = { x: 0, y: 0, z: 0, rotation: '0' };
    searchQuery = '';
    errorMessage = '';
  }
  
  async function handleSubmit() {
    if (!selectedAsset) {
      errorMessage = 'Please select an asset';
      return;
    }
    
    if (!containerData) {
      errorMessage = 'No container selected';
      return;
    }
    
    try {
      isLoading = true;
      errorMessage = '';
      
      const payload = {
        container_id: containerData.container_id,
        asset_id: selectedAsset.id,
        x: parseFloat(formData.x),
        y: parseFloat(formData.y),
        z: parseFloat(formData.z),
        length: selectedAsset.length,
        width: selectedAsset.width,
        height: selectedAsset.height,
        rotation: formData.rotation
      };
      
      await api.addBoxToContainer(payload);
      dispatch('boxAdded');
      closeModal();
    } catch (e) {
      errorMessage = e.message;
    } finally {
      isLoading = false;
    }
  }
  
  function closeModal() {
    isOpen = false;
    resetForm();
  }
</script>

{#if isOpen}
<div class="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-sm" on:click={closeModal}>
  <div class="bg-[#1e1e2d] border border-gray-700 rounded-3xl w-full max-w-2xl max-h-[90vh] overflow-hidden flex flex-col shadow-2xl" on:click|stopPropagation>
    
    <!-- Header -->
    <div class="p-6 border-b border-gray-800 flex justify-between items-center">
      <div>
        <h2 class="text-xl font-bold text-white flex items-center gap-2">
          <Plus size={20} class="text-blue-500" />
          Add Box to Container
        </h2>
        <p class="text-xs text-gray-400 mt-1">Select asset and set position manually</p>
      </div>
      <button on:click={closeModal} class="p-2 hover:bg-gray-800 rounded-xl transition-colors">
        <X size={20} class="text-gray-400" />
      </button>
    </div>
    
    <!-- Body -->
    <div class="flex-1 overflow-y-auto p-6 space-y-6">
      
      <!-- Asset Selection -->
      <div>
        <label class="text-xs font-bold text-gray-300 uppercase tracking-wider mb-2 block">Select Asset</label>
        
        <!-- Search -->
        <div class="relative mb-3">
          <Search size={16} class="absolute left-3 top-3 text-gray-500" />
          <input 
            type="text" 
            bind:value={searchQuery}
            placeholder="Search by code or name..."
            class="w-full pl-10 pr-4 py-2.5 bg-[#13131a] border border-gray-700 rounded-xl text-sm text-white focus:outline-none focus:ring-2 focus:ring-blue-500/50"
          />
        </div>
        
        <!-- Asset List -->
        <div class="max-h-48 overflow-y-auto custom-scrollbar bg-[#13131a] rounded-xl border border-gray-800">
          {#if isLoading}
            <div class="p-6 text-center text-gray-500 text-sm">Loading assets...</div>
          {:else if filteredAssets.length === 0}
            <div class="p-6 text-center text-gray-600 text-sm">No assets found</div>
          {:else}
            {#each filteredAssets as asset}
              <button 
                on:click={() => selectedAsset = asset}
                class="w-full p-3 hover:bg-[#1e1e2d] transition-colors text-left border-b border-gray-800/50 last:border-b-0 {selectedAsset?.id === asset.id ? 'bg-blue-900/30 ring-1 ring-blue-500/50' : ''}"
              >
                <div class="flex justify-between items-start">
                  <div>
                    <div class="text-sm font-bold text-white">{asset.asset_tag}</div>
                    <div class="text-xs text-gray-500">{asset.name}</div>
                  </div>
                  <div class="text-xs text-gray-400 font-mono">
                    {asset.length}x{asset.width}x{asset.height}
                  </div>
                </div>
              </button>
            {/each}
          {/if}
        </div>
      </div>
      
      <!-- Position Inputs -->
      {#if selectedAsset}
      <div class="grid grid-cols-3 gap-4">
        <div>
          <label class="text-xs font-bold text-gray-400 mb-2 block">X Position (cm)</label>
          <input 
            type="number" 
            bind:value={formData.x}
            min="0"
            max={containerData?.container?.inner_length || 589}
            step="10"
            class="w-full px-4 py-2.5 bg-[#13131a] border border-gray-700 rounded-xl text-sm text-white focus:outline-none focus:ring-2 focus:ring-blue-500/50"
          />
        </div>
        
        <div>
          <label class="text-xs font-bold text-gray-400 mb-2 block">Y Position (cm)</label>
          <input 
            type="number" 
            bind:value={formData.y}
            min="0"
            max={containerData?.container?.inner_height || 239}
            step="10"
            class="w-full px-4 py-2.5 bg-[#13131a] border border-gray-700 rounded-xl text-sm text-white focus:outline-none focus:ring-2 focus:ring-blue-500/50"
          />
        </div>
        
        <div>
          <label class="text-xs font-bold text-gray-400 mb-2 block">Z Position (cm)</label>
          <input 
            type="number" 
            bind:value={formData.z}
            min="0"
            max={containerData?.container?.inner_width || 235}
            step="10"
            class="w-full px-4 py-2.5 bg-[#13131a] border border-gray-700 rounded-xl text-sm text-white focus:outline-none focus:ring-2 focus:ring-blue-500/50"
          />
        </div>
      </div>
      
      <!-- Rotation -->
      <div>
        <label class="text-xs font-bold text-gray-400 mb-2 block">Rotation</label>
        <select 
          bind:value={formData.rotation}
          class="w-full px-4 py-2.5 bg-[#13131a] border border-gray-700 rounded-xl text-sm text-white focus:outline-none focus:ring-2 focus:ring-blue-500/50"
        >
          <option value="0">0° (Default)</option>
          <option value="90">90° (Rotate Right)</option>
          <option value="180">180° (Flip)</option>
          <option value="270">270° (Rotate Left)</option>
        </select>
      </div>
      {/if}
      
      <!-- Error Message -->
      {#if errorMessage}
        <div class="p-3 bg-red-900/20 border border-red-500/50 rounded-xl text-sm text-red-400">
          {errorMessage}
        </div>
      {/if}
    </div>
    
    <!-- Footer -->
    <div class="p-6 border-t border-gray-800 flex gap-3">
      <button 
        on:click={closeModal}
        class="flex-1 px-4 py-2.5 bg-gray-800 hover:bg-gray-700 text-white rounded-xl transition-colors text-sm font-medium"
      >
        Cancel
      </button>
      <button 
        on:click={handleSubmit}
        disabled={!selectedAsset || isLoading}
        class="flex-1 px-4 py-2.5 bg-blue-600 hover:bg-blue-500 disabled:bg-gray-700 disabled:text-gray-500 text-white rounded-xl transition-colors text-sm font-bold flex items-center justify-center gap-2"
      >
        {#if isLoading}
          <div class="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin"></div>
          Adding...
        {:else}
          <Plus size={16} />
          Add Box
        {/if}
      </button>
    </div>
    
  </div>
</div>
{/if}

<style>
  .custom-scrollbar::-webkit-scrollbar { width: 4px; }
  .custom-scrollbar::-webkit-scrollbar-track { background: #13131a; }
  .custom-scrollbar::-webkit-scrollbar-thumb { background: #333; border-radius: 2px; }
</style>
