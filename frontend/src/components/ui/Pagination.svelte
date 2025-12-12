<script>
  import { ChevronLeft, ChevronRight } from "lucide-svelte";
  import { createEventDispatcher } from "svelte";

  export let currentPage = 1;
  export let totalPages = 1;
  export let totalItems = 0;
  export let itemsPerPage = 10;

  const dispatch = createEventDispatcher();
  
  function changePage(page) {
    if (page >= 1 && page <= totalPages) {
      dispatch("change", page);
    }
  }

  $: startRecord = (currentPage - 1) * itemsPerPage + 1;
  $: endRecord = Math.min(currentPage * itemsPerPage, totalItems);
</script>

<div class="bg-[#2b2b40] border-t border-gray-700 p-3 flex justify-between items-center text-xs text-gray-400">
  <div class="flex gap-2 items-center">
    <button class="p-1 rounded hover:bg-white/10 disabled:opacity-30" disabled={currentPage === 1} on:click={() => changePage(currentPage - 1)}>
        <ChevronLeft size={16}/>
    </button>
    
    <span class="bg-white text-black px-3 py-0.5 rounded font-bold min-w-[30px] text-center">
        {currentPage}
    </span>
    
    <button class="p-1 rounded hover:bg-white/10 disabled:opacity-30" disabled={currentPage >= totalPages} on:click={() => changePage(currentPage + 1)}>
        <ChevronRight size={16}/>
    </button>
  </div>
  
  <span>Showing {totalItems > 0 ? startRecord : 0} - {endRecord} of {totalItems} entries</span>
</div>