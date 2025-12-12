<script>
  import { onMount } from 'svelte';
  
  export let title = "Page Title";
  export let subtitle = "";
  
  let currentTime = new Date();
  
  onMount(() => {
    const timer = setInterval(() => (currentTime = new Date()), 1000);
    return () => clearInterval(timer);
  });
  
  $: dateString = currentTime.toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });
  $: timeString = currentTime.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" });
</script>

<div class="flex flex-col md:flex-row justify-between items-end gap-4 p-1 pb-4 mb-2 border-b border-gray-700">
  <div>
    <h1 class="text-2xl font-bold text-white tracking-wide">{title}</h1>
    <p class="text-xs text-gray-400 mt-1 flex items-center gap-2">
       {#if subtitle}
         <span>{subtitle}</span>
         <span class="w-1 h-1 rounded-full bg-gray-500"></span>
       {/if}
       <span>{dateString} - {timeString}</span>
    </p>
  </div>

  <div class="flex gap-3">
      <slot name="actions" />
  </div>
</div>