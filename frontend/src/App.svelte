<script>
  import { onMount, onDestroy } from "svelte";
  import { api } from "./lib/api";

  // --- COMPONENTS ---
  import Sidebar from "./components/Sidebar.svelte";

  // --- UTILS ---
  import { fly } from "svelte/transition";
  import { cubicOut } from "svelte/easing";
  import { Calendar, User, Cuboid } from "lucide-svelte";

  // --- 1. ROOT ROUTES ---
  import Login from "./routes/login.svelte";
  import Dashboard from "./routes/Dashboard.svelte";
  import ShipmentHeader from "./routes/ShipmentHeader.svelte";

  // File dengan angka didepan harus pakai alias
  import Simulation from "./routes/Simulations.svelte";

  // --- 2. MASTER DATA (Folder MasterData) ---
  import PartDatabase from "./routes/MasterData/PartDatabase.svelte";
  import ShippingBoxes from "./routes/MasterData/ShippingBoxes.svelte";
  import SegmenConfig from "./routes/MasterData/SegmenConfig.svelte";
  import ContainerTypes from "./routes/MasterData/ContainersTypes.svelte";
  import PickingLines from "./routes/MasterData/PickingLines.svelte";
  import PackingLines from "./routes/MasterData/PackingLines.svelte";

  // --- 3. HISTORY LOGS (Folder HistoryLogs) ---
  import SimulationsRuns from "./routes/HistoryLogs/SimulationsRuns.svelte";
  import ItemMappings from "./routes/HistoryLogs/ItemMappings.svelte";
  import PickingInstruction from "./routes/HistoryLogs/PickingInstruction.svelte";
  import PackingInstruction from "./routes/HistoryLogs/PackingInstruction.svelte";

  // --- 4. LIVE CONTAINERS (Folder LiveContainers) ---
  import ContainerList from "./routes/LiveContainers/ContainerList.svelte";
  import ViewsTracking3D from "./routes/LiveContainers/3DViews&Tracking.svelte";

  // --- 5. YELLOW LINE (Folder YellowLineMonitoring) ---
  import PickingStatus from "./routes/YellowLineMonitoring/PickingStatus.svelte";
  import PackingStatus from "./routes/YellowLineMonitoring/PackingStatus.svelte";

  // --- STATE ---
  let isLoggedIn = false;
  let isLoading = false;
  let activePage = "dashboard";
  let currentUser = null;

  // state untuk tanggal dan waktu realtime
  let now = new Date();
  let timer;

  // format tanggal sesuai kebutuhan (misal: Friday, Dec 12, 2025)
  function formatDate(date) {
    return date.toLocaleDateString("en-US", {
      weekday: "long",
      year: "numeric",
      month: "short",
      day: "numeric",
    }); // pola ini rekomendasi umum untuk format tanggal yang jelas.[web:42][web:48]
  }

  // kalau ingin jam juga, bisa pakai toLocaleTimeString
  function formatTime(date) {
    return date.toLocaleTimeString("en-US", {
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
    }); // penggunaan toLocaleTimeString mirip toLocaleDateString.[web:45]
  }

  onMount(() => {
    const savedUser = localStorage.getItem("user");
    if (savedUser) {
      currentUser = JSON.parse(savedUser);
      isLoggedIn = true;
    }

    // update waktu setiap detik supaya header realtime
    timer = setInterval(() => {
      now = new Date();
    }, 1000);
  });

  onDestroy(() => {
    if (timer) clearInterval(timer);
  });

  // Handler Login dari Child Component
  async function handleLogin(event) {
    const { email, password } = event.detail;
    isLoading = true;
    try {
      const user = await api.login(email, password);
      // masih boleh simulasikan sedikit delay UX, tapi ini bukan dummy data; hanya delay visual
      await new Promise((resolve) => setTimeout(resolve, 300));

      currentUser = user;
      localStorage.setItem("user", JSON.stringify(user));
      isLoggedIn = true;
    } catch (e) {
      alert("Login Failed: " + (e.message || "Unknown error"));
    } finally {
      isLoading = false;
    }
  }

  function handleLogout() {
    isLoggedIn = false;
    currentUser = null;
    localStorage.removeItem("user");
    activePage = "dashboard";
  }

  function handleNavigate(event) {
    activePage = event.detail;
  }
</script>

<div
  class="min-h-screen font-sans text-gray-200 bg-[#050505] selection:bg-toyota-red selection:text-white"
>
  {#if !isLoggedIn}
    <Login {isLoading} on:login={handleLogin} />
  {:else}
    <div class="flex min-h-screen bg-[#050505] relative overflow-hidden">
      <div
        class="absolute top-[-20%] right-[10%] w-[800px] h-[800px] bg-blue-900/10 rounded-full blur-[150px] pointer-events-none"
      ></div>
      <div
        class="absolute bottom-[10%] left-[20%] w-[600px] h-[600px] bg-toyota-red/5 rounded-full blur-[150px] pointer-events-none"
      ></div>

      <Sidebar
        on:navigate={handleNavigate}
        on:logout={handleLogout}
        {currentUser}
        currentActivePage={activePage}
      />

      <main
        class="flex-1 ml-72 p-10 transition-all relative z-10 h-screen overflow-y-auto custom-scrollbar"
      >
        <header class="flex justify-between items-center mb-10 relative z-20">
          <div>
            <div
              class="flex items-center gap-2 text-xs text-gray-500 mb-2 uppercase tracking-wider font-medium"
            >
              <span class="text-toyota-red">System</span> / {activePage}
            </div>
            <h2
              class="text-4xl font-extrabold capitalize tracking-tight text-white mb-2"
            >
              {activePage.replace(/-/g, " ")}
            </h2>
          </div>

          <div
            class="flex items-center gap-4 p-2 rounded-2xl glass-card-premium"
          >
            <div class="flex items-center gap-3 px-4 border-r border-white/10">
              <Calendar size={18} class="text-toyota-red" />
              <div class="text-sm">
                <!-- ganti dummy date dengan real time -->
                <div class="font-bold text-white">
                  {formatDate(now)}
                </div>
                <div class="text-xs text-gray-400">
                  {formatTime(now)} · System Online
                </div>
              </div>
            </div>
            <div class="flex items-center gap-3 px-4">
              <div class="text-right hidden sm:block">
                <div class="font-bold text-white text-sm">
                  {currentUser?.name || "Super Admin"}
                </div>
                <div
                  class="text-xs text-toyota-red font-bold uppercase tracking-wider"
                >
                  {currentUser?.role || "Admin"}
                </div>
              </div>
              <div
                class="w-10 h-10 rounded-full bg-gradient-to-tr from-gray-700 to-gray-800 flex items-center justify-center border border-white/10 shadow-inner"
              >
                <User size={18} class="text-gray-300" />
              </div>
            </div>
          </div>
        </header>

        {#key activePage}
          <div
            in:fly={{ y: 30, duration: 600, easing: cubicOut }}
            class="glass-card-premium rounded-[2.5rem] p-8 min-h-[700px] relative overflow-hidden"
          >
            <div
              class="absolute top-0 right-0 w-96 h-96 bg-blue-500/5 blur-[120px] rounded-full pointer-events-none"
            ></div>

            {#if activePage === "dashboard"}
              <Dashboard />
            {:else if activePage === "part-database"}
              <PartDatabase />
            {:else if activePage === "shipping-boxes"}
              <ShippingBoxes />
            {:else if activePage === "segmen-config"}
              <SegmenConfig />
            {:else if activePage === "container-types"}
              <ContainerTypes />
            {:else if activePage === "picking-lines"}
              <PickingLines />
            {:else if activePage === "packing-lines"}
              <PackingLines />
            {:else if activePage === "simulation"}
              <Simulation />
            {:else if activePage === "header"}
              <ShipmentHeader />
            {:else if activePage === "simulation-runs"}
              <SimulationsRuns />
            {:else if activePage === "item-mappings"}
              <ItemMappings />
            {:else if activePage === "picking-instruction"}
              <PickingInstruction />
            {:else if activePage === "packing-instruction"}
              <PackingInstruction />
            {:else if activePage === "container-list"}
              <ContainerList />
            {:else if activePage === "3d-views-tracking"}
              <ViewsTracking3D />
            {:else if activePage === "picking-status"}
              <PickingStatus />
            {:else if activePage === "packing-status"}
              <PackingStatus />
            {:else}
              <div
                class="flex flex-col items-center justify-center h-[500px] text-gray-500 relative z-10"
              >
                <div
                  class="p-10 bg-white/5 rounded-[3rem] mb-8 border border-white/5 relative overflow-hidden"
                >
                  <Cuboid size={80} class="text-gray-600 relative z-10" />
                </div>
                <h3 class="text-3xl font-bold text-white mb-3 capitalize">
                  {activePage.replace(/-/g, " ")}
                </h3>
                <p class="text-base text-gray-500">
                  Module Under Construction
                </p>
              </div>
            {/if}
          </div>
        {/key}
      </main>
    </div>
  {/if}
</div>

<style>
  :global(body) {
    background-color: #050505;
  }
  .glass-card-premium {
    background: rgba(20, 20, 25, 0.6);
    backdrop-filter: blur(24px);
    border: 1px solid rgba(255, 255, 255, 0.08);
    box-shadow: 0 30px 60px -12px rgba(0, 0, 0, 0.5);
  }
  .custom-scrollbar::-webkit-scrollbar {
    width: 6px;
  }
  .custom-scrollbar::-webkit-scrollbar-thumb {
    background: #444;
    border-radius: 3px;
  }
</style>
