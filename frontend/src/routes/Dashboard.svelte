<script>
  import { onMount } from 'svelte';
  import { tweened } from 'svelte/motion';
  import { cubicOut } from 'svelte/easing';
  import { BarChart3, TrendingUp, PieChart, RefreshCw, Calendar, ArrowUpRight, Activity } from 'lucide-svelte';
  import { fade, fly } from 'svelte/transition';

  // Import UI Components
  import PageHeader from '../components/ui/PageHeader.svelte';
  import Button from '../components/ui/Button.svelte';

  // --- TWEENED STORES (Animasi Angka) ---
  const totalHeader = tweened(0, { duration: 1500, easing: cubicOut });
  const totalDest = tweened(0, { duration: 1500, easing: cubicOut });
  const totalBox = tweened(0, { duration: 1500, easing: cubicOut });

  // State Data
  let dataHeader = [];
  let dataDest = [];
  let dataBox = [];
  let utilData = [];
  let perfData = [];
  
  // State UI
  let isRefreshing = false;
  let isInitialLoad = true; // Untuk Skeleton Loader saat pertama buka

  // --- 1. DATA MAPPING (Agar nama negara tidak kepanjangan) ---
  const destinationMap = {
    "Toyota Motor Philippines": "PH (Toyota)",
    "Toyota Motor Thailand": "TH (Toyota)",
    "Toyota Motor Vietnam": "VN (Toyota)",
    "Port of Tanjung Priok": "ID (Priok)",
    "Port of Patimban": "ID (Patimban)",
    "Port of Singapore": "SG (PSA)",
    "Port of Nagoya": "JP (Nagoya)",
    "Port of Laem Chabang": "TH (Laem)",
    "Auto2000 Distribution Center": "ID (Auto2000)",
    "Astra Otoparts": "ID (Astra)"
  };

  function getShortLabel(fullName) {
    // Jika ada di kamus map, pakai singkatan. Jika tidak, potong teks jika terlalu panjang.
    return destinationMap[fullName] || (fullName.length > 8 ? fullName.substring(0, 8) + '..' : fullName);
  }

  // --- 2. LOAD DATA ---
  async function loadAnalytics() {
    isRefreshing = true;
    try {
      const res = await fetch('http://127.0.0.1:8000/api/kpi/dashboard-analytics');
      if (res.ok) {
        const data = await res.json();

        dataHeader = data.chart_header || [];
        dataDest = data.chart_dest || [];
        dataBox = data.chart_box || [];
        utilData = data.chart_utilization || [];
        perfData = data.chart_performance || [];

        // Update animasi angka
        totalHeader.set(dataHeader.reduce((a, b) => a + (b.value ?? 0), 0));
        totalDest.set(dataDest.reduce((a, b) => a + (b.value ?? 0), 0));
        totalBox.set(dataBox.reduce((a, b) => a + (b.value ?? 0), 0));
      }
    } catch (e) {
      console.error('Failed to load analytics:', e);
    } finally {
      // Delay sedikit agar animasi loading terasa smooth
      setTimeout(() => {
        isRefreshing = false;
        isInitialLoad = false;
      }, 800);
    }
  }

  onMount(() => {
    loadAnalytics();
    // Auto refresh setiap 30 detik agar terasa "Live"
    const interval = setInterval(loadAnalytics, 30000);
    return () => clearInterval(interval);
  });

  // --- 3. CHART HELPERS ---
  function getMax(arr) {
    if (!arr || arr.length === 0) return 10;
    if (arr[0] && typeof arr[0] === 'object') return Math.max(...arr.map((d) => d.value ?? 0)) || 10;
    return Math.max(...arr) || 10;
  }

  function getHeight(val, max) {
    return max === 0 ? 0 : (val / max) * 100;
  }

  function extractValues(arr) {
    if (!arr || arr.length === 0) return [];
    if (typeof arr[0] === 'object') return arr.map((d) => d.value ?? 0);
    return arr;
  }

  function getLastValue(arr, fallback = 0) {
    if (!arr || arr.length === 0) return fallback;
    if (typeof arr[0] === 'object') {
      const last = arr[arr.length - 1];
      return last?.value ?? fallback;
    }
    return arr[arr.length - 1] ?? fallback;
  }

  function getDotY(rawData, height = 50) {
    const data = extractValues(rawData);
    if (!data || data.length === 0) return height;
    const lastVal = data[data.length - 1];
    const maxVal = Math.max(...data) || 100;
    return height - ((lastVal / maxVal) * height * 0.8);
  }

  // Fungsi membuat garis kurva halus (Bezier Curve)
  function generateSmoothPath(rawData, height = 50, width = 100) {
    const data = extractValues(rawData);
    if (!data || data.length < 2) return `M0,${height} L${width},${height}`;
    const maxVal = Math.max(...data) || 100;
    const stepX = width / (data.length - 1);
    let path = `M0,${height} L0,${height - ((data[0] / maxVal) * height * 0.8)}`;
    for (let i = 0; i < data.length - 1; i++) {
      const x0 = i * stepX;
      const y0 = height - ((data[i] / maxVal) * height * 0.8);
      const x1 = (i + 1) * stepX;
      const y1 = height - ((data[i + 1] / maxVal) * height * 0.8);
      const xc = (x0 + x1) / 2;
      path += ` C${xc},${y0} ${xc},${y1} ${x1},${y1}`;
    }
    path += ` L${width},${height} Z`;
    return path;
  }

  function generateSmoothLine(rawData, height = 50, width = 100) {
    const data = extractValues(rawData);
    if (!data || data.length < 2) return '';
    const maxVal = Math.max(...data) || 100;
    const stepX = width / (data.length - 1);
    let path = `M0,${height - ((data[0] / maxVal) * height * 0.8)}`;
    for (let i = 0; i < data.length - 1; i++) {
      const x0 = i * stepX;
      const y0 = height - ((data[i] / maxVal) * height * 0.8);
      const x1 = (i + 1) * stepX;
      const y1 = height - ((data[i + 1] / maxVal) * height * 0.8);
      const xc = (x0 + x1) / 2;
      path += ` C${xc},${y0} ${xc},${y1} ${x1},${y1}`;
    }
    return path;
  }
</script>

<style>
  /* Animasi garis chart berjalan */
  .animate-draw {
    stroke-dasharray: 1000;
    stroke-dashoffset: 1000;
    animation: draw 2s ease-out forwards;
  }
  @keyframes draw { to { stroke-dashoffset: 0; } }

  /* Titik berdenyut (Pulsing Dot) */
  .pulsing-dot {
    animation: pulse-ring 2s infinite;
  }
  @keyframes pulse-ring {
    0% { transform: scale(0.33); opacity: 1; }
    80%, 100% { transform: scale(2); opacity: 0; }
  }
  
  /* Skeleton Loading Animation (Efek Shimmer Mewah) */
  .skeleton {
    background: linear-gradient(90deg, #1e1e2d 25%, #2b2b40 50%, #1e1e2d 75%);
    background-size: 200% 100%;
    animation: loading 1.5s infinite;
  }
  @keyframes loading {
    0% { background-position: 200% 0; }
    100% { background-position: -200% 0; }
  }
</style>

<div class="flex flex-col h-[calc(100vh-80px)] space-y-4 font-sans p-4 relative">
  
  <PageHeader title="Dashboard Analytics" subtitle="Real-time logistics monitoring">
    <div slot="actions" class="flex items-center gap-3">
      
      <div class="flex items-center gap-2 px-3 py-1.5 bg-[#1e1e2d] rounded-full border border-green-500/20 shadow-[0_0_10px_rgba(74,222,128,0.1)]">
        <div class="relative flex h-2 w-2">
          <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
          <span class="relative inline-flex rounded-full h-2 w-2 bg-green-500"></span>
        </div>
        <span class="text-[10px] font-bold text-green-400 tracking-wider">LIVE</span>
      </div>

      <div class="hidden md:flex items-center gap-2 px-3 py-1.5 bg-[#1e1e2d] rounded-lg border border-gray-700 text-gray-400 text-xs font-medium cursor-pointer hover:border-gray-500 transition-colors">
        <Calendar size={14} />
        <span>Last 7 Days</span>
      </div>

      <Button
        variant="secondary"
        size="sm"
        icon={RefreshCw}
        on:click={loadAnalytics}
        isLoading={isRefreshing}
      >
        Refresh
      </Button>
    </div>
  </PageHeader>

  <div class="grid grid-cols-1 md:grid-cols-3 gap-6 mb-2 relative z-10">
    
    <div class="bg-[#13131a]/80 backdrop-blur-md p-6 rounded-3xl border border-white/5 shadow-xl flex flex-col h-72 group hover:border-white/10 transition-all duration-300">
      <div class="flex justify-between items-start mb-6">
        <div>
          <h3 class="text-gray-400 text-xs font-bold uppercase tracking-widest mb-1 flex items-center gap-2">
            Total Shipments
            <span class="text-[10px] text-green-400 bg-green-500/10 px-1.5 py-0.5 rounded flex items-center gap-0.5 border border-green-500/20">
              <ArrowUpRight size={10} /> 12%
            </span>
          </h3>
          {#if isInitialLoad}
            <div class="h-8 w-24 skeleton rounded mt-1"></div>
          {:else}
            <div class="text-3xl font-black text-white">{$totalHeader.toFixed(0)}</div>
          {/if}
        </div>
        <div class="p-2 bg-toyota-red/10 rounded-xl text-toyota-red ring-1 ring-toyota-red/20 shadow-lg shadow-toyota-red/10">
          <BarChart3 size={20} />
        </div>
      </div>
      
      <div class="flex-1 flex items-end justify-between gap-2 px-1 pb-2">
        {#if isInitialLoad}
          {#each Array(7) as _}
            <div class="w-full h-32 skeleton rounded-md opacity-30"></div>
          {/each}
        {:else if dataHeader.length === 0}
          <div class="w-full h-full flex flex-col items-center justify-center text-gray-600">
            <Activity size={24} class="opacity-20 mb-2"/>
            <span class="text-xs">No shipment activity</span>
          </div>
        {:else}
          {#each dataHeader as item}
            <div class="flex flex-col items-center gap-2 w-full group/bar cursor-pointer relative">
              
              <div class="absolute -top-10 left-1/2 -translate-x-1/2 bg-gray-900 text-white text-[10px] py-1.5 px-3 rounded-lg opacity-0 group-hover/bar:opacity-100 transition-all transform translate-y-2 group-hover/bar:translate-y-0 pointer-events-none z-20 whitespace-nowrap shadow-xl border border-gray-700">
                <span class="font-bold">{item.value}</span> Shipments
                <div class="text-gray-400 text-[9px]">{item.label}</div>
                <div class="absolute bottom-[-4px] left-1/2 -translate-x-1/2 w-2 h-2 bg-gray-900 rotate-45 border-r border-b border-gray-700"></div>
              </div>
              
              <div class="w-full relative h-32 flex items-end bg-gray-800/30 rounded-md overflow-hidden">
                <div
                  class="w-full bg-gradient-to-t from-gray-700 to-gray-500 rounded-sm transition-all duration-700 group-hover/bar:from-toyota-red group-hover/bar:to-red-500"
                  style={`height: ${getHeight(item.value, getMax(dataHeader))}%`}
                />
              </div>
              <span class="text-[9px] text-gray-500 font-mono group-hover/bar:text-white transition-colors">{item.label}</span>
            </div>
          {/each}
        {/if}
      </div>
    </div>

    <div class="bg-[#13131a]/80 backdrop-blur-md p-6 rounded-3xl border border-white/5 shadow-xl flex flex-col h-72 group hover:border-white/10 transition-all duration-300">
      <div class="flex justify-between items-start mb-6">
        <div>
          <h3 class="text-gray-400 text-xs font-bold uppercase tracking-widest mb-1">
            Top Destinations
          </h3>
          {#if isInitialLoad}
            <div class="h-8 w-24 skeleton rounded mt-1"></div>
          {:else}
            <div class="text-3xl font-black text-white">{$totalDest.toFixed(0)}</div>
          {/if}
        </div>
        <div class="p-2 bg-blue-500/10 rounded-xl text-blue-400 ring-1 ring-blue-500/20 shadow-lg shadow-blue-500/10">
          <TrendingUp size={20} />
        </div>
      </div>
      
      <div class="flex-1 flex items-end justify-between gap-2 px-1 pb-2">
        {#if isInitialLoad}
          {#each Array(5) as _}
            <div class="w-full h-32 skeleton rounded-md opacity-30"></div>
          {/each}
        {:else if dataDest.length === 0}
          <div class="w-full h-full flex flex-col items-center justify-center text-gray-600">
            <span class="text-xs">No destination data</span>
          </div>
        {:else}
          {#each dataDest as item}
            <div class="flex flex-col items-center gap-2 w-full group/bar cursor-pointer relative">
              
              <div class="absolute -top-12 left-1/2 -translate-x-1/2 bg-gray-900 text-white text-[10px] py-1.5 px-3 rounded-lg opacity-0 group-hover/bar:opacity-100 transition-all transform translate-y-2 group-hover/bar:translate-y-0 pointer-events-none z-20 whitespace-nowrap shadow-xl border border-gray-700 min-w-max text-center">
                {item.label}
                <div class="font-bold text-blue-400 mt-0.5">{item.value} shipments</div>
                <div class="absolute bottom-[-4px] left-1/2 -translate-x-1/2 w-2 h-2 bg-gray-900 rotate-45 border-r border-b border-gray-700"></div>
              </div>

              <div class="w-full relative h-32 flex items-end bg-gray-800/30 rounded-md overflow-hidden">
                <div
                  class="w-full bg-gradient-to-t from-gray-700 to-gray-500 rounded-sm transition-all duration-700 group-hover/bar:from-blue-600 group-hover/bar:to-cyan-400"
                  style={`height: ${getHeight(item.value, getMax(dataDest))}%`}
                />
              </div>
              <span
                class="text-[9px] text-gray-500 font-mono truncate w-full text-center group-hover/bar:text-white transition-colors"
                >{getShortLabel(item.label).substring(0, 3)}</span
              >
            </div>
          {/each}
        {/if}
      </div>
    </div>

    <div class="bg-[#13131a]/80 backdrop-blur-md p-6 rounded-3xl border border-white/5 shadow-xl flex flex-col h-72 group hover:border-white/10 transition-all duration-300">
      <div class="flex justify-between items-start mb-6">
        <div>
          <h3 class="text-gray-400 text-xs font-bold uppercase tracking-widest mb-1">
            Container Mix
          </h3>
          {#if isInitialLoad}
            <div class="h-8 w-24 skeleton rounded mt-1"></div>
          {:else}
            <div class="text-3xl font-black text-white">{$totalBox.toFixed(0)}</div>
          {/if}
        </div>
        <div class="p-2 bg-purple-500/10 rounded-xl text-purple-400 ring-1 ring-purple-500/20 shadow-lg shadow-purple-500/10">
          <PieChart size={20} />
        </div>
      </div>
      
      <div class="flex-1 flex items-end justify-between gap-3 px-1 pb-2">
        {#if isInitialLoad}
          {#each Array(3) as _}
            <div class="w-full h-32 skeleton rounded-md opacity-30"></div>
          {/each}
        {:else if dataBox.length === 0}
          <div class="w-full h-full flex flex-col items-center justify-center text-gray-600">
            <span class="text-xs">No container data</span>
          </div>
        {:else}
          {#each dataBox as item}
            <div class="flex flex-col items-center gap-2 w-full group/bar cursor-pointer relative">
              <div class="absolute -top-8 left-1/2 -translate-x-1/2 bg-gray-900 text-white text-[10px] py-1 px-2 rounded opacity-0 group-hover/bar:opacity-100 transition-all transform translate-y-2 group-hover/bar:translate-y-0 pointer-events-none z-20 whitespace-nowrap shadow-lg border border-gray-700">
                {item.value} Units
              </div>

              <div class="w-full relative h-32 flex items-end bg-gray-800/30 rounded-md overflow-hidden">
                <div
                  class="w-full bg-gradient-to-t from-gray-700 to-gray-500 rounded-sm transition-all duration-700 group-hover/bar:from-purple-600 group-hover/bar:to-fuchsia-400"
                  style={`height: ${getHeight(item.value, getMax(dataBox))}%`}
                />
              </div>
              <span class="text-[9px] text-gray-500 font-mono truncate w-full text-center group-hover/bar:text-white transition-colors">
                {item.label}
              </span>
            </div>
          {/each}
        {/if}
      </div>
    </div>
  </div>

  <div class="grid grid-cols-1 md:grid-cols-3 gap-6 relative z-10">
    
    <div class="bg-[#13131a]/80 backdrop-blur-md p-6 rounded-3xl border border-white/5 shadow-xl h-72 flex flex-col overflow-hidden relative group hover:border-green-500/30 transition-all duration-500">
      <div class="flex justify-between items-center mb-4 z-10">
        <h3 class="text-white text-sm font-bold flex items-center gap-2">
          Utilization Trend
          <span class="w-1.5 h-1.5 rounded-full bg-green-500 animate-pulse"></span>
        </h3>
        {#if !isInitialLoad}
          <span class="text-green-400 text-xs bg-green-500/10 px-2 py-1 rounded border border-green-500/20 font-bold font-mono">
            {getLastValue(utilData, 0).toFixed(1)}%
          </span>
        {/if}
      </div>
      
      <div class="absolute inset-0 top-16 bottom-0 w-full px-0">
        {#if isInitialLoad}
          <div class="w-full h-full skeleton opacity-10"></div>
        {:else if utilData.length > 1}
          <svg viewBox="0 0 100 50" class="w-full h-full" preserveAspectRatio="none">
            <path d={generateSmoothPath(utilData)} fill="url(#gradGreen)" class="opacity-30 group-hover:opacity-50 transition-opacity duration-500" />
            <path
              d={generateSmoothLine(utilData)}
              fill="none"
              stroke="#4ade80"
              stroke-width="0.8"
              class="animate-draw"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
            <defs>
              <linearGradient id="gradGreen" x1="0%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" style="stop-color:#4ade80;stop-opacity:0.5" />
                <stop offset="100%" style="stop-color:#4ade80;stop-opacity:0" />
              </linearGradient>
            </defs>
          </svg>
          <div
            class="absolute right-[2%] transform -translate-x-full -translate-y-1/2 transition-all duration-1000"
            style={`top: calc(15% + ${50 - getDotY(utilData, 50)}%);`}
          >
            <div class="w-2 h-2 bg-green-400 rounded-full shadow-[0_0_15px_#4ade80]"></div>
            <div class="w-2 h-2 bg-green-400 rounded-full absolute top-0 left-0 pulsing-dot"></div>
          </div>
        {:else}
          <div class="h-full flex items-center justify-center text-gray-600 text-xs">No Simulation History</div>
        {/if}
      </div>
      
      <div class="flex justify-between mt-auto text-[9px] text-gray-600 px-2 font-mono uppercase tracking-wider relative z-10">
        <span>7 Days Ago</span>
        <span>Today</span>
      </div>
    </div>

    <div class="bg-[#13131a]/80 backdrop-blur-md p-6 rounded-3xl border border-white/5 shadow-xl h-72 flex flex-col overflow-hidden relative group hover:border-blue-500/30 transition-all duration-500">
      <div class="flex justify-between items-center mb-4 z-10">
        <h3 class="text-white text-sm font-bold flex items-center gap-2">
          Weight Balance
        </h3>
        {#if !isInitialLoad}
          <span class="text-blue-400 text-xs bg-blue-500/10 px-2 py-1 rounded border border-blue-500/20 font-bold font-mono">
            {getLastValue(perfData, 0).toFixed(1)}%
          </span>
        {/if}
      </div>
      
      <div class="absolute inset-0 top-16 bottom-0 w-full px-0">
        {#if isInitialLoad}
          <div class="w-full h-full skeleton opacity-10"></div>
        {:else if perfData.length > 1}
          <svg viewBox="0 0 100 50" class="w-full h-full" preserveAspectRatio="none">
            <path d={generateSmoothPath(perfData)} fill="url(#gradBlue)" class="opacity-30 group-hover:opacity-50 transition-opacity duration-500" />
            <path
              d={generateSmoothLine(perfData)}
              fill="none"
              stroke="#60a5fa"
              stroke-width="0.8"
              class="animate-draw"
            />
            <defs>
              <linearGradient id="gradBlue" x1="0%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" style="stop-color:#60a5fa;stop-opacity:0.5" />
                <stop offset="100%" style="stop-color:#60a5fa;stop-opacity:0" />
              </linearGradient>
            </defs>
          </svg>
          <div
            class="absolute right-[2%] transform -translate-x-full -translate-y-1/2 transition-all duration-1000"
            style={`top: calc(15% + ${50 - getDotY(perfData, 50)}%);`}
          >
            <div class="w-2 h-2 bg-blue-400 rounded-full shadow-[0_0_15px_#60a5fa]"></div>
          </div>
        {:else}
          <div class="h-full flex items-center justify-center text-gray-600 text-xs">No Simulation History</div>
        {/if}
      </div>
      
      <div class="flex justify-between mt-auto text-[9px] text-gray-600 px-2 font-mono uppercase tracking-wider relative z-10">
        <span>7 Days Ago</span>
        <span>Today</span>
      </div>
    </div>

    <div class="bg-[#13131a]/80 backdrop-blur-md p-6 rounded-3xl border border-white/5 shadow-xl h-72 flex flex-col overflow-hidden relative group hover:border-purple-500/30 transition-all duration-500">
      <div class="flex justify-between items-center mb-4 z-10">
        <h3 class="text-white text-sm font-bold">Trend Comparison</h3>
        <div class="flex gap-2">
          <span class="w-2 h-2 rounded-full bg-blue-500"></span>
          <span class="w-2 h-2 rounded-full bg-rose-500"></span>
        </div>
      </div>
      
      <div class="absolute inset-0 top-16 bottom-0 w-full px-0">
        {#if isInitialLoad}
          <div class="w-full h-full skeleton opacity-10"></div>
        {:else if utilData.length > 1 && perfData.length > 1}
          <svg viewBox="0 0 100 50" class="w-full h-full" preserveAspectRatio="none">
            <path d={generateSmoothPath(utilData)} fill="url(#gradBlueSmall)" class="opacity-20" />
            <path d={generateSmoothLine(utilData)} fill="none" stroke="#3b82f6" stroke-width="0.6" stroke-dasharray="2,1" />
            
            <path d={generateSmoothPath(perfData)} fill="url(#gradRedSmall)" class="opacity-20" />
            <path d={generateSmoothLine(perfData)} fill="none" stroke="#f43f5e" stroke-width="0.8" class="animate-draw" />
            
            <defs>
              <linearGradient id="gradBlueSmall" x1="0%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" style="stop-color:#3b82f6;stop-opacity:0.3" />
                <stop offset="100%" style="stop-color:transparent" />
              </linearGradient>
              <linearGradient id="gradRedSmall" x1="0%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" style="stop-color:#f43f5e;stop-opacity:0.3" />
                <stop offset="100%" style="stop-color:transparent" />
              </linearGradient>
            </defs>
          </svg>
        {:else}
          <div class="h-full flex items-center justify-center text-gray-600 text-xs">No Comparison Data</div>
        {/if}
      </div>
      
      <div class="flex justify-center mt-auto text-[9px] text-gray-600 px-2 font-mono uppercase tracking-wider relative z-10 mb-2">
        <span>Efficiency vs Balance</span>
      </div>
    </div>
  </div>
</div>