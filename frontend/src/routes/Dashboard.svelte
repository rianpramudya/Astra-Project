<script>
  import { onMount } from "svelte";
  import { tweened } from "svelte/motion";
  import { cubicOut } from "svelte/easing";
  import {
    RefreshCw,
    Activity,
    Map,
    AlertTriangle,
    Layers,
    Zap,
    Truck,
    Package,
  } from "lucide-svelte";

  // --- IMPORT KOMPONEN UI ---
  import PageHeader from "../components/ui/PageHeader.svelte";
  import Button from "../components/ui/Button.svelte";

  // --- TWEENED STORES (Animasi Angka Halus) ---
  const numShipment = tweened(0, { duration: 1000, easing: cubicOut });
  const numDest = tweened(0, { duration: 1000, easing: cubicOut });
  const numBox = tweened(0, { duration: 1000, easing: cubicOut });
  const numUtil = tweened(0, { duration: 1000, easing: cubicOut });
  const numPerf = tweened(0, { duration: 1000, easing: cubicOut });

  // --- STATE ---
  let data = {
    summary: {
      total_shipments: 0,
      active_shipments: 0,
      total_destinations: 0,
      total_box_types: 0,
      current_utilization: 0,
      current_performance_ms: 0,
      current_issues: 0,
    },
    charts: {
      header: [],
      destination: [],
      box: [],
      utilization: [],
      performance: [],
      late: [],
    },
    meta: { last_updated: "-", system_status: "Offline" },
  };

  let isRefreshing = false;

  // --- HELPERS ---
  const getMax = (arr) => {
    if (!arr || arr.length === 0) return 10;
    const maxVal = Math.max(...arr.map((d) => d.value));
    return maxVal === 0 ? 10 : maxVal;
  };

  const getHeight = (val, max) => (max === 0 ? 0 : (val / max) * 100);

  // --- REACTIVE CALCULATION ---
  $: globalMaxPerfLate =
    Math.max(getMax(data.charts.performance), getMax(data.charts.late)) || 100;

  // --- SVG GENERATORS ---
  function generateAreaPath(arr, width = 100, height = 50) {
    if (!arr || arr.length < 2) return "";
    const max = getMax(arr);
    const step = arr.length > 1 ? width / (arr.length - 1) : width;
    let d = `M0,${height}`;
    arr.forEach(
      (pt, i) =>
        (d += ` L${i * step},${height - (pt.value / max) * height * 0.8}`)
    );
    d += ` L${width},${height} Z`;
    return d;
  }

  function generateLinePath(arr, width = 100, height = 50) {
    if (!arr || arr.length < 2) return "";
    const max = getMax(arr);
    const step = arr.length > 1 ? width / (arr.length - 1) : width;
    let d = "";
    arr.forEach(
      (pt, i) =>
        (d +=
          (i === 0 ? `M` : ` L`) +
          `${i * step},${height - (pt.value / max) * height * 0.8}`)
    );
    return d;
  }

  function generateDualLinePath(arr, globalMax, width = 100, height = 50) {
    if (!arr || arr.length < 2) return "";
    const step = arr.length > 1 ? width / (arr.length - 1) : width;
    let d = "";
    arr.forEach(
      (pt, i) =>
        (d +=
          (i === 0 ? `M` : ` L`) +
          `${i * step},${height - (pt.value / globalMax) * height * 0.8}`)
    );
    return d;
  }

  // --- API LOAD ---
  async function loadData() {
    isRefreshing = true;
    try {
      const res = await fetch(
        "http://127.0.0.1:8000/api/kpi/dashboard-analytics"
      );
      if (res.ok) {
        data = await res.json();
        numShipment.set(data.summary.total_shipments);
        numDest.set(data.summary.total_destinations);
        numBox.set(data.summary.total_box_types);
        numUtil.set(data.summary.current_utilization);
        numPerf.set(data.summary.current_performance_ms);
      }
    } catch (e) {
      console.error("Error loading dashboard:", e);
    } finally {
      setTimeout(() => (isRefreshing = false), 500);
    }
  }

  onMount(() => {
    loadData();
    const interval = setInterval(loadData, 30000);
    return () => clearInterval(interval);
  });
</script>

<div
  class="flex flex-col h-[calc(100vh-80px)] p-6 bg-[#09090b] text-gray-200 overflow-y-auto custom-scrollbar font-sans"
>
  <PageHeader
    title="Dashboard Analytics"
    subtitle={`System ${data.meta.system_status} • Last Update: ${data.meta.last_updated}`}
  >
    <div slot="actions" class="flex items-center gap-3">
      <div
        class="bg-[#18181b] px-3 py-2 rounded-lg border border-gray-700 text-xs font-medium text-gray-400 flex items-center gap-2 shadow-sm"
      >
        <Truck size={14} class="text-blue-500" /> Open Orders:
        <span class="text-white font-bold text-sm"
          >{data.summary.active_shipments}</span
        >
      </div>

      <Button
        on:click={loadData}
        variant="secondary"
        size="md"
        icon={RefreshCw}
        isLoading={isRefreshing}
      >
        Refresh
      </Button>
    </div>
  </PageHeader>

  <div class="grid grid-cols-1 lg:grid-cols-3 gap-6 h-full pb-6">
    <div
      class="bg-[#121214] rounded-xl p-6 border border-gray-800/50 shadow-2xl flex flex-col justify-between group hover:border-gray-700 transition-colors"
    >
      <div class="flex justify-between items-start mb-4">
        <div>
          <h3 class="text-xs font-bold text-gray-500 uppercase tracking-widest">
            Total Header
          </h3>
          <div class="text-4xl font-bold text-white mt-1">
            {$numShipment.toFixed(0)}
          </div>
          <span class="text-[10px] text-gray-500">All Time Records</span>
        </div>
        <div
          class="p-2 bg-white/5 rounded-lg text-gray-400 group-hover:text-white transition-colors"
        >
          <Layers size={20} />
        </div>
      </div>
      <div class="flex items-end justify-between gap-2 h-32 mt-4 relative">
        <span class="absolute top-0 right-0 text-[9px] text-gray-600"
          >Last 7 Days</span
        >
        {#each data.charts.header as d}
          <div
            class="flex flex-col items-center gap-2 w-full h-full justify-end group/bar"
            title={`${d.label}: ${d.value} Shipments`}
          >
            <div
              class="w-full bg-white rounded-sm relative transition-all duration-500 group-hover/bar:opacity-80 group-hover/bar:bg-blue-200"
              style={`height: ${getHeight(d.value, getMax(data.charts.header))}%`}
            ></div>
            <span class="text-[9px] text-gray-600 font-mono"
              >{d.label.split("/")[0]}</span
            >
          </div>
        {/each}
      </div>
    </div>

    <div
      class="bg-[#121214] rounded-xl p-6 border border-gray-800/50 shadow-2xl flex flex-col justify-between group hover:border-gray-700 transition-colors"
    >
      <div class="flex justify-between items-start mb-4">
        <div>
          <h3 class="text-xs font-bold text-gray-500 uppercase tracking-widest">
            Top Destinations
          </h3>
          <div class="text-4xl font-bold text-white mt-1">
            {$numDest.toFixed(0)}
          </div>
          <span class="text-[10px] text-gray-500">Unique Routes</span>
        </div>
        <div
          class="p-2 bg-blue-500/10 rounded-lg text-blue-500 group-hover:bg-blue-500/20 transition-colors"
        >
          <Map size={20} />
        </div>
      </div>
      <div class="flex items-end justify-between gap-2 h-32 mt-4 relative">
        <span class="absolute top-0 right-0 text-[9px] text-gray-600"
          >Top Frequency</span
        >
        {#each data.charts.destination as d}
          <div
            class="flex flex-col items-center gap-2 w-full h-full justify-end group/bar"
            title={`${d.label}: ${d.value} shipments`}
          >
            <div
              class="w-full bg-gradient-to-t from-gray-700 to-gray-500 rounded-sm relative transition-all duration-500 group-hover/bar:from-blue-600 group-hover/bar:to-blue-400"
              style={`height: ${getHeight(d.value, getMax(data.charts.destination))}%`}
            ></div>
            <span
              class="text-[9px] text-gray-600 font-mono truncate w-full text-center"
            >
              {d.label.substring(0, 3).toUpperCase()}
            </span>
          </div>
        {/each}
      </div>
    </div>

    <div
      class="bg-[#121214] rounded-xl p-6 border border-gray-800/50 shadow-2xl flex flex-col justify-between group hover:border-gray-700 transition-colors"
    >
      <div class="flex justify-between items-start mb-4">
        <div>
          <h3 class="text-xs font-bold text-gray-500 uppercase tracking-widest">
            Shipping Box
          </h3>
          <div class="text-4xl font-bold text-white mt-1">
            {$numBox.toFixed(0)}
          </div>
          <span class="text-[10px] text-gray-500">Active Box Types</span>
        </div>
        <div
          class="p-2 bg-purple-500/10 rounded-lg text-purple-500 group-hover:bg-purple-500/20 transition-colors"
        >
          <Package size={20} />
        </div>
      </div>
      <div class="flex items-end justify-between gap-2 h-32 mt-4 relative">
        <span class="absolute top-0 right-0 text-[9px] text-gray-600"
          >Most Used</span
        >
        {#each data.charts.box as d}
          <div
            class="flex flex-col items-center gap-2 w-full h-full justify-end group/bar"
            title={`${d.label}: ${d.value} used`}
          >
            <div
              class="w-full bg-gray-800 rounded-sm relative transition-all duration-500 group-hover/bar:bg-purple-500 border border-gray-700"
              style={`height: ${getHeight(d.value, getMax(data.charts.box))}%`}
            ></div>
            <span
              class="text-[9px] text-gray-600 font-mono truncate w-full text-center px-0.5"
            >
              {d.label}
            </span>
          </div>
        {/each}
      </div>
    </div>

    <div
      class="bg-[#121214] rounded-xl p-6 border border-gray-800/50 shadow-2xl flex flex-col justify-between relative overflow-hidden group hover:border-gray-700 transition-colors"
    >
      <div class="flex justify-between items-start mb-2 relative z-10">
        <div>
          <h3 class="text-xs font-bold text-gray-500 uppercase tracking-widest">
            Container Utilization
          </h3>
          <div class="text-4xl font-bold text-white mt-1">
            {$numUtil.toFixed(1)}%
          </div>
          <span class="text-[10px] text-gray-500"
            >Volumetric / Item Fill (Avg 30d)</span
          >
        </div>
        <div
          class="p-2 bg-teal-500/10 rounded-lg text-teal-500 group-hover:bg-teal-500/20 transition-colors"
        >
          <Activity size={20} />
        </div>
      </div>

      <div
        class="absolute inset-x-0 bottom-0 top-20 px-0 opacity-80 pointer-events-none"
      >
        <svg
          viewBox="0 0 100 50"
          class="w-full h-full"
          preserveAspectRatio="none"
        >
          <defs>
            <linearGradient id="gradTeal" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" style="stop-color:#14b8a6;stop-opacity:0.2" />
              <stop offset="100%" style="stop-color:#14b8a6;stop-opacity:0" />
            </linearGradient>
          </defs>
          <path
            d={generateAreaPath(data.charts.utilization)}
            fill="url(#gradTeal)"
          />
          <path
            d={generateLinePath(data.charts.utilization)}
            fill="none"
            stroke="#14b8a6"
            stroke-width="0.8"
          />
        </svg>
      </div>
    </div>

    <div
      class="bg-[#121214] rounded-xl p-6 border border-gray-800/50 shadow-2xl flex flex-col justify-between relative overflow-hidden group hover:border-gray-700 transition-colors"
    >
      <div class="flex justify-between items-start mb-2 relative z-10">
        <div>
          <h3 class="text-xs font-bold text-gray-500 uppercase tracking-widest">
            Algorithm Speed
          </h3>
          <div class="text-4xl font-bold text-white mt-1">
            {$numPerf.toFixed(0)}
            <span class="text-sm font-normal text-gray-600">ms</span>
          </div>
          <span class="text-[10px] text-gray-500">Avg. Execution Time</span>
        </div>
        <div
          class="p-2 bg-indigo-500/10 rounded-lg text-indigo-500 group-hover:bg-indigo-500/20 transition-colors"
        >
          <Zap size={20} />
        </div>
      </div>

      <div
        class="absolute inset-x-0 bottom-0 top-20 px-0 opacity-80 pointer-events-none"
      >
        <svg
          viewBox="0 0 100 50"
          class="w-full h-full"
          preserveAspectRatio="none"
        >
          <defs>
            <linearGradient id="gradIndigo" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" style="stop-color:#6366f1;stop-opacity:0.2" />
              <stop offset="100%" style="stop-color:#6366f1;stop-opacity:0" />
            </linearGradient>
          </defs>
          <path
            d={generateAreaPath(data.charts.performance)}
            fill="url(#gradIndigo)"
          />
          <path
            d={generateLinePath(data.charts.performance)}
            fill="none"
            stroke="#6366f1"
            stroke-width="0.8"
          />
        </svg>
      </div>
    </div>

    <div
      class="bg-[#121214] rounded-xl p-6 border border-gray-800/50 shadow-2xl flex flex-col justify-between relative overflow-hidden group hover:border-gray-700 transition-colors"
    >
      <div class="flex justify-between items-start mb-2 relative z-10">
        <div>
          <h3 class="text-xs font-bold text-gray-500 uppercase tracking-widest">
            Failed / Exceptions
          </h3>
          <div class="text-4xl font-bold text-white mt-1">
            {data.summary.current_issues}
            <span class="text-sm font-normal text-gray-600">cases</span>
          </div>
          <span class="text-[10px] text-gray-500">Simulation Warnings</span>
        </div>
        <div
          class="p-2 bg-rose-500/10 rounded-lg text-rose-500 group-hover:bg-rose-500/20 transition-colors"
        >
          <AlertTriangle size={20} />
        </div>
      </div>

      <div
        class="absolute inset-x-0 bottom-0 top-20 px-0 opacity-80 pointer-events-none"
      >
        <svg
          viewBox="0 0 100 50"
          class="w-full h-full"
          preserveAspectRatio="none"
        >
          <path
            d={generateDualLinePath(data.charts.performance, globalMaxPerfLate)}
            fill="none"
            stroke="#3b82f6"
            stroke-width="0.8"
            stroke-dasharray="2,1"
            opacity="0.5"
          />
          <defs>
            <linearGradient id="gradRose" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" style="stop-color:#f43f5e;stop-opacity:0.2" />
              <stop offset="100%" style="stop-color:transparent" />
            </linearGradient>
          </defs>
          <path d={generateAreaPath(data.charts.late)} fill="url(#gradRose)" />
          <path
            d={generateDualLinePath(data.charts.late, globalMaxPerfLate)}
            fill="none"
            stroke="#f43f5e"
            stroke-width="0.8"
          />
        </svg>
      </div>

      <div class="flex justify-end gap-3 mt-auto relative z-10">
        <div class="flex items-center gap-1">
          <div class="w-1.5 h-1.5 rounded-full bg-blue-500 opacity-50"></div>
          <span class="text-[9px] text-gray-500">Perf Trend</span>
        </div>
        <div class="flex items-center gap-1">
          <div class="w-1.5 h-1.5 rounded-full bg-rose-500"></div>
          <span class="text-[9px] text-gray-500">Issues</span>
        </div>
      </div>
    </div>
  </div>
</div>

<style>
  .custom-scrollbar::-webkit-scrollbar {
    width: 6px;
  }
  .custom-scrollbar::-webkit-scrollbar-track {
    background: #09090b;
  }
  .custom-scrollbar::-webkit-scrollbar-thumb {
    background: #27272a;
    border-radius: 3px;
  }
  .custom-scrollbar::-webkit-scrollbar-thumb:hover {
    background: #3f3f46;
  }
</style>
