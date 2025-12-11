<script>
  import { slide } from 'svelte/transition';
  import { createEventDispatcher } from 'svelte';
  
  import { 
    LayoutDashboard, Database, Box, Truck, 
    ClipboardList, Map, Cuboid, ChevronDown, ChevronRight, FileText,
    LogOut, User, Settings
  } from 'lucide-svelte';

  const dispatch = createEventDispatcher();
  
  export let currentUser; 
  export let currentActivePage = 'dashboard';

  const menus = [
    { title: 'Dashboard', icon: LayoutDashboard, path: 'dashboard' },
    {
      title: 'Master Data',
      icon: Database,
      submenu: [
        // MASTER DATA: Mengikuti nama rute di App.svelte
        { name: 'Parts Database', path: 'part-database' },       // File: PartDatabase.svelte
        { name: 'Shipping Boxes', path: 'shipping-boxes' },       // File: ShippingBoxes.svelte
        { name: 'Segments Config', path: 'segmen-config' },       // File: SegmenConfig.svelte
        { name: 'Containers Types', path: 'container-types' },   // File: ContainersTypes.svelte
        { name: 'Picking Lines', path: 'picking-lines' },         // File: PickingLines.svelte
        { name: 'Packing Lines', path: 'packing-lines' }          // File: PackingLines.svelte
      ]
    },
    // ROOT ROUTES: Mengikuti nama rute di App.svelte
    { title: '3D Simulation', icon: Cuboid, path: 'simulation-main' }, // File: 3DSimulations.svelte
    { title: 'Shipment Header', icon: FileText, path: 'header' },

    {
      title: 'History Logs',
      icon: ClipboardList,
      submenu: [
        // HISTORY LOGS: Mengikuti nama rute di App.svelte
        { name: 'Simulation Runs', path: 'simulation-runs' },     // File: SimulationsRuns.svelte
        { name: 'Item Mappings', path: 'item-mappings' },         // File: ItemMappings.svelte
        { name: 'Picking Instructions', path: 'picking-instruction' }, // File: PickingInstruction.svelte
        { name: 'Packing Instructions', path: 'packing-instruction' }  // File: PackingInstruction.svelte
      ]
    },
    {
      title: 'Yellow Line Monitor',
      icon: Map,
      submenu: [
        // YELLOW LINE: Mengikuti nama rute di App.svelte
        { name: 'Picking Status', path: 'picking-status' },       // File: PickingStatus.svelte
        { name: 'Packing Status', path: 'packing-status' }        // File: PackingStatus.svelte
      ]
    },
    {
      title: 'Live Containers',
      icon: Truck,
      submenu: [
        // LIVE CONTAINERS: Mengikuti nama rute di App.svelte
        { name: '3D Views & Tracking', path: '3d-views-tracking' }, // File: 3DViews&Tracking.svelte
        { name: 'Container List', path: 'container-list' }          // File: ContainerList.svelte
      ]
    }
  ];

  let openMenus = { 'Master Data': true }; 
  
  $: {
      menus.forEach(menu => {
          if (menu.submenu && menu.submenu.some(sub => sub.path === currentActivePage)) {
              openMenus[menu.title] = true;
          }
      });
  }

  function toggle(title) { openMenus[title] = !openMenus[title]; }
  function handleMenuClick(path) { dispatch('navigate', path); }
  function handleLogout() { if (confirm('Exit system?')) dispatch('logout'); }
</script>

<aside class="w-72 h-screen flex flex-col fixed left-0 top-0 z-50 font-sans border-r border-white/5 bg-dark-secondary/80 backdrop-blur-md shadow-[5px_0_30px_rgba(0,0,0,0.5)]">
  
  <div class="p-6 flex items-center gap-4 relative overflow-hidden shrink-0">
    <div class="absolute top-[-50%] left-[-50%] w-32 h-32 bg-toyota-red/30 blur-[60px] rounded-full pointer-events-none"></div>
    <div class="w-10 h-10 bg-gradient-to-br from-white to-gray-300 rounded-xl flex items-center justify-center shadow-lg relative z-10">
       <span class="text-toyota-red font-extrabold text-2xl">T</span>
    </div>
    <div class="relative z-10">
        <h1 class="text-lg font-bold leading-tight text-white tracking-wide">TOYOTA <br><span class="text-xs font-medium text-toyota-red tracking-widest">INDONESIA</span></h1>
    </div>
  </div>

  <nav class="flex-1 px-4 py-4 space-y-2 overflow-y-auto custom-scrollbar">
    <div class="text-xs font-bold text-gray-500 uppercase tracking-wider mb-4 px-3 pt-2">Main Navigation</div>
    {#each menus as menu}
      <div class="mb-2">
        {#if menu.submenu}
          <button 
            on:click={() => toggle(menu.title)}
            class="w-full flex items-center justify-between p-3 rounded-xl transition-all duration-200 group hover:bg-white/5 {openMenus[menu.title] ? 'text-white' : 'text-gray-400'}"
          >
            <div class="flex items-center gap-3">
              <svelte:component this={menu.icon} size={20} class="group-hover:text-toyota-red transition-colors {openMenus[menu.title] ? 'text-toyota-red' : ''}" />
              <span class="font-medium text-sm">{menu.title}</span>
            </div>
            {#if openMenus[menu.title]} <ChevronDown size={16} class="text-toyota-red"/> {:else} <ChevronRight size={16} /> {/if}
          </button>

          {#if openMenus[menu.title]}
            <div transition:slide|local={{ duration: 250 }} class="ml-4 mt-1 space-y-1 pl-3 border-l border-white/10">
              {#each menu.submenu as sub}
                <button 
                  on:click={() => handleMenuClick(sub.path)}
                  class="w-full text-left py-2.5 px-4 text-sm rounded-lg transition-all duration-200 flex items-center relative overflow-hidden group
                         {currentActivePage === sub.path ? 'text-white bg-white/10 font-medium' : 'text-gray-500 hover:text-gray-200 hover:bg-white/5'}"
                >
                  {#if currentActivePage === sub.path}
                  <div class="absolute left-0 top-1/2 -translate-y-1/2 h-6 w-1 bg-toyota-red rounded-r-full shadow-[0_0_10px_#EB0A1E]"></div>
                  {/if}
                  <span class={currentActivePage === sub.path ? 'ml-2' : ''}>{sub.name}</span>
                </button>
              {/each}
            </div>
          {/if}
        {:else}
          <button 
            on:click={() => handleMenuClick(menu.path)}
            class="w-full flex items-center gap-3 p-3 rounded-xl transition-all duration-200 group hover:bg-white/5 relative overflow-hidden
                   {currentActivePage === menu.path ? 'text-white bg-white/10 font-medium' : 'text-gray-400 hover:text-gray-200'}"
          >
            {#if currentActivePage === menu.path}
                <div class="absolute left-0 top-1/2 -translate-y-1/2 h-8 w-1 bg-toyota-red rounded-r-full shadow-[0_0_12px_#EB0A1E]"></div>
            {/if}
            <svelte:component this={menu.icon} size={20} class="{currentActivePage === menu.path ? 'text-toyota-red' : 'group-hover:text-toyota-red'} transition-colors" />
            <span class="font-medium text-sm">{menu.title}</span>
          </button>
        {/if}
      </div>
    {/each}
  </nav>

  <div class="p-4 shrink-0 relative overflow-hidden mt-auto">
    <div class="absolute bottom-[-30%] right-[-20%] w-40 h-40 bg-toyota-red/10 blur-[60px] rounded-full pointer-events-none"></div>
    
    <div class="rounded-2xl bg-dark-surface/50 border border-white/5 p-4 backdrop-blur-sm shadow-lg relative z-10">
        <div class="flex items-center gap-3 mb-4">
            <div class="w-12 h-12 rounded-full bg-gradient-to-tr from-gray-700 to-gray-900 flex items-center justify-center text-white font-bold shadow-inner border border-white/10 relative">
                <User size={20} />
                <div class="absolute bottom-0 right-0 w-3.5 h-3.5 bg-green-500 border-2 border-dark-surface rounded-full animate-pulse"></div>
            </div>
            
            <div class="overflow-hidden">
                {#if currentUser}
                    <p class="text-sm font-bold text-white truncate">{currentUser?.name}</p>
                    <p class="text-xs text-toyota-red font-medium uppercase tracking-wider truncate">{currentUser?.role}</p>
                {:else}
                    <p class="text-sm font-bold text-white truncate">Guest User</p>
                    <p class="text-xs text-toyota-red font-medium uppercase tracking-wider truncate">Viewer</p>
                {/if}
            </div>

            <button class="ml-auto p-2 text-gray-400 hover:text-white hover:bg-white/10 rounded-lg transition-colors">
                <Settings size={18} />
            </button>
        </div>
      
      <button 
        on:click={handleLogout}
        class="w-full flex items-center justify-center gap-2 p-2.5 rounded-xl bg-red-500/10 text-red-500 hover:bg-red-500/20 hover:text-white transition-all duration-200 group border border-red-500/20"
      >
        <LogOut size={18} class="group-hover:-translate-x-1 transition-transform"/>
        <span class="font-semibold text-sm">Sign Out</span>
      </button>
    </div>
  </div>
</aside>

<style>
  .custom-scrollbar::-webkit-scrollbar { width: 4px; }
  .custom-scrollbar::-webkit-scrollbar-track { background: transparent; }
  .custom-scrollbar::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 10px; }
  .custom-scrollbar::-webkit-scrollbar-thumb:hover { background: #EB0A1E; }
</style>