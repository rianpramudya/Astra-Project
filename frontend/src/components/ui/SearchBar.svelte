<script>
  import { Search } from "lucide-svelte";
  export let value = "";
  export let placeholder = "Search...";
</script>

<div class="relative group w-full md:w-64">
  <div class="absolute inset-0 bg-white/5 blur-sm rounded-lg opacity-0 group-focus-within:opacity-100 transition-opacity"></div>
  <div class="relative flex items-center bg-[#2b2b40] border border-gray-600 rounded-lg overflow-hidden">
    <div class="pl-3 text-gray-400">
      <Search size={16} />
    </div>
    <input 
      type="text" 
      bind:value 
      {placeholder} 
      on:input
      class="w-full py-2.5 px-3 bg-transparent text-sm text-white focus:outline-none placeholder-gray-500" 
    />
  </div>
</div>