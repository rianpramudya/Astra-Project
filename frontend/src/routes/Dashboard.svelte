<script>
  import { onMount } from 'svelte';
  import { Calendar, RefreshCw, TrendingUp, Activity, BarChart3, PieChart } from 'lucide-svelte';
  import { tweened } from 'svelte/motion';
  import { cubicOut } from 'svelte/easing';
  
  // --- TWEENED STORES (ANIMASI ANGKA) ---
  const totalHeader = tweened(0, { duration: 1500, easing: cubicOut });
  const totalDest = tweened(0, { duration: 1500, easing: cubicOut });
  const totalBox = tweened(0, { duration: 1500, easing: cubicOut });

  // State Data Grafik (Murni Kosong/Nol di awal)
  let dataHeader = [];
  let dataDest = [];
  let dataBox = [];
  
  // Data Grafik Garis (Inisialisasi 0 agar flat sebelum data masuk)
  let utilData = [0, 0, 0, 0, 0, 0, 0]; 
  let perfData = [0, 0, 0, 0, 0, 0, 0]; 
  
  let isRefreshing = false;

  async function loadAnalytics() {
    isRefreshing = true;
    try {
      const res = await fetch('http://127.0.0.1:8000/api/kpi/dashboard-analytics');
      if (res.ok) {
        const data = await res.json();
        
        // Update Chart Data
        dataHeader = data.chart_header;
        dataDest = data.chart_dest;
        dataBox = data.chart_box;
        
        // Update Line Chart: Data 100% dari backend
        utilData = data.chart_utilization;
        perfData = data.chart_performance;

        // Update Angka Total di Header Grafik
        totalHeader.set(dataHeader.reduce((a, b) => a + b.value, 0));
        totalDest.set(dataDest.reduce((a, b) => a + b.value, 0));
        totalBox.set(dataBox.reduce((a, b) => a + b.value, 0));
      }
    } catch (e) {
      console.error("Gagal load analytics:", e);
    } finally {
        setTimeout(() => isRefreshing = false, 800);
    }
  }

  onMount(() => {
    loadAnalytics();
    const interval = setInterval(loadAnalytics, 30000);
    return () => clearInterval(interval);
  });

  // --- HELPER GRAPH ---
  function getMax(arr) { 
      if (!arr || arr.length === 0) return 10;
      // Untuk Bar Chart, kita ambil max value dari properti 'value'
      if (arr[0] && typeof arr[0] === 'object') {
          return Math.max(...arr.map(d => d.value)) || 10;
      }
      // Untuk Line Chart, kita ambil max value dari array angka
      return Math.max(...arr) || 10; 
  }
  
  function getHeight(val, max) { 
      return (val / max) * 100; 
  }

  // Calculate position Y untuk Live Dot (Input: value terakhir dari array)
  function getDotY(data, height=50) {
      if (!data || data.length === 0) return height; // Jika kosong, di dasar
      const lastVal = data[data.length - 1];
      const maxVal = Math.max(...data) || 100;
      // Menghitung posisi Y (dibalik)
      return height - ((lastVal / maxVal) * height * 0.8); 
  }


  // Generate Smooth Path (Bezier)
  function generateSmoothPath(data, height=50, width=100) {
    if (!data || data.length < 2) return `M0,${height} L${width},${height}`;
    
    const maxVal = Math.max(...data) || 100;
    const stepX = width / (data.length - 1);
    
    let path = `M0,${height} L0,${height - ((data[0]/maxVal)*height*0.8)}`;

    for(let i = 0; i < data.length - 1; i++) {
        const x0 = i * stepX;
        const y0 = height - ((data[i] / maxVal) * height * 0.8);
        const x1 = (i + 1) * stepX;
        const y1 = height - ((data[i+1] / maxVal) * height * 0.8);
        const xc = (x0 + x1) / 2;
        path += ` C${xc},${y0} ${xc},${y1} ${x1},${y1}`;
    }

    path += ` L${width},${height} Z`;
    return path;
  }

  function generateSmoothLine(data, height=50, width=100) {
    if (!data || data.length < 2) return "";
    const maxVal = Math.max(...data) || 100;
    const stepX = width / (data.length - 1);
    let path = `M0,${height - ((data[0]/maxVal)*height*0.8)}`;

    for(let i = 0; i < data.length - 1; i++) {
        const x0 = i * stepX;
        const y0 = height - ((data[i] / maxVal) * height * 0.8);
        const x1 = (i + 1) * stepX;
        const y1 = height - ((data[i+1] / maxVal) * height * 0.8);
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
    @keyframes draw { to { stroke-dashoffset: 0; } }
    .pulsing-dot { animation: pulse-ring 2s infinite; }
    @keyframes pulse-ring {
        0% { transform: scale(0.33); opacity: 1; }
        80%, 100% { transform: scale(2); opacity: 0; }
    }
</style>

<div class="flex justify-between items-end mb-8 relative z-20">
    <div>
        <h2 class="text-3xl font-extrabold text-white tracking-tight flex items-center gap-3">
            Dashboard Analytics
            {#if !isRefreshing}
            <span class="flex h-3 w-3 relative">
                <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
                <span class="relative inline-flex rounded-full h-3 w-3 bg-green-500"></span>
            </span>
            {/if}
        </h2>
        <p class="text-gray-400 text-sm mt-1">Real-time data visualization from Database</p>
    </div>
    
    <div class="flex gap-3">
        <button on:click={loadAnalytics} class="p-2.5 bg-[#1e1e2d] border border-white/10 rounded-xl text-gray-300 hover:text-white hover:bg-white/5 transition-all active:scale-95">
            <RefreshCw size={18} class={isRefreshing ? 'animate-spin text-toyota-red' : ''}/>
        </button>
        <div class="px-4 py-2 bg-[#1e1e2d] border border-white/10 rounded-xl text-gray-300 text-sm flex items-center gap-2 font-medium">
            Live Data <Calendar size={16} class="text-toyota-red"/>
        </div>
    </div>
</div>

<div class="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6 relative z-10">
    
    <div class="bg-[#13131a]/80 backdrop-blur-md p-6 rounded-3xl border border-white/5 shadow-xl flex flex-col h-72">
        <div class="flex justify-between items-start mb-6">
            <div><h3 class="text-gray-400 text-xs font-bold uppercase tracking-widest mb-1">Total Shipments</h3><div class="text-3xl font-black text-white">{$totalHeader.toFixed(0)}</div></div>
            <div class="p-2 bg-toyota-red/10 rounded-lg text-toyota-red"><BarChart3 size={20}/></div>
        </div>
        <div class="flex-1 flex items-end justify-between gap-3 px-1 pb-2">
            {#if dataHeader.length === 0}
                <p class="text-gray-500 text-xs w-full text-center">No Data Available</p>
            {:else}
                {#each dataHeader as item}
                    <div class="flex flex-col items-center gap-2 w-full group cursor-pointer">
                        <div class="w-full relative h-32 flex items-end">
                            <div class="w-full bg-gradient-to-t from-gray-700 to-gray-500 rounded-md transition-all duration-500 group-hover:from-toyota-red group-hover:to-red-500" style="height: {getHeight(item.value, getMax(dataHeader))}%"></div>
                            <span class="absolute -top-6 left-1/2 -translate-x-1/2 text-[10px] text-white opacity-0 group-hover:opacity-100 transition-opacity transform translate-y-2 group-hover:translate-y-0 bg-black/70 px-2 py-1 rounded shadow-md">{item.value}</span>
                        </div>
                        <span class="text-[10px] text-gray-500 font-mono">{item.label}</span>
                    </div>
                {/each}
            {/if}
        </div>
    </div>

    <div class="bg-[#13131a]/80 backdrop-blur-md p-6 rounded-3xl border border-white/5 shadow-xl flex flex-col h-72">
        <div class="flex justify-between items-start mb-6">
            <div><h3 class="text-gray-400 text-xs font-bold uppercase tracking-widest mb-1">Top Destinations</h3><div class="text-3xl font-black text-white">{$totalDest.toFixed(0)}</div></div>
            <div class="p-2 bg-blue-500/10 rounded-lg text-blue-400"><TrendingUp size={20}/></div>
        </div>
        <div class="flex-1 flex items-end justify-between gap-3 px-1 pb-2">
            {#if dataDest.length === 0}
                <p class="text-gray-500 text-xs w-full text-center">No Data Available</p>
            {:else}
                {#each dataDest as item}
                    <div class="flex flex-col items-center gap-2 w-full group cursor-pointer">
                        <div class="w-full relative h-32 flex items-end">
                            <div class="w-full bg-gradient-to-t from-gray-700 to-gray-500 rounded-md transition-all duration-500 group-hover:from-blue-600 group-hover:to-blue-400" style="height: {getHeight(item.value, getMax(dataDest))}%"></div>
                            <span class="absolute -top-6 left-1/2 -translate-x-1/2 text-[10px] text-white opacity-0 group-hover:opacity-100 transition-opacity transform translate-y-2 group-hover:translate-y-0 bg-black/70 px-2 py-1 rounded shadow-md">{item.value}</span>
                        </div>
                        <span class="text-[10px] text-gray-500 font-mono truncate w-10 text-center" title={item.label}>{item.label.substring(0,3)}</span>
                    </div>
                {/each}
            {/if}
        </div>
    </div>

    <div class="bg-[#13131a]/80 backdrop-blur-md p-6 rounded-3xl border border-white/5 shadow-xl flex flex-col h-72">
        <div class="flex justify-between items-start mb-6">
            <div><h3 class="text-gray-400 text-xs font-bold uppercase tracking-widest mb-1">Container Mix</h3><div class="text-3xl font-black text-white">{$totalBox.toFixed(0)}</div></div>
            <div class="p-2 bg-purple-500/10 rounded-lg text-purple-400"><PieChart size={20}/></div>
        </div>
        <div class="flex-1 flex items-end justify-between gap-3 px-1 pb-2">
            {#if dataBox.length === 0}
                <p class="text-gray-500 text-xs w-full text-center">No Data Available</p>
            {:else}
                {#each dataBox as item}
                    <div class="flex flex-col items-center gap-2 w-full group cursor-pointer">
                        <div class="w-full relative h-32 flex items-end">
                            <div class="w-full bg-gradient-to-t from-gray-700 to-gray-500 rounded-md transition-all duration-500 group-hover:from-purple-600 group-hover:to-purple-400" style="height: {getHeight(item.value, getMax(dataBox))}%"></div>
                            <span class="absolute -top-6 left-1/2 -translate-x-1/2 text-[10px] text-white opacity-0 group-hover:opacity-100 transition-opacity transform translate-y-2 group-hover:translate-y-0 bg-black/70 px-2 py-1 rounded shadow-md">{item.value}</span>
                        </div>
                        <span class="text-[10px] text-gray-500 font-mono truncate w-full text-center">{item.label.substring(0,4)}</span>
                    </div>
                {/each}
            {/if}
        </div>
    </div>
</div>

<div class="grid grid-cols-1 md:grid-cols-3 gap-6 relative z-10">
    
    <div class="bg-[#13131a]/80 backdrop-blur-md p-6 rounded-3xl border border-white/5 shadow-xl h-72 flex flex-col overflow-hidden relative">
        <div class="flex justify-between items-center mb-4 z-10">
            <h3 class="text-white text-sm font-bold">Utilization Trend (%)</h3>
            <span class="text-green-400 text-xs bg-green-500/10 px-2 py-1 rounded border border-green-500/20 font-bold">{utilData[utilData.length - 1].toFixed(1)}%</span>
        </div>
        
        <div class="absolute inset-0 top-16 bottom-0 w-full px-0">
            {#if utilData.length > 1}
            <svg viewBox="0 0 100 50" class="w-full h-full" preserveAspectRatio="none">
                <path d={generateSmoothPath(utilData)} fill="url(#gradGreen)" class="opacity-40" />
                <path d={generateSmoothLine(utilData)} fill="none" stroke="#4ade80" stroke-width="0.8" class="animate-draw" stroke-linecap="round" stroke-linejoin="round"/>
                
                <defs><linearGradient id="gradGreen" x1="0%" y1="0%" x2="0%" y2="100%"><stop offset="0%" style="stop-color:#4ade80;stop-opacity:0.5" /><stop offset="100%" style="stop-color:#4ade80;stop-opacity:0" /></linearGradient></defs>
            </svg>
            
            <div class="absolute right-[10%] transform -translate-x-full -translate-y-1/2" 
                 style="top: calc(15% + {50 - getDotY(utilData, 50)}%);">
                 <div class="w-2.5 h-2.5 bg-green-400 rounded-full shadow-[0_0_10px_#4ade80]"></div>
                <div class="w-2.5 h-2.5 bg-green-400 rounded-full absolute top-0 left-0 pulsing-dot"></div>
            </div>
            {:else}
                <div class="h-full flex items-center justify-center text-gray-500 text-sm">No Simulation History</div>
            {/if}
        </div>
        <div class="flex justify-between mt-2 text-[10px] text-gray-500 px-2">
            <span>Past</span>
            <span>Current ({utilData.length} Runs)</span>
        </div>
    </div>

    <div class="bg-[#13131a]/80 backdrop-blur-md p-6 rounded-3xl border border-white/5 shadow-xl h-72 flex flex-col overflow-hidden relative">
        <div class="flex justify-between items-center mb-4 z-10">
            <h3 class="text-white text-sm font-bold">Weight Balance Index</h3>
            <span class="text-blue-400 text-xs bg-blue-500/10 px-2 py-1 rounded border border-blue-500/20 font-bold">{perfData[perfData.length - 1].toFixed(1)}%</span>
        </div>
        <div class="absolute inset-0 top-16 bottom-0 w-full px-0">
            {#if perfData.length > 1}
            <svg viewBox="0 0 100 50" class="w-full h-full" preserveAspectRatio="none">
                <path d={generateSmoothPath(perfData)} fill="url(#gradBlue)" class="opacity-40" />
                <path d={generateSmoothLine(perfData)} fill="none" stroke="#60a5fa" stroke-width="0.8" class="animate-draw"/>
                <defs><linearGradient id="gradBlue" x1="0%" y1="0%" x2="0%" y2="100%"><stop offset="0%" style="stop-color:#60a5fa;stop-opacity:0.5" /><stop offset="100%" style="stop-color:#60a5fa;stop-opacity:0" /></linearGradient></defs>
            </svg>
            <div class="absolute right-[10%] transform -translate-x-full -translate-y-1/2" 
                 style="top: calc(15% + {50 - getDotY(perfData, 50)}%);">
                <div class="w-2.5 h-2.5 bg-blue-400 rounded-full shadow-[0_0_10px_#60a5fa]"></div>
            </div>
            {:else}
                <div class="h-full flex items-center justify-center text-gray-500 text-sm">No Simulation History</div>
            {/if}
        </div>
    </div>

    <div class="bg-[#13131a]/80 backdrop-blur-md p-6 rounded-3xl border border-white/5 shadow-xl h-72 flex flex-col overflow-hidden relative">
        <div class="flex justify-between items-center mb-4 z-10">
            <h3 class="text-white text-sm font-bold">Eff. vs Load Comparison</h3>
        </div>
        <div class="absolute inset-0 top-16 bottom-0 w-full px-0">
            {#if utilData.length > 1}
            <svg viewBox="0 0 100 50" class="w-full h-full" preserveAspectRatio="none">
                <path d={generateSmoothPath(utilData)} fill="url(#gradBlueSmall)" class="opacity-30" />
                <path d={generateSmoothLine(utilData)} fill="none" stroke="#3b82f6" stroke-width="0.6" stroke-dasharray="2,1"/>
                <path d={generateSmoothPath(perfData)} fill="url(#gradRedSmall)" class="opacity-30" />
                <path d={generateSmoothLine(perfData)} fill="none" stroke="#f43f5e" stroke-width="0.8" class="animate-draw"/>
                <defs>
                    <linearGradient id="gradBlueSmall" x1="0%" y1="0%" x2="0%" y2="100%"><stop offset="0%" style="stop-color:#3b82f6;stop-opacity:0.3" /><stop offset="100%" style="stop-color:transparent" /></linearGradient>
                    <linearGradient id="gradRedSmall" x1="0%" y1="0%" x2="0%" y2="100%"><stop offset="0%" style="stop-color:#f43f5e;stop-opacity:0.3" /><stop offset="100%" style="stop-color:transparent" /></linearGradient>
                </defs>
            </svg>
            <div class="flex justify-center mt-2 text-[10px] text-gray-500 px-2">
                <span>Current Trend Comparison</span>
            </div>
            {:else}
                <div class="h-full flex items-center justify-center text-gray-500 text-sm">No Simulation Data Available</div>
            {/if}
        </div>
    </div>
</div>