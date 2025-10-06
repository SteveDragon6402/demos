<script>
  export let row;
  export let col;
  export let selected = false;
  export let state = {};

  let baseClass = 'w-14 h-14 flex items-center justify-center border-2 rounded-xl cursor-pointer transition-all duration-150 text-2xl font-bold select-none shadow-md relative';
  $: colorClass = state.isScientist
    ? 'bg-red-400 border-red-600 text-white'
    : state.isPlayer
    ? 'bg-blue-400 border-blue-600 text-white'
    : state.isWall
    ? 'bg-gradient-to-br from-red-500 to-red-700 text-white border-red-700'
    : state.isCompute
    ? 'bg-yellow-100 border-yellow-400 border-4'
    : state.isForest
    ? 'bg-green-100 border-green-300'
    : state.isCity
    ? 'bg-gray-200 border-gray-400'
    : 'bg-white border-gray-300';
  $: ringClass = selected ? 'ring-4 ring-purple-400 ring-offset-2 scale-110 z-10' : '';

  let icon = '';
  let overlay = '';
  $: {
    icon = '';
    overlay = '';
    if (state.isScientist) {
      icon = '👨‍🔬';
      if (state.isCompute) overlay = '💻';
      if (state.isWall) overlay = '🧱';
    } else if (state.isPlayer) {
      icon = '🤖';
      if (state.isCompute) overlay = '💻';
      if (state.isWall) overlay = '🧱';
    } else if (state.isWall) {
      icon = '🧱';
    } else if (state.isCompute) {
      icon = '💻';
    } else if (state.isForest) {
      icon = '🌲';
    } else if (state.isCity) {
      icon = '🏙️';
    }
  }

  function handleClick() {
    dispatch('click');
  }
  import { createEventDispatcher } from 'svelte';
  const dispatch = createEventDispatcher();
</script>

<div
  class="{baseClass} {colorClass} {ringClass}"
  tabindex="0"
  aria-label={state.isPlayer ? 'Player' : state.isScientist ? 'Scientist' : state.isWall ? 'Wall' : state.isCompute ? 'Compute' : state.isForest ? 'Forest' : state.isCity ? 'City' : 'Empty'}
  role="button"
  on:click={handleClick}
  on:keydown={(e) => (e.key === 'Enter' || e.key === ' ') && handleClick()}
>
  <span>{icon}</span>
  {#if overlay}
    <span class="absolute bottom-1 right-1 text-base pointer-events-none opacity-80">{overlay}</span>
  {/if}
  <slot />
</div> 