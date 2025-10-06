<script>
  export let currentLevel = 1;
  export let totalLevels = 4;
  export let levelNames = [];
  export let levelDescriptions = [];
  
  $: progressPercentage = (currentLevel / totalLevels) * 100;
</script>

<div class="w-full bg-gray-100 rounded-lg p-4 mb-6">
  <div class="flex items-center justify-between mb-2">
    <h3 class="text-lg font-semibold text-gray-800">Level {currentLevel} of {totalLevels}</h3>
    <span class="text-sm text-gray-600">{Math.round(progressPercentage)}% Complete</span>
  </div>
  
  <div class="w-full bg-gray-200 rounded-full h-3 mb-4">
    <div 
      class="bg-blue-600 h-3 rounded-full transition-all duration-500 ease-out"
      style="width: {progressPercentage}%"
    ></div>
  </div>
  
  <div class="grid grid-cols-{totalLevels} gap-2">
    {#each Array(totalLevels) as _, i}
      {@const levelNum = i + 1}
      {@const isActive = levelNum === currentLevel}
      {@const isCompleted = levelNum < currentLevel}
      {@const isFuture = levelNum > currentLevel}
      
      <div class="text-center">
        <div class="w-8 h-8 mx-auto rounded-full flex items-center justify-center text-sm font-semibold mb-1 transition-all duration-200
          {isCompleted ? 'bg-green-500 text-white' : 
           isActive ? 'bg-blue-600 text-white ring-2 ring-blue-300' : 
           'bg-gray-300 text-gray-600'}">
          {levelNum}
        </div>
        {#if levelNames[levelNum - 1]}
          <div class="text-xs font-medium text-gray-700 truncate">
            {levelNames[levelNum - 1]}
          </div>
        {/if}
      </div>
    {/each}
  </div>
  
  {#if levelDescriptions[currentLevel - 1]}
    <div class="mt-3 p-3 bg-blue-50 rounded-lg border border-blue-200">
      <p class="text-sm text-blue-800">
        {levelDescriptions[currentLevel - 1]}
      </p>
    </div>
  {/if}
</div>
