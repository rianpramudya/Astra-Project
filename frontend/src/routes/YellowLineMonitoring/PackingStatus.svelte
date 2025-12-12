<script lang="ts">
  import { onMount } from "svelte";
  import { api } from "../../lib/api";
  import { Calendar, Download, RefreshCw } from "lucide-svelte";
  
  // --- Import UI Components ---
  import PageHeader from "../../components/ui/PageHeader.svelte";
  import Button from "../../components/ui/Button.svelte";

  // --- Types Definition ---
  interface PackingCard {
    id: string;
    line_code: string;
    item_code: string;
    item_name: string;
    progress: number;
    category: string; // S, M, L, XL
  }

  interface ContainerStat {
    code: string;
    progress: number;
  }

  // --- State Variables ---
  let cards: PackingCard[] = [];
  
  // Mockup Container Stat (Header Atas)
  let containerStats: ContainerStat[] = [
    { code: "CT-43ER23WD", progress: 85.6 },
    { code: "CT-GR5QTEW", progress: 35.2 },
    { code: "CT-HGRT4HTR", progress: 35.2 },
    { code: "CT-K786K0FD", progress: 35.2 },
    { code: "CT-FMRI00WE", progress: 35.2 }
  ];

  let isLoading = true;
  // currentTime dihapus karena sudah dihandle PageHeader

  onMount(() => {
    loadRealData();
    const timer = setInterval(() => {
        loadRealData(); 
    }, 5000);
    return () => clearInterval(timer);
  });

  async function loadRealData() {
    try {
      const res = await api.getPackingLines();
      
      cards = (res || []).map((l: any) => {
          // Safety Check Category & Uppercase
          let cat = l.category ? String(l.category).toUpperCase() : "M";
          if (!["S", "M", "L", "XL"].includes(cat)) cat = "M";

          return {
              id: l.id,
              line_code: l.code || "???",
              item_code: "Active",
              item_name: l.name || "No Name",
              progress: 0, 
              category: cat
          };
      });

    } catch (e) {
      console.error("Failed to load packing lines:", e);
    } finally {
      isLoading = false;
    }
  }

  // Grouping Logic (Sama Persis Picking)
  $: groupedData = {
      S: cards.filter(c => c.category === 'S'),
      M: cards.filter(c => c.category === 'M'),
      L: cards.filter(c => c.category === 'L'),
      XL: cards.filter(c => c.category === 'XL')
  } as Record<string, PackingCard[]>;

</script>

<div class="flex flex-col h-[calc(100vh-80px)] font-sans space-y-6 p-2">
  
  <PageHeader title="Packing Line Monitor" subtitle="Real-time Status">
      <div slot="actions" class="flex gap-2">
          <Button 
            variant="secondary" 
            size="sm" 
            icon={RefreshCw} 
            on:click={loadRealData} 
            isLoading={isLoading}
          >
            Refresh
          </Button>
          
          <Button 
            variant="secondary" 
            size="sm" 
            icon={Download}
          >
            Download Detail
          </Button>
      </div>
  </PageHeader>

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

  <div class="grid grid-cols-4 gap-4 flex-1 min-w-[1000px] overflow-hidden">
     
     {#each ['S', 'M', 'L', 'XL'] as cat}
       <div class="flex flex-col gap-3 h-full overflow-hidden">
          <div class="text-center text-xl font-bold text-gray-500 py-2 border-b border-gray-800 flex justify-center items-center gap-2 shrink-0">
              {cat} 
              <span class="text-xs bg-gray-800 px-2 py-0.5 rounded-full text-gray-400">{groupedData[cat].length}</span>
          </div>
          
          <div class="flex flex-col gap-3 overflow-y-auto custom-scrollbar pr-1 flex-1 pb-4">
             {#if groupedData[cat].length === 0}
               <div class="bg-[#1e1e2d]/50 border border-dashed border-gray-800 rounded-lg p-4 flex flex-col items-center justify-center gap-2 h-24 opacity-50">
                   <span class="text-gray-600 text-xs italic">No Configuration</span>
               </div>
             {:else}
               {#each groupedData[cat] as card (card.id)}
                 <div class="bg-[#1e1e2d] border border-gray-700 hover:border-gray-500 rounded-lg p-3 shadow-md relative group transition-all duration-200">
                    
                    <div class="flex justify-between items-start mb-2">
                        <div>
                            <span class="text-white font-bold text-sm block">{card.item_name}</span>
                            <span class="text-[10px] text-gray-500 font-mono bg-gray-800 px-1.5 rounded mt-1 inline-block">
                                {card.line_code}
                            </span>
                        </div>
                        <span class="bg-gray-700 text-[10px] px-1.5 py-0.5 rounded-full text-gray-300 font-bold">#</span>
                    </div>

                    <div class="flex flex-col gap-1 mt-2">
                        <div class="flex justify-between items-end">
                            <span class="text-[9px] text-gray-500">Progress</span>
                            <span class="text-[9px] text-white font-mono">{card.progress}%</span>
                        </div>
                        <div class="w-full bg-gray-700 h-1.5 rounded-full overflow-hidden">
                             <div class="bg-white h-full transition-all" style="width: {card.progress}%"></div>
                        </div>
                    </div>
                    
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