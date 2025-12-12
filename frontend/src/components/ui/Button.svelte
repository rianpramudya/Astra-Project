<script>
  /** @type {'button' | 'submit' | 'reset'} */
  export let type = "button";
  
  export let variant = "primary"; 
  export let size = "md"; 
  export let disabled = false;
  export let isLoading = false;
  
  /** @type {import('svelte').ComponentType | null} */
  export let icon = null;
</script>

<button 
  type={type} 
  disabled={disabled || isLoading}
  on:click 
  {...$$restProps} 
  class="flex items-center justify-center gap-2 rounded-lg font-bold transition-all active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed shadow-md
  {size === 'sm' ? 'px-3 py-1.5 text-xs' : 'px-4 py-2.5 text-sm'}
  {variant === 'primary' ? 'bg-white text-black hover:bg-gray-200' : ''}
  {variant === 'secondary' ? 'bg-gray-800 text-white border border-gray-600 hover:bg-gray-700' : ''}
  {variant === 'danger' ? 'bg-red-600 text-white hover:bg-red-700' : ''}
  {variant === 'outline' ? 'bg-transparent border border-gray-600 text-gray-300 hover:bg-gray-800' : ''}
  {$$props.class || ''}" 
>
  {#if isLoading}
    <div class="w-4 h-4 border-2 border-current border-t-transparent rounded-full animate-spin"></div>
    <span>Loading...</span>
  {:else}
    {#if icon}
      <svelte:component this={icon} size={size === 'sm' ? 14 : 16} />
    {/if}
    <slot />
  {/if}
</button>