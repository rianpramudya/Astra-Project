<script>
  import { createEventDispatcher, onMount } from 'svelte';
  import { User, Lock, Eye, EyeOff, Loader2, ArrowRight, ShieldCheck } from 'lucide-svelte';
  import { fly, fade } from 'svelte/transition';
  import { cubicOut } from 'svelte/easing';

  const dispatch = createEventDispatcher();

  // Props
  export let isLoading = false;
  export let errorMsg = '';

  // State
  let email = '';
  let password = '';
  let showPassword = false;
  let rememberMe = false;
  let isMounted = false;

  // Animasi mount
  onMount(() => { isMounted = true; });

  function handleSubmit() {
    if (!email || !password) return;
    // Dispatch dengan data tambahan
    dispatch('login', { email, password, rememberMe });
  }
</script>

<div class="flex min-h-screen bg-[#050505] text-white overflow-hidden relative font-sans selection:bg-toyota-red selection:text-white">
  
  <div class="absolute top-[-10%] left-[-10%] w-[500px] h-[500px] bg-toyota-red/20 rounded-full blur-[120px] pointer-events-none animate-blob"></div>
  <div class="absolute bottom-[-10%] right-[40%] w-[400px] h-[400px] bg-blue-600/10 rounded-full blur-[100px] pointer-events-none animate-blob animation-delay-2000"></div>

  <div class="w-full lg:w-[45%] flex flex-col justify-center p-8 sm:p-12 md:p-16 relative z-10">
    {#if isMounted}
      <div class="w-full max-w-md mx-auto space-y-8">
        
        <div in:fly={{ y: 20, duration: 800, delay: 100, easing: cubicOut }} class="space-y-6">
          <div class="flex items-center gap-3">
            <div class="w-12 h-12 bg-white rounded-xl flex items-center justify-center shadow-[0_0_20px_rgba(255,255,255,0.15)]">
               <span class="text-toyota-red font-black text-3xl tracking-tighter">T</span>
            </div>
            <div class="flex flex-col justify-center h-12">
                <span class="text-xl font-bold leading-none tracking-wide text-white">TOYOTA</span>
                <span class="text-[10px] font-bold text-toyota-red tracking-[0.3em] uppercase mt-1">Logistics System</span>
            </div>
          </div>
          
          <div>
            <h2 class="text-4xl sm:text-5xl font-bold tracking-tight text-white mb-2">Welcome Back</h2>
            <p class="text-gray-400 text-lg font-light">Please sign in to access your dashboard.</p>
          </div>
        </div>

        <form on:submit|preventDefault={handleSubmit} class="space-y-6" in:fly={{ y: 20, duration: 800, delay: 300, easing: cubicOut }}>
          
          {#if errorMsg}
            <div in:fly={{ y: -10, duration: 300 }} class="p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-sm flex items-center gap-3 shadow-lg shadow-red-900/10">
              <div class="w-2 h-2 rounded-full bg-red-500 animate-pulse"></div>
              <span>{errorMsg}</span>
            </div>
          {/if}

          <div class="space-y-5">
            <div class="group">
              <label for="email" class="block text-xs font-bold text-gray-500 uppercase tracking-wider mb-2 ml-1">Email Address</label>
              <div class="relative transition-all duration-300 transform group-focus-within:-translate-y-1">
                <div class="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none text-gray-500 group-focus-within:text-toyota-red transition-colors"><User size={20} /></div>
                <input 
                  id="email" 
                  name="email"
                  type="email" 
                  autocomplete="username"
                  bind:value={email} 
                  placeholder="name@astra.co.id" 
                  required 
                  class="w-full pl-12 pr-4 py-4 rounded-xl bg-white/5 border border-white/10 text-white placeholder-gray-600 focus:border-toyota-red focus:bg-white/10 focus:ring-1 focus:ring-toyota-red focus:outline-none transition-all duration-300" 
                />
              </div>
            </div>

            <div class="group">
              <label for="password" class="block text-xs font-bold text-gray-500 uppercase tracking-wider mb-2 ml-1">Password</label>
              <div class="relative transition-all duration-300 transform group-focus-within:-translate-y-1">
                <div class="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none text-gray-500 group-focus-within:text-toyota-red transition-colors"><Lock size={20} /></div>
                <input 
                  id="password"
                  name="password"
                  type={showPassword ? 'text' : 'password'} 
                  autocomplete="current-password"
                  bind:value={password} 
                  placeholder="Enter your password" 
                  required 
                  class="w-full pl-12 pr-12 py-4 rounded-xl bg-white/5 border border-white/10 text-white placeholder-gray-600 focus:border-toyota-red focus:bg-white/10 focus:ring-1 focus:ring-toyota-red focus:outline-none transition-all duration-300" 
                />
                <button 
                  type="button" 
                  aria-label={showPassword ? "Hide password" : "Show password"}
                  on:click={() => showPassword = !showPassword} 
                  class="absolute inset-y-0 right-0 pr-4 flex items-center text-gray-500 hover:text-white transition-colors cursor-pointer"
                >
                  {#if showPassword} <EyeOff size={20} /> {:else} <Eye size={20} /> {/if}
                </button>
              </div>
            </div>
          </div>

          <div class="flex items-center justify-between">
            <label class="flex items-center gap-2 cursor-pointer group">
              <div class="relative flex items-center">
                <input type="checkbox" bind:checked={rememberMe} class="peer appearance-none w-5 h-5 border border-gray-600 rounded bg-white/5 checked:bg-toyota-red checked:border-toyota-red transition-all" />
                <ShieldCheck size={12} class="absolute text-white opacity-0 peer-checked:opacity-100 top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 pointer-events-none" />
              </div>
              <span class="text-sm text-gray-400 group-hover:text-white transition-colors">Remember me</span>
            </label>
            <a href="#" class="text-sm text-gray-400 hover:text-toyota-red transition-colors font-medium">Forgot password?</a>
          </div>

          <button 
            type="submit" 
            disabled={isLoading} 
            class="w-full py-4 bg-gradient-to-r from-toyota-red to-[#b80012] text-white font-bold text-lg rounded-xl hover:shadow-[0_0_25px_rgba(235,10,30,0.5)] hover:scale-[1.02] active:scale-[0.98] transition-all duration-300 disabled:opacity-70 disabled:cursor-not-allowed flex items-center justify-center gap-2 relative overflow-hidden group"
          >
            <div class="absolute inset-0 -translate-x-full group-hover:animate-shimmer bg-gradient-to-r from-transparent via-white/20 to-transparent z-0"></div>
            
            <span class="relative z-10 flex items-center gap-3">
              {#if isLoading}
                <Loader2 size={24} class="animate-spin" />
                Authenticating...
              {:else}
                Sign In <ArrowRight size={20} class="group-hover:translate-x-1 transition-transform"/>
              {/if}
            </span>
          </button>

        </form>
        
        <p class="text-center text-sm text-gray-500 pt-4">
          By accessing this system, you agree to our <br> 
          <a href="#" class="text-gray-400 hover:text-white underline">Terms of Service</a> and <a href="#" class="text-gray-400 hover:text-white underline">Privacy Policy</a>.
        </p>
      </div>
    {/if}
  </div>

  <div class="hidden lg:block lg:w-[55%] relative overflow-hidden bg-black">
    <img 
      src="https://images.unsplash.com/photo-1586528116311-ad8dd3c8310d?q=80&w=2070&auto=format&fit=crop" 
      alt="Toyota Logistics Warehouse" 
      class="absolute inset-0 w-full h-full object-cover opacity-60 animate-ken-burns"
    />
    
    <div class="absolute inset-0 bg-gradient-to-r from-[#050505] via-[#050505]/60 to-transparent z-10"></div>
    <div class="absolute inset-0 bg-gradient-to-t from-[#050505] via-transparent to-transparent z-10"></div>

    <div class="absolute bottom-16 left-16 z-20 max-w-lg">
      <div class="h-1 w-20 bg-toyota-red mb-6"></div>
      <h3 class="text-4xl font-bold text-white leading-tight mb-4">Efficiency in Motion.</h3>
      <p class="text-gray-300 text-lg">Integrated logistics solutions for seamless operations across the archipelago.</p>
    </div>
  </div>
</div>

<style>
  /* Custom Animations definition because they might not be in tailwind.config.js */
  @keyframes blob {
    0% { transform: translate(0px, 0px) scale(1); }
    33% { transform: translate(30px, -50px) scale(1.1); }
    66% { transform: translate(-20px, 20px) scale(0.9); }
    100% { transform: translate(0px, 0px) scale(1); }
  }
  .animate-blob {
    animation: blob 7s infinite;
  }
  .animation-delay-2000 {
    animation-delay: 2s;
  }

  @keyframes shimmer {
    100% { transform: translateX(100%); }
  }
  .animate-shimmer {
    animation: shimmer 1.5s infinite;
  }

  @keyframes ken-burns {
    0% { transform: scale(1); }
    100% { transform: scale(1.1); }
  }
  .animate-ken-burns {
    animation: ken-burns 20s ease-out infinite alternate;
  }
</style>