<script>
  import { onMount } from 'svelte';
  import { api } from '../../lib/api'; // Perhatikan path relative-nya
  import { Truck, Box } from 'lucide-svelte';
  import { fly } from 'svelte/transition';

  let containers = [];
  let isLoading = true;

  onMount(async () => {
    try {
      containers = await api.getContainers();
    } catch (e) {
      console.error(e);
    } finally {
      isLoading = false;
    }
  });
</script>

<div class="flex justify-between items-center mb-8 relative z-10">
    <div>
        <h3 class="text-2xl font-bold text-white flex items-center gap-3"><Truck size={24} class="text-toyota-red"/> Fleet Management</h3>
        <p class="text-gray-500 text-sm mt-1">Real-time status of all registered containers.</p>
    </div>
    <button class="px-6 py-3 bg-white text-black hover:bg-gray-200 rounded-xl text-sm font-bold transition-all shadow-lg flex items-center gap-2">
        <span>+</span> Register New
    </button>
</div>

{#if isLoading}
    <div class="text-center py-20 text-gray-500">Loading fleet data...</div>
{:else if containers.length === 0}
    <div class="text-center py-32 bg-[#13131a] rounded-[2rem] border-2 border-dashed border-white/5 flex flex-col items-center gap-4">
        <div class="p-4 bg-white/5 rounded-full"><Truck size={40} class="text-gray-600"/></div>
        <div>
        <p class="text-lg font-bold text-white">No Active Containers</p>
        <p class="text-gray-500 text-sm">Database is currently empty.</p>
        </div>
    </div>
{:else}
    <div class="grid gap-4 relative z-10">
    {#each containers as c, i}
        <div in:fly={{ y: 20, delay: i*50 }} class="grid grid-cols-4 items-center p-6 rounded-2xl border border-white/5 bg-[#13131a] hover:bg-[#1a1a24] hover:border-white/20 transition-all group cursor-pointer relative overflow-hidden shadow-md">
        <div class="absolute left-0 top-0 h-full w-1 bg-toyota-red opacity-0 group-hover:opacity-100 transition-opacity"></div>
        <div class="flex items-center gap-4">
            <div class="w-12 h-12 rounded-xl bg-blue-500/10 flex items-center justify-center text-blue-400 font-bold border border-blue-500/20">
                <Box size={20}/>
            </div>
            <div>
                <span class="font-bold text-white text-lg block tracking-wide group-hover:text-blue-400 transition-colors">{c.code}</span>
                <span class="text-xs text-gray-500 uppercase tracking-wider">#{c.id.substring(0,8)}</span>
            </div>
        </div>
        <div><span class="text-xs font-bold text-gray-400 uppercase tracking-widest block mb-1">Type</span><span class="text-sm text-white font-medium bg-white/5 px-3 py-1 rounded-lg border border-white/5">{c.type}</span></div>
        <div><span class="text-xs font-bold text-gray-400 uppercase tracking-widest block mb-1">Size (mm)</span><span class="text-sm text-gray-300 font-mono">{c.inner_length}x{c.inner_width}x{c.inner_height}</span></div>
        <div class="text-right">
            <span class="text-xs bg-green-500/10 text-green-400 px-4 py-1.5 rounded-full font-bold border border-green-500/20 shadow-[0_0_15px_rgba(74,222,128,0.1)] flex items-center gap-2 w-fit ml-auto">
                <span class="w-1.5 h-1.5 bg-green-400 rounded-full animate-pulse"></span> Active
            </span>
        </div>
        </div>
    {/each}
    </div>
{/if}