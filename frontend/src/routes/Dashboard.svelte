<script>
  import { onMount } from 'svelte';
  import { tweened } from 'svelte/motion';
  import { cubicOut } from 'svelte/easing';
  import { BarChart3, TrendingUp, PieChart, RefreshCw } from 'lucide-svelte';
  
  // Import UI Components
  import PageHeader from '../components/ui/PageHeader.svelte';
  import Button from '../components/ui/Button.svelte';

  // --- TWEENED STORES ---
  const totalHeader = tweened(0, { duration: 1500, easing: cubicOut });
  const totalDest = tweened(0, { duration: 1500, easing: cubicOut });
  const totalBox = tweened(0, { duration: 1500, easing: cubicOut });

  // State (pakai objek sesuai backend)
  let dataHeader = [];        // [{ label, value }]
  let dataDest = [];          // [{ label, value }]
  let dataBox = [];           // [{ label, value }]
  let utilData = [];          // [{ label, value }]
  let perfData = [];          // [{ label, value }]
  let isRefreshing = false;

  async function loadAnalytics() {
    isRefreshing = true;
    try {
      const res = await fetch('http://127.0.0.1:8000/api/kpi/dashboard-analytics');
      if (res.ok) {
        const data = await res.json();

        // Assign dengan fallback array kosong
        dataHeader = data.chart_header || [];
        dataDest = data.chart_dest || [];
        dataBox = data.chart_box || [];
        utilData = data.chart_utilization || [];
        perfData = data.chart_performance || [];

        // Hitung total dari field value
        totalHeader.set(dataHeader.reduce((a, b) => a + (b.value ?? 0), 0));
        totalDest.set(dataDest.reduce((a, b) => a + (b.value ?? 0), 0));
        totalBox.set(dataBox.reduce((a, b) => a + (b.value ?? 0), 0));
      }
    } catch (e) {
      console.error('Failed to load analytics:', e);
    } finally {
      setTimeout(() => (isRefreshing = false), 800);
    }
  }

  onMount(() => {
    loadAnalytics();
    const interval = setInterval(loadAnalytics, 30000);
    return () => clearInterval(interval);
  });

  // Helpers
  function getMax(arr) {
    if (!arr || arr.length === 0) return 10;
    if (arr[0] && typeof arr[0] === 'object') return Math.max(...arr.map((d) => d.value ?? 0)) || 10;
    return Math.max(...arr) || 10;
  }

  function getHeight(val, max) {
    return max === 0 ? 0 : (val / max) * 100;
  }

  // Extract value-array dari array objek / angka
  function extractValues(arr) {
    if (!arr || arr.length === 0) return [];
    if (typeof arr[0] === 'object') return arr.map((d) => d.value ?? 0);
    return arr;
  }

  // Ambil nilai terakhir dengan fallback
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
  .animate-draw {
    stroke-dasharray: 1000;
    stroke-dashoffset: 1000;
    animation: draw 2s ease-out forwards;
  }
  @keyframes draw {
    to {
      stroke-dashoffset: 0;
    }
  }
  .pulsing-dot {
    animation: pulse-ring 2s infinite;
  }
  @keyframes pulse-ring {
    0% {
      transform: scale(0.33);
      opacity: 1;
    }
    80%,
    100% {
      transform: scale(2);
      opacity: 0;
    }
  }
</style>

<div class="flex flex-col h-[calc(100vh-80px)] space-y-4 font-sans p-4">
  <PageHeader title="Dashboard Analytics" subtitle="Real-time data visualization">
    <div slot="actions">
      <Button
        variant="secondary"
        size="sm"
        icon={RefreshCw}
        on:click={loadAnalytics}
        isLoading={isRefreshing}
      >
        Refresh Data
      </Button>
    </div>
  </PageHeader>

  <!-- Kartu Atas -->
  <div class="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6 relative z-10">
    <!-- Total Shipments -->
    <div class="bg-[#13131a]/80 backdrop-blur-md p-6 rounded-3xl border border-white/5 shadow-xl flex flex-col h-72">
      <div class="flex justify-between items-start mb-6">
        <div>
          <h3 class="text-gray-400 text-xs font-bold uppercase tracking-widest mb-1">
            Total Shipments
          </h3>
          <div class="text-3xl font-black text-white">{$totalHeader.toFixed(0)}</div>
        </div>
        <div class="p-2 bg-toyota-red/10 rounded-lg text-toyota-red">
          <BarChart3 size={20} />
        </div>
      </div>
      <div class="flex-1 flex items-end justify-between gap-3 px-1 pb-2">
        {#if dataHeader.length === 0}
          <p class="text-gray-500 text-xs w-full text-center">No Data Available</p>
        {:else}
          {#each dataHeader as item}
            <div class="flex flex-col items-center gap-2 w-full group cursor-pointer">
              <div class="w-full relative h-32 flex items-end">
                <div
                  class="w-full bg-gradient-to-t from-gray-700 to-gray-500 rounded-md transition-all duration-500 group-hover:from-toyota-red group-hover:to-red-500"
                  style={`height: ${getHeight(item.value, getMax(dataHeader))}%`}
                />
                <span
                  class="absolute -top-6 left-1/2 -translate-x-1/2 text-[10px] text-white opacity-0 group-hover:opacity-100 transition-all transform translate-y-2 group-hover:translate-y-0 bg-black/70 px-2 py-1 rounded shadow-md"
                  >{item.value}</span
                >
              </div>
              <span class="text-[10px] text-gray-500 font-mono">{item.label}</span>
            </div>
          {/each}
        {/if}
      </div>
    </div>

    <!-- Top Destinations -->
    <div class="bg-[#13131a]/80 backdrop-blur-md p-6 rounded-3xl border border-white/5 shadow-xl flex flex-col h-72">
      <div class="flex justify-between items-start mb-6">
        <div>
          <h3 class="text-gray-400 text-xs font-bold uppercase tracking-widest mb-1">
            Top Destinations
          </h3>
          <div class="text-3xl font-black text-white">{$totalDest.toFixed(0)}</div>
        </div>
        <div class="p-2 bg-blue-500/10 rounded-lg text-blue-400">
          <TrendingUp size={20} />
        </div>
      </div>
      <div class="flex-1 flex items-end justify-between gap-3 px-1 pb-2">
        {#if dataDest.length === 0}
          <p class="text-gray-500 text-xs w-full text-center">No Data Available</p>
        {:else}
          {#each dataDest as item}
            <div class="flex flex-col items-center gap-2 w-full group cursor-pointer">
              <div class="w-full relative h-32 flex items-end">
                <div
                  class="w-full bg-gradient-to-t from-gray-700 to-gray-500 rounded-md transition-all duration-500 group-hover:from-blue-600 group-hover:to-blue-400"
                  style={`height: ${getHeight(item.value, getMax(dataDest))}%`}
                />
                <span
                  class="absolute -top-6 left-1/2 -translate-x-1/2 text-[10px] text-white opacity-0 group-hover:opacity-100 transition-all transform translate-y-2 group-hover:translate-y-0 bg-black/70 px-2 py-1 rounded shadow-md"
                  >{item.value}</span
                >
              </div>
              <span
                class="text-[10px] text-gray-500 font-mono truncate w-10 text-center"
                title={item.label}
                >{item.label.substring(0, 3)}</span
              >
            </div>
          {/each}
        {/if}
      </div>
    </div>

    <!-- Container Mix -->
    <div class="bg-[#13131a]/80 backdrop-blur-md p-6 rounded-3xl border border-white/5 shadow-xl flex flex-col h-72">
      <div class="flex justify-between items-start mb-6">
        <div>
          <h3 class="text-gray-400 text-xs font-bold uppercase tracking-widest mb-1">
            Container Mix
          </h3>
          <div class="text-3xl font-black text-white">{$totalBox.toFixed(0)}</div>
        </div>
        <div class="p-2 bg-purple-500/10 rounded-lg text-purple-400">
          <PieChart size={20} />
        </div>
      </div>
      <div class="flex-1 flex items-end justify-between gap-3 px-1 pb-2">
        {#if dataBox.length === 0}
          <p class="text-gray-500 text-xs w-full text-center">No Data Available</p>
        {:else}
          {#each dataBox as item}
            <div class="flex flex-col items-center gap-2 w-full group cursor-pointer">
              <div class="w-full relative h-32 flex items-end">
                <div
                  class="w-full bg-gradient-to-t from-gray-700 to-gray-500 rounded-md transition-all duration-500 group-hover:from-purple-600 group-hover:to-purple-400"
                  style={`height: ${getHeight(item.value, getMax(dataBox))}%`}
                />
                <span
                  class="absolute -top-6 left-1/2 -translate-x-1/2 text-[10px] text-white opacity-0 group-hover:opacity-100 transition-all transform translate-y-2 group-hover:translate-y-0 bg-black/70 px-2 py-1 rounded shadow-md"
                  >{item.value}</span
                >
              </div>
              <span class="text-[10px] text-gray-500 font-mono truncate w-full text-center">
                {item.label.substring(0, 4)}
              </span>
            </div>
          {/each}
        {/if}
      </div>
    </div>
  </div>

  <!-- Kartu Bawah (Line Charts) -->
  <div class="grid grid-cols-1 md:grid-cols-3 gap-6 relative z-10">
    <!-- Utilization Trend -->
    <div
      class="bg-[#13131a]/80 backdrop-blur-md p-6 rounded-3xl border border-white/5 shadow-xl h-72 flex flex-col overflow-hidden relative"
    >
      <div class="flex justify-between items-center mb-4 z-10">
        <h3 class="text-white text-sm font-bold">Utilization Trend (%)</h3>
        <span
          class="text-green-400 text-xs bg-green-500/10 px-2 py-1 rounded border border-green-500/20 font-bold"
          >{getLastValue(utilData, 0).toFixed(1)}%</span
        >
      </div>
      <div class="absolute inset-0 top-16 bottom-0 w-full px-0">
        {#if utilData.length > 1}
          <svg viewBox="0 0 100 50" class="w-full h-full" preserveAspectRatio="none">
            <path d={generateSmoothPath(utilData)} fill="url(#gradGreen)" class="opacity-40" />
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
            class="absolute right-[10%] transform -translate-x-full -translate-y-1/2"
            style={`top: calc(15% + ${50 - getDotY(utilData, 50)}%);`}
          >
            <div
              class="w-2.5 h-2.5 bg-green-400 rounded-full shadow-[0_0_10px_#4ade80]"
            ></div>
            <div
              class="w-2.5 h-2.5 bg-green-400 rounded-full absolute top-0 left-0 pulsing-dot"
            ></div>
          </div>
        {:else}
          <div
            class="h-full flex items-center justify-center text-gray-500 text-sm"
          >
            No Simulation History
          </div>
        {/if}
      </div>
      <div class="flex justify-between mt-2 text-[10px] text-gray-500 px-2">
        <span>Past</span>
        <span>Current</span>
      </div>
    </div>

    <!-- Weight Balance Index -->
    <div
      class="bg-[#13131a]/80 backdrop-blur-md p-6 rounded-3xl border border-white/5 shadow-xl h-72 flex flex-col overflow-hidden relative"
    >
      <div class="flex justify-between items-center mb-4 z-10">
        <h3 class="text-white text-sm font-bold">Weight Balance Index</h3>
        <span
          class="text-blue-400 text-xs bg-blue-500/10 px-2 py-1 rounded border border-blue-500/20 font-bold"
          >{getLastValue(perfData, 0).toFixed(1)}%</span
        >
      </div>
      <div class="absolute inset-0 top-16 bottom-0 w-full px-0">
        {#if perfData.length > 1}
          <svg viewBox="0 0 100 50" class="w-full h-full" preserveAspectRatio="none">
            <path d={generateSmoothPath(perfData)} fill="url(#gradBlue)" class="opacity-40" />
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
            class="absolute right-[10%] transform -translate-x-full -translate-y-1/2"
            style={`top: calc(15% + ${50 - getDotY(perfData, 50)}%);`}
          >
            <div
              class="w-2.5 h-2.5 bg-blue-400 rounded-full shadow-[0_0_10px_#60a5fa]"
            ></div>
          </div>
        {:else}
          <div
            class="h-full flex items-center justify-center text-gray-500 text-sm"
          >
            No Simulation History
          </div>
        {/if}
      </div>
    </div>

    <!-- Eff. vs Load Comparison -->
    <div
      class="bg-[#13131a]/80 backdrop-blur-md p-6 rounded-3xl border border-white/5 shadow-xl h-72 flex flex-col overflow-hidden relative"
    >
      <div class="flex justify-between items-center mb-4 z-10">
        <h3 class="text-white text-sm font-bold">Eff. vs Load Comparison</h3>
      </div>
      <div class="absolute inset-0 top-16 bottom-0 w-full px-0">
        {#if utilData.length > 1 && perfData.length > 1}
          <svg viewBox="0 0 100 50" class="w-full h-full" preserveAspectRatio="none">
            <path
              d={generateSmoothPath(utilData)}
              fill="url(#gradBlueSmall)"
              class="opacity-30"
            />
            <path
              d={generateSmoothLine(utilData)}
              fill="none"
              stroke="#3b82f6"
              stroke-width="0.6"
              stroke-dasharray="2,1"
            />
            <path
              d={generateSmoothPath(perfData)}
              fill="url(#gradRedSmall)"
              class="opacity-30"
            />
            <path
              d={generateSmoothLine(perfData)}
              fill="none"
              stroke="#f43f5e"
              stroke-width="0.8"
              class="animate-draw"
            />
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
          <div class="flex justify-center mt-2 text-[10px] text-gray-500 px-2">
            <span>Current Trend Comparison</span>
          </div>
        {:else}
          <div
            class="h-full flex items-center justify-center text-gray-500 text-sm"
          >
            No Simulation Data Available
          </div>
        {/if}
      </div>
    </div>
  </div>
</div>
