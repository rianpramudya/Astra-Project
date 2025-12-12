<script>
  import { createEventDispatcher } from 'svelte';
  import { fade, fly } from 'svelte/transition';
  import { X } from 'lucide-svelte';
  
  export let title = "Modal Title";
  export let width = "500px";
  export let isLoading = false;
  export let saveLabel = "Save";
  
  const dispatch = createEventDispatcher();

  function close() { dispatch('close'); }
  
  // PERBAIKAN PENTING: Fungsi dispatch save
  function save() { dispatch('save'); } 
</script>

<div class="fixed inset-0 z-[100] flex items-center justify-center bg-black/70 backdrop-blur-sm" 
     transition:fade={{ duration: 150 }}>
  
  <div class="bg-[#1e1e2d] w-[95%] border border-gray-700 rounded-xl shadow-2xl flex flex-col max-h-[90vh]" 
       style="max-width: {width};"
       transition:fly={{ y: 20, duration: 300 }}>
    
    <div class="p-5 border-b border-gray-700 flex justify-between items-center bg-[#252536] rounded-t-xl">
      <h3 class="text-xl font-bold text-white">{title}</h3>
      <button on:click={close} class="text-gray-400 hover:text-white transition-colors">
        <X size={24} />
      </button>
    </div>

    <div class="p-6 overflow-y-auto custom-scrollbar space-y-5">
       <slot />
    </div>

    <div class="p-5 border-t border-gray-700 bg-[#252536] rounded-b-xl flex justify-end gap-3">
      <button on:click={close} type="button" class="px-6 py-2 rounded-lg border border-gray-500 text-gray-300 hover:bg-gray-700 text-sm font-medium transition-colors">
        Cancel
      </button>
      
      <button on:click={save} disabled={isLoading} class="px-6 py-2 rounded-lg bg-white text-black font-bold hover:bg-gray-200 text-sm flex items-center gap-2 shadow-lg transition-transform hover:scale-105 disabled:opacity-50 disabled:cursor-not-allowed">
          {isLoading ? "Saving..." : saveLabel}
      </button>
    </div>
  </div>
</div>