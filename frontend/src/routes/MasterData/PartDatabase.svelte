<script>
  import { onMount } from 'svelte';
  import { api } from '../../lib/api';
  // PERBAIKAN 1: Menambahkan 'Database' ke dalam import
  import { Plus, Trash2, Box, Search, X, Filter, MoreVertical, Package, Ruler, Weight, Database } from 'lucide-svelte';
  import { fly, fade, slide } from 'svelte/transition';
  import { cubicOut } from 'svelte/easing';

  let assets = [];
  let isLoading = false;
  let showModal = false;
  let searchTerm = "";

  // Data Form Baru
  let newAsset = { asset_tag: "", name: "", sku: "", weight: null, length: null, width: null, height: null, description: "" };

  onMount(loadData);

  async function loadData() {
    isLoading = true;
    try { assets = await api.getAssets(); } catch (e) { alert(e.message); } finally { isLoading = false; }
  }

  async function handleSubmit() {
    try {
      await api.createAsset(newAsset);
      showModal = false; loadData();
      newAsset = { asset_tag: "", name: "", sku: "", weight: null, length: null, width: null, height: null, description: "" };
    } catch (e) { alert("Gagal membuat asset: " + e.message); }
  }

  async function handleDelete(id) {
    if(!confirm("Hapus data ini?")) return;
    try { await api.deleteAsset(id); loadData(); } catch(e) { alert(e.message); }
  }

  $: filteredAssets = assets.filter(a => 
    a.name.toLowerCase().includes(searchTerm.toLowerCase()) || 
    a.sku.toLowerCase().includes(searchTerm.toLowerCase()) ||
    a.asset_tag.toLowerCase().includes(searchTerm.toLowerCase())
  );
</script>

<div class="space-y-6 relative z-10">
  <div class="flex flex-col md:flex-row justify-between items-center gap-4 p-1 rounded-2xl">
    <div class="relative w-full md:w-96 group">
        <div class="absolute inset-0 bg-gradient-to-r from-toyota-red/20 to-blue-500/20 rounded-xl blur-md opacity-0 group-hover:opacity-100 transition-opacity"></div>
        <div class="relative flex items-center bg-dark-surface/80 border border-white/10 rounded-xl backdrop-blur-md overflow-hidden">
            <Search size={20} class="ml-4 text-gray-400"/>
            <input 
                type="text" 
                bind:value={searchTerm}
                placeholder="Search by Tag, Name, or SKU..." 
                class="w-full py-3 px-4 bg-transparent text-white placeholder-gray-500 focus:outline-none"
            />
            <button class="p-3 text-gray-400 hover:text-white border-l border-white/10"><Filter size={20}/></button>
        </div>
    </div>

    <button 
      on:click={() => showModal = true}
      class="group relative overflow-hidden bg-gradient-to-r from-toyota-red to-[#b80012] text-white px-6 py-3 rounded-xl font-bold flex items-center gap-2 shadow-lg shadow-toyota-red/30 hover:scale-105 transition-transform"
    >
      <div class="absolute inset-0 w-full h-full bg-gradient-to-r from-transparent via-white/30 to-transparent -translate-x-full group-hover:animate-[shimmer_1.5s_infinite]"></div>
      <Plus size={20} /> Add New Part
    </button>
  </div>

  <div class="space-y-3">
    <div class="grid grid-cols-12 px-6 py-3 text-xs font-bold text-gray-500 uppercase tracking-wider">
        <div class="col-span-3">Asset Info</div>
        <div class="col-span-4">Specification</div>
        <div class="col-span-3">Dimensions & Weight</div>
        <div class="col-span-2 text-right">Status / Action</div>
    </div>

    {#if isLoading}
        <div class="py-20 text-center text-gray-400 flex flex-col items-center animate-pulse">
            <Package size={48} class="mb-4 opacity-50"/>
            <p>Loading assets data...</p>
        </div>
    {:else if filteredAssets.length === 0}
      <div class="py-20 text-center text-gray-400 flex flex-col items-center bg-dark-surface/30 rounded-2xl border-2 border-dashed border-white/10">
        <Box size={48} class="mb-4 opacity-50"/>
        <p class="text-lg font-medium text-white">No Parts Found</p>
        <p class="text-sm">Get started by adding a new part definition.</p>
      </div>
    {:else}
      {#each filteredAssets as asset, i (asset.id)}
        <div 
          in:fly={{ y: 20, duration: 400, delay: i * 50, easing: cubicOut }}
          class="grid grid-cols-12 items-center p-4 rounded-xl bg-dark-surface/40 border border-white/5 hover:bg-dark-surface/80 hover:border-toyota-red/50 transition-all duration-300 group relative overflow-hidden shadow-sm hover:shadow-md"
        >
          <div class="absolute left-0 top-0 h-full w-1 bg-toyota-red opacity-0 group-hover:opacity-100 transition-opacity"></div>
          
          <div class="col-span-3 flex items-center gap-3">
            <div class="w-10 h-10 rounded-lg bg-gradient-to-br from-gray-800 to-gray-900 flex items-center justify-center text-toyota-red border border-white/10 group-hover:border-toyota-red/50 transition-colors">
                <Package size={20} />
            </div>
            <div>
                <div class="font-mono text-sm text-toyota-red font-bold tracking-wider">{asset.asset_tag}</div>
                <div class="text-xs text-gray-500 mt-0.5">Added {new Date(asset.created_at).toLocaleDateString()}</div>
            </div>
          </div>

          <div class="col-span-4">
            <div class="text-white font-bold text-base group-hover:text-toyota-red transition-colors">{asset.name}</div>
            <div class="text-sm text-gray-400 flex items-center gap-2 mt-1">
                <span class="bg-dark-main/50 px-2 py-0.5 rounded text-xs border border-white/10">SKU: {asset.sku}</span>
            </div>
          </div>

          <div class="col-span-3 space-y-1">
            <div class="flex items-center gap-2 text-sm text-gray-300">
                <Ruler size={14} class="text-gray-500"/>
                {asset.length} x {asset.width} x {asset.height} <span class="text-gray-500 text-xs">mm</span>
            </div>
            <div class="flex items-center gap-2 text-sm text-gray-300">
                <Weight size={14} class="text-gray-500"/>
                {asset.weight} <span class="text-gray-500 text-xs">kg</span>
            </div>
          </div>

          <div class="col-span-2 flex items-center justify-end gap-2">
            <span class="text-xs bg-green-500/20 text-green-400 px-3 py-1 rounded-full font-bold border border-green-500/30 shadow-[0_0_10px_rgba(74,222,128,0.1)]">
                Active
            </span>
            <button class="p-2 text-gray-400 hover:text-white bg-dark-main/50 hover:bg-dark-main rounded-lg border border-white/10 transition-colors">
                <MoreVertical size={18} />
            </button>
            <button 
                on:click={() => handleDelete(asset.id)}
                class="p-2 text-red-500 hover:text-white bg-red-500/10 hover:bg-red-500 rounded-lg border border-red-500/30 transition-all"
                title="Delete Part"
            >
              <Trash2 size={18} />
            </button>
          </div>
        </div>
      {/each}
    {/if}
  </div>
</div>

{#if showModal}
  <div class="fixed inset-0 z-[100] flex items-center justify-center bg-black/60 backdrop-blur-md" transition:fade={{duration:200}}>
    <div class="bg-[#1e1e2d]/90 border border-white/10 w-full max-w-2xl rounded-3xl p-8 shadow-2xl relative overflow-hidden" transition:fly={{y: 50, duration: 400, easing: cubicOut}}>
      <div class="absolute top-0 right-0 w-64 h-64 bg-toyota-red/20 blur-[100px] rounded-full pointer-events-none"></div>
        
      <div class="flex justify-between items-center mb-8 relative z-10">
        <div>
            <h3 class="text-2xl font-bold text-white">Define New Part</h3>
            <p class="text-gray-400 text-sm mt-1">Enter specifications for physical asset simulation.</p>
        </div>
        <button on:click={() => showModal = false} class="p-2 bg-white/5 hover:bg-white/10 rounded-full text-gray-400 hover:text-white transition-colors"><X size={24}/></button>
      </div>

      <form on:submit|preventDefault={handleSubmit} class="space-y-6 relative z-10">
        <div class="grid grid-cols-2 gap-6">
            <div class="space-y-1">
                <label for="asset_tag" class="text-xs font-bold text-gray-400 uppercase tracking-wider ml-1">Asset Tag (Unique ID)</label>
                <div class="relative flex items-center">
                    <div class="absolute left-3 text-gray-500"><Package size={18}/></div>
                    <input id="asset_tag" bind:value={newAsset.asset_tag} required placeholder="e.g P-001" class="w-full pl-10 p-3 rounded-xl bg-dark-main/80 border border-white/10 text-white focus:border-toyota-red focus:ring-1 focus:ring-toyota-red outline-none transition-all"/>
                </div>
            </div>
            <div class="space-y-1">
                <label for="sku" class="text-xs font-bold text-gray-400 uppercase tracking-wider ml-1">SKU Number</label>
                <div class="relative flex items-center">
                    <div class="absolute left-3 text-gray-500"><Database size={18}/></div>
                    <input id="sku" bind:value={newAsset.sku} required placeholder="e.g SKU-A123" class="w-full pl-10 p-3 rounded-xl bg-dark-main/80 border border-white/10 text-white focus:border-toyota-red focus:ring-1 focus:ring-toyota-red outline-none transition-all"/>
                </div>
            </div>
        </div>

        <div class="space-y-1">
          <label for="name" class="text-xs font-bold text-gray-400 uppercase tracking-wider ml-1">Part Name / Description</label>
          <input id="name" bind:value={newAsset.name} required placeholder="e.g Engine Block Type A" class="w-full p-3 rounded-xl bg-dark-main/80 border border-white/10 text-white focus:border-toyota-red focus:ring-1 focus:ring-toyota-red outline-none transition-all font-medium text-lg"/>
        </div>

        <div class="p-5 bg-white/5 rounded-2xl border border-white/10">
            <h4 class="text-sm font-bold text-white mb-4 flex items-center gap-2"><Ruler size={16} class="text-toyota-red"/> Physical Dimensions & Weight</h4>
            <div class="grid grid-cols-4 gap-4">
            <div class="space-y-1">
                <label for="length" class="text-xs text-gray-500 ml-1">Length (mm)</label>
                <input id="length" type="number" bind:value={newAsset.length} required min="0" class="w-full p-3 rounded-xl bg-dark-main border border-white/10 text-white focus:border-toyota-red outline-none font-mono text-center"/>
            </div>
            <div class="space-y-1">
                <label for="width" class="text-xs text-gray-500 ml-1">Width (mm)</label>
                <input id="width" type="number" bind:value={newAsset.width} required min="0" class="w-full p-3 rounded-xl bg-dark-main border border-white/10 text-white focus:border-toyota-red outline-none font-mono text-center"/>
            </div>
            <div class="space-y-1">
                <label for="height" class="text-xs text-gray-500 ml-1">Height (mm)</label>
                <input id="height" type="number" bind:value={newAsset.height} required min="0" class="w-full p-3 rounded-xl bg-dark-main border border-white/10 text-white focus:border-toyota-red outline-none font-mono text-center"/>
            </div>
            <div class="space-y-1 relative">
                <label for="weight" class="text-xs text-gray-500 ml-1 flex items-center gap-1">Weight (kg) <Weight size={12}/></label>
                <input id="weight" type="number" step="0.1" bind:value={newAsset.weight} required min="0" class="w-full p-3 rounded-xl bg-dark-main border border-white/10 text-toyota-red font-bold focus:border-toyota-red outline-none font-mono text-center"/>
            </div>
            </div>
        </div>

        <div class="pt-6 flex gap-4">
          <button type="button" on:click={() => showModal = false} class="px-6 py-3 rounded-xl border border-white/10 text-gray-300 hover:bg-white/5 hover:text-white transition-colors font-medium">Cancel</button>
          <button type="submit" class="flex-1 px-6 py-3 rounded-xl bg-gradient-to-r from-toyota-red to-[#b80012] text-white font-bold hover:shadow-lg hover:shadow-toyota-red/30 hover:scale-[1.02] transition-all">Confirm & Save Part</button>
        </div>
      </form>

    </div>
  </div>
{/if}