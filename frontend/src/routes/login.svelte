<script>
  import { createEventDispatcher, onMount } from 'svelte';
  import { User, Lock, Eye, EyeOff, Loader2, ArrowRight } from 'lucide-svelte';
  import { fly } from 'svelte/transition';
  import { cubicOut } from 'svelte/easing';

  const dispatch = createEventDispatcher();

  // Props dari Parent
  export let isLoading = false;
  export let errorMsg = '';

  let email = '';
  let password = '';
  let showPassword = false;
  let isMounted = false;

  onMount(() => { isMounted = true; });

  function handleSubmit() {
    // Kirim data ke App.svelte
    dispatch('login', { email, password });
  }
</script>

<div class="flex min-h-screen bg-[#0a0a0f] text-white overflow-hidden relative font-sans">
  <div class="absolute top-[-10%] left-[-10%] w-[500px] h-[500px] bg-toyota-red/20 rounded-full blur-[120px] pointer-events-none animate-blob"></div>
  <div class="absolute bottom-[-10%] right-[40%] w-[400px] h-[400px] bg-blue-600/10 rounded-full blur-[100px] pointer-events-none animate-blob" style="animation-delay: -5s;"></div>

  <div class="w-full lg:w-[45%] flex flex-col justify-center p-8 sm:p-12 md:p-16 relative z-10">
    {#if isMounted}
      <div class="w-full max-w-md mx-auto space-y-8">
        
        <div in:fly={{ y: 20, duration: 800, delay: 100, easing: cubicOut }} class="space-y-4">
          <div class="flex items-center gap-3 mb-8">
            <div class="w-12 h-12 bg-white rounded-xl flex items-center justify-center shadow-[0_0_20px_rgba(255,255,255,0.2)]">
               <span class="text-toyota-red font-extrabold text-3xl">T</span>
            </div>
            <div class="flex flex-col">
                <span class="text-xl font-bold leading-none tracking-wide text-white">TOYOTA</span>
                <span class="text-xs font-medium text-gray-400 tracking-[0.2em] mt-1">INDONESIA</span>
            </div>
          </div>
          <h2 class="text-4xl sm:text-5xl font-bold tracking-tight text-white">Welcome Back</h2>
          <p class="text-gray-400 text-lg font-light">Secure access to Astra UD Trucks Logistics System.</p>
        </div>

        <form on:submit|preventDefault={handleSubmit} class="space-y-6" in:fly={{ y: 20, duration: 800, delay: 300, easing: cubicOut }}>
          {#if errorMsg}
            <div in:fly={{ y: -10, duration: 300 }} class="p-4 rounded-xl bg-red-500/10 border border-red-500/30 text-red-400 text-sm flex items-center gap-2">
              <div class="w-1.5 h-1.5 rounded-full bg-red-500 animate-pulse"></div>{errorMsg}
            </div>
          {/if}

          <div class="space-y-5">
            <div class="group">
              <label for="email" class="block text-sm font-medium text-gray-400 mb-2 ml-1">Email Address</label>
              <div class="relative transition-all duration-300 transform group-focus-within:scale-[1.01]">
                <div class="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none text-gray-500 group-focus-within:text-white"><User size={20} /></div>
                <input 
                  id="email" 
                  name="email"
                  type="email" 
                  bind:value={email} 
                  placeholder="admin@astra.co.id" 
                  required 
                  class="w-full pl-12 pr-4 py-4 rounded-xl bg-white/5 border border-white/10 text-white placeholder-gray-600 focus:border-toyota-red focus:bg-white/10 focus:ring-1 focus:ring-toyota-red focus:outline-none transition-all duration-300" 
                />
              </div>
            </div>

            <div class="group">
              <label for="password" class="block text-sm font-medium text-gray-400 mb-2 ml-1">Password</label>
              <div class="relative transition-all duration-300 transform group-focus-within:scale-[1.01]">
                <div class="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none text-gray-500 group-focus-within:text-white"><Lock size={20} /></div>
                <input 
                  id="password"
                  name="password"
                  type={showPassword ? 'text' : 'password'} 
                  bind:value={password} 
                  placeholder="••••••••" 
                  required 
                  class="w-full pl-12 pr-12 py-4 rounded-xl bg-white/5 border border-white/10 text-white placeholder-gray-600 focus:border-toyota-red focus:bg-white/10 focus:ring-1 focus:ring-toyota-red focus:outline-none transition-all duration-300" 
                />
                <button type="button" on:click={() => showPassword = !showPassword} class="absolute inset-y-0 right-0 pr-4 flex items-center text-gray-500 hover:text-white">{#if showPassword} <EyeOff size={20} /> {:else} <Eye size={20} /> {/if}</button>
              </div>
            </div>
          </div>

          <button type="submit" disabled={isLoading} class="w-full py-4 bg-gradient-to-r from-toyota-red to-[#b80012] text-white font-bold text-lg rounded-xl hover:shadow-[0_0_20px_rgba(235,10,30,0.4)] hover:scale-[1.02] active:scale-[0.98] transition-all duration-300 disabled:opacity-70 flex items-center justify-center gap-2 relative overflow-hidden group">
            <div class="absolute inset-0 -translate-x-full group-hover:animate-[shimmer_1.5s_infinite] bg-gradient-to-r from-transparent via-white/20 to-transparent z-0"></div>
            <span class="relative z-10 flex items-center gap-2">{#if isLoading}<Loader2 size={24} class="animate-spin" />Authenticating...{:else}Sign In Access <ArrowRight size={20} />{/if}</span>
          </button>
        </form>
      </div>
    {/if}
  </div>

  <div class="hidden lg:block lg:w-[55%] relative overflow-hidden bg-black">
    <img src="https://images.unsplash.com/photo-1586528116311-ad8dd3c8310d?q=80&w=2070&auto=format&fit=crop" alt="Logistics" class="absolute inset-0 w-full h-full object-cover opacity-60 animate-ken-burns"/>
    <div class="absolute inset-0 bg-gradient-to-l from-[#0a0a0f] via-[#0a0a0f]/40 to-transparent z-10"></div>
  </div>
</div>