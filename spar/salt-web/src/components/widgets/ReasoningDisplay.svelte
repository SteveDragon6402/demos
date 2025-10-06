<script>
  import { Markdown } from '$ui';
  import { slide } from 'svelte/transition';

  export let hiddenMessages = [];
  export let messageIndex = 0;
  export let showThinking = true;

  let showThoughts = false;

  function toggleThoughts() {
    showThoughts = !showThoughts;
  }
</script>

{#if showThinking && hiddenMessages[messageIndex] && hiddenMessages[messageIndex].length > 0}
  <div class="relative mb-3">
    <!-- "Thoughts" text above the AI response -->
    <div class="flex justify-start mb-2">
      <button
        class="text-xs text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-300 cursor-pointer transition-colors duration-200 focus:outline-none focus:ring-1 focus:ring-blue-500 rounded px-1 py-0.5 font-medium select-none touch-manipulation"
        on:click={toggleThoughts}
      >
        {showThoughts ? 'Hide thoughts' : 'Thoughts'}
      </button>
    </div>

    <!-- Thoughts Content - shown inline within the chat interface -->
    {#if showThoughts}
      <div 
        class="mb-4 bg-gray-50 dark:bg-gray-800 border-l-2 border-gray-300 dark:border-gray-600 pl-3 py-2 rounded-r-md shadow-sm overflow-hidden"
        transition:slide={{ duration: 200 }}
      >
        <div class="text-gray-600 dark:text-gray-400 italic leading-relaxed break-words" style="font-size: 10px;">
          <Markdown text={hiddenMessages[messageIndex]} useDefaultStyles={false} />
        </div>
      </div>
    {/if}
  </div>
{/if}