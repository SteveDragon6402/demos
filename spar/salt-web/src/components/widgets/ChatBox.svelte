<script>
  import { onMount } from 'svelte';
  import { Markdown, DoThisPrompt } from '$ui';
  import { Popover } from 'flowbite-svelte';
  import { Tooltip } from 'flowbite-svelte';
  import { platformInfo } from '$lib/utils/platform';
  import ReasoningDisplay from './ReasoningDisplay.svelte';

  const isMobile = platformInfo.isMobile;

  export let messages = [];
  export let hiddenMessages = [];
  export let placeholder = "Send a message...";
  export let loading = false;
  export let height = "600px";
  export let header = "AI Chat";
  export let dark = true;
  export let customStyle = s => s;
  export let disabled = false; // Whether the input should be disabled
  export let showThinking = true; // Whether to show thinking tokens

  export let collapsed = false;
  export let hidden = false;

  export let focus;
  focus = () => {
    if (textareaElement) {
      textareaElement.select();
    }
  };

  export let classNames = '';
  export { classNames as class };
  
  let inputValue = "";
  let textareaElement;
  let messagesContainer;

  let userHasScrolled = false;
  let lastMessageCount = messages.length;

  $: if (lastMessageCount !== messages.length) {
    lastMessageCount = messages.length;
    userHasScrolled = false;
    setTimeout(() => userHasScrolled = false, 250);
  }

  $: currentText = messages[messages.length - 1]?.content;
  $: if (messagesContainer && currentText !== undefined) {
    requestAnimationFrame(() => {
      if (!userHasScrolled && messagesContainer) {
        messagesContainer.scrollTo({
          top: messagesContainer.scrollHeight,
          behavior: 'auto'
        });
        setTimeout(() => userHasScrolled = false, 200);
      }
    });
  }

  onMount(() => {
    messagesContainer?.addEventListener('scroll', handleScroll);
    return () => messagesContainer?.removeEventListener('scroll', handleScroll);
  });

  function handleScroll() {
    if (!messagesContainer) return;

    const isAtBottom = messagesContainer.scrollTop + messagesContainer.clientHeight >= messagesContainer.scrollHeight;
    if (isAtBottom) {
      userHasScrolled = false;
    }
    else {
      userHasScrolled = true;
    }
  }

  function handleSubmit() {
    if (!inputValue.trim() || loading || disabled) return;

    const message = {
      role: 'user',
      content: inputValue
    };
    
    messages = [...messages, message];
    inputValue = "";
    
    if (textareaElement) {
      textareaElement.style.height = 'auto';
    }
    
    dispatch('submit', message.content);
  }

  function handleKeydown(event) {
    if (event.key === 'Enter' && !event.shiftKey && !disabled) {
      event.preventDefault();
      handleSubmit();
    }
  }

  function autoResize(event) {
    // event.target.style.height = 'auto';
    // event.target.style.height = event.target.scrollHeight + 'px';
  }

  import { createEventDispatcher } from 'svelte';
  const dispatch = createEventDispatcher();
</script>

<div
  class="flex flex-col { dark ? 'bg-[#343541]' : 'bg-white' } rounded-xl border-0 overflow-hidden transition-all { collapsed ? 'duration-100' : 'duration-300' } { classNames }"
  style="{ hidden ? 'max-height: 0px; opacity: 0%;' : `max-height: calc(${height} + 300px); opacity: 100%;` }"
>

  <div class="{ !header ? 'hidden' : '' } flex items-center justify-center px-4 py-4 bg-[#343541]">
    <span class="text-white text-xl font-medium">{ header }</span>
  </div>

  <div 
    bind:this={messagesContainer}
    class="chatMessages flex-1 overflow-y-auto w-full transition-all duration-300 { collapsed ? '' : '' }"
    style="{ collapsed ? 'height: 0px; min-height: 0px; max-height: 0px;' : `height: ${height}; min-height: ${height}; max-height: ${height}` }"
  >
    <div class="space-y-0">
    {#each messages as message, index}
      <div class="flex items-start gap-4 px-4 sm:px-6 py-4 { !dark && index === 0 ? 'border-b border-t-0' : '' } {message.role === 'user' ? (dark ? 'bg-[#404150]' : 'bg-gray-100 border-y') : ''}">

        <div class="flex-shrink-0 pt-2 font-semibold">
          {#if message.role === 'user'}
            <div id="chatbox-person-icon-{index}" class="w-8 h-8 rounded-sm flex items-center justify-center { dark ? 'bg-white text-[#343541]' : 'bg-primary-800 text-white' }">
              H
            </div>
          {:else}
            <div id="chatbox-person-icon-{index}" class="w-8 h-8 rounded-sm bg-[#0ca37f] text-white flex items-center justify-center">
              AI
            </div>
          {/if}
        </div>
        
        <!-- Message content with reasoning display -->
        <div class="flex-1 max-w-[90%] min-w-0">
          <!-- Reasoning display for AI messages -->
          {#if message.role === 'assistant'}
            <ReasoningDisplay 
              {hiddenMessages} 
              messageIndex={index} 
              {showThinking}
            />
          {/if}
          
          <!-- Message bubble -->
          <div class="chatMessage rounded-3xl px-2 sm:px-3 py-3 { dark ? 'text-white' : 'text-soft' }">
            <Markdown
              text={message.content}
              format={customStyle}
              streaming={ loading }
              cursor={ loading && message.role !== 'user' && index === messages.length - 1 }
            />
          </div>
        </div>

      </div>
    {/each}
    </div>

    <!-- Extra space at bottom -->
    <div style="height: 10px"></div>
  </div>

  <div class="p-4 { dark ? '' : `${collapsed ? 'bg-white' : 'bg-gray-100 border-t' }` }">
    <form 
      on:submit|preventDefault={handleSubmit}
      class="flex items-end gap-2"
    >
      <div class="flex-1 flex">
        <textarea
          bind:value={inputValue}
          bind:this={textareaElement}
          on:keydown={handleKeydown}
          on:input={autoResize}
          placeholder={placeholder}
          rows="1"
          disabled={disabled}
          class="w-full focus:ring-0 resize-none rounded-lg border px-6 py-3 pr-12 { dark ? 'border-transparent focus:border-transparent text-white bg-[#404150]' : 'border-gray-300 focus:border-gray-300 text-black bg-white' } { disabled ? 'opacity-50 cursor-not-allowed' : '' }"
        ></textarea>
        
        <button
          type="submit"
          disabled={loading || !inputValue.trim() || disabled}
          class="-ml-[3.2rem] mt-[0.01rem] p-[0.6rem] bg-transparent { dark ? 'text-white' : 'text-primary-700' } rounded-2xl opacity-80 hover:opacity-100 disabled:opacity-30 disabled:cursor-not-allowed transition-colors"
        >
          {#if loading}
            <div class="text-black w-5 h-5 border-2 { dark ? 'border-white' : 'border-gray-700' } border-t-transparent rounded-full animate-spin"></div>
          {:else}
            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" class="w-5 h-5">
              <path d="M3.478 2.404a.75.75 0 0 0-.926.941l2.432 7.905H13.5a.75.75 0 0 1 0 1.5H4.984l-2.432 7.905a.75.75 0 0 0 .926.94 60.519 60.519 0 0 0 18.445-8.986.75.75 0 0 0 0-1.218A60.517 60.517 0 0 0 3.478 2.404Z" />
            </svg>
          {/if}
        </button>
      </div>
    </form>
  </div>
</div>
