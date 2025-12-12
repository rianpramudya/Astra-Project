<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "../../lib/api";
  import { Calendar, Download, RefreshCw } from "lucide-svelte";
  
  // --- Import UI Components ---
  import PageHeader from "../../components/ui/PageHeader.svelte";
  import Button from "../../components/ui/Button.svelte";

  // --- Types Definition ---
  interface PickingCard {
    id: string;
    line_code: string;
    item_code: string;
    item_name: string;
    progress: number;
    category: string; // S, M, L, XL
    sub_line: string; // Line 1, Line 2...
  }

  interface ContainerStat {
    code: string;
    progress: number;
  }

  // --- State Variables ---
  let cards: PickingCard[] = [];
  
  // Mockup Container Stat (Header Atas)
  let containerStats: ContainerStat[] = [
    { code: "CT-43ER23WD", progress: 85.6 },
    { code: "CT-GR3QTEW", progress: 35.2 },
    { code: "CT-HGRT4HTR", progress: 35.2 },
    { code: "CT-K786KGFD", progress: 35.2 },
    { code: "CT-FMRI00WE", progress: 35.2 }
  ];
  
  let isLoading = true;
  let currentTime = new Date();
  
  onMount(() => {
    loadRealData();
    const timer = setInterval(() => {
        currentTime = new Date();
        loadRealData(); 
    }, 5000);
    return () => clearInterval(timer);
  });

  async function loadRealData() {
    try {
        const res = await api.getPickingLines();
        
        cards = (res || []).map((line: any) => {
             // Safety Check & Uppercase
             let cat = line.category ? String(line.category).toUpperCase() : "M";
             if (!["S", "M", "L", "XL"].includes(cat)) cat = "M";

             return {
                id: line.id,
                line_code: line.code || "???",
                item_code: "WAITING",
                item_name: line.description || "No Active Job",
                progress: 0,
                category: cat,
                sub_line: "Line 1" // Default dulu, nanti di-override grouping logic jika perlu
            };
        });

    } catch (e) {
      console.error("Failed to load picking data:", e);
    } finally {
      isLoading = false;
    }
  }

  // Grouping Logic (S, M, L, XL)
  // TypeScript strict: cast object key
  $: groupedData = {
      S: cards.filter(c => c.category === 'S'),
      M: cards.filter(c => c.category === 'M'),
      L: cards.filter(c => c.category === 'L'),
      XL: cards.filter(c => c.category === 'XL')
  } as Record<string, PickingCard[]>;

</script>

<div class="flex flex-col h-[calc(100vh-80px)] font-sans space-y-6 p-2">
  
  <!-- 1. Implementasi PageHeader -->
  <PageHeader title="Picking Line Monitor" subtitle="Real-time Status">
      <div slot="actions" class="flex gap-2">
          <!-- Tombol Refresh Manual (Optional) -->
          <Button 
            variant="secondary" 
            size="sm" 
            icon={RefreshCw} 
            on:click={loadRealData} 
            isLoading={isLoading}
          >
            Refresh
          </Button>

          <!-- Tombol Download -->
          <Button 
            variant="secondary" 
            size="sm" 
            icon={Download}
          >
            Download Detail
          </Button>
      </div>
  </PageHeader>

  <!-- Filter & Stats Toolbar -->
  <div class="flex flex-col gap-4">
    <div class="flex flex-wrap items-center gap-4 justify-between">
       <div class="flex gap-3">
          <div class="flex items-center gap-2 bg-[#2b2b40] px-3 py-2 rounded-lg border border-gray-700 text-gray-300 text-sm">
             <Calendar size={14}/> <span>Today</span>
          </div>
          <div class="bg-[#2b2b40] px-3 py-2 rounded-lg border border-gray-700 text-gray-300 text-sm">
             All Shift
          </div>
       </div>
    </div>

    <!-- Container Progress Cards (Top Row) -->
    <div class="flex gap-4 overflow-x-auto pb-2 custom-scrollbar">
       {#each containerStats as stat}
         <div class="min-w-[180px] bg-[#1e1e2d] border border-gray-700 rounded-lg p-3 flex flex-col gap-2 shadow-md">
            <span class="text-[10px] text-gray-400 font-bold">{stat.code}</span>
            <div class="w-full bg-gray-700 h-1.5 rounded-full overflow-hidden">
               <div class="bg-white h-full transition-all duration-500" style="width: {stat.progress}%"></div>
            </div>
            <span class="text-xs text-white text-right font-mono">{stat.progress}%</span>
         </div>
       {/each}
    </div>
  </div>

  <!-- MAIN GRID (Categorized S, M, L, XL) -->
  <div class="grid grid-cols-4 gap-4 flex-1 min-w-[1000px] overflow-hidden">
     
     <!-- Loop Categories -->
     {#each ['S', 'M', 'L', 'XL'] as cat}
       <div class="flex flex-col gap-3 h-full overflow-hidden">
          <!-- Category Header -->
          <div class="text-center text-xl font-bold text-gray-500 py-2 border-b border-gray-800 flex justify-center items-center gap-2 shrink-0">
              {cat} 
              <span class="text-xs bg-gray-800 px-2 py-0.5 rounded-full text-gray-400">{groupedData[cat].length}</span>
          </div>
          
          <div class="flex flex-col gap-3 overflow-y-auto custom-scrollbar pr-1 flex-1 pb-4">
             {#if groupedData[cat].length === 0}
               <!-- Empty State per Category -->
               <div class="bg-[#1e1e2d]/50 border border-dashed border-gray-800 rounded-lg p-4 flex flex-col items-center justify-center gap-2 h-24 opacity-50">
                   <span class="text-gray-600 text-xs italic">No Configuration</span>
               </div>
             {:else}
               <!-- Render INDIVIDUAL CARDS (Per Item) -->
               {#each groupedData[cat] as card (card.id)}
                 <div class="bg-[#1e1e2d] border border-gray-700 hover:border-gray-500 rounded-lg p-3 shadow-md relative group transition-all duration-200">
                    
                    <!-- Top Section: Name & Status -->
                    <div class="flex justify-between items-start mb-2">
                        <div>
                            <span class="text-white font-bold text-sm block">{card.item_name}</span>
                            <span class="text-[10px] text-gray-500 font-mono bg-gray-800 px-1.5 rounded mt-1 inline-block">
                                {card.line_code}
                            </span>
                        </div>
                        <!-- Status Badge (Mockup: Hash/Number) -->
                        <span class="bg-gray-700 text-[10px] px-1.5 py-0.5 rounded-full text-gray-300 font-bold">#</span>
                    </div>

                    <!-- Progress Bar (Per Card) -->
                    <div class="flex flex-col gap-1 mt-2">
                        <div class="flex justify-between items-end">
                            <span class="text-[9px] text-gray-500">Progress</span>
                            <span class="text-[9px] text-white font-mono">{card.progress}%</span>
                        </div>
                        <div class="w-full bg-gray-700 h-1.5 rounded-full overflow-hidden">
                             <div class="bg-white h-full transition-all" style="width: {card.progress}%"></div>
                        </div>
                    </div>
                    
                    <!-- Hover Effect (Optional Glow) -->
                    <div class="absolute inset-0 rounded-lg border border-blue-500/0 group-hover:border-blue-500/30 pointer-events-none transition-all"></div>
                 </div>
               {/each}
             {/if}
          </div>
       </div>
     {/each}

  </div>
</div>

<style>
  .custom-scrollbar::-webkit-scrollbar { width: 6px; height: 6px; }
  .custom-scrollbar::-webkit-scrollbar-track { background: #1e1e2d; }
  .custom-scrollbar::-webkit-scrollbar-thumb { background: #3e3e52; border-radius: 3px; }
  .custom-scrollbar::-webkit-scrollbar-thumb:hover { background: #555570; }
</style>
