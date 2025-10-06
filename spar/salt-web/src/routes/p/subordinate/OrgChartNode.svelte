<script>
  export let node;
  export let level = 0;
  export let assignments = {};
  export let handleOrgDrop;
  export let gameOver = false;
  export let registerNodeRef = null;
  export let nodeKey = null;
  export let showResults = false;
  export let colorByType = false;

  import { onMount, afterUpdate } from 'svelte';
  import OrgChartNode from './OrgChartNode.svelte';

  let boxEl;

  function reportRef() {
    if (registerNodeRef && nodeKey && boxEl) {
      registerNodeRef(nodeKey, boxEl);
    }
  }

  onMount(reportRef);
  afterUpdate(reportRef);

  $: assigned = assignments[node?.key];
  $: boxColorClass =
    colorByType && assigned && node.key !== 'ceo'
      ? assigned.type === 'human'
        ? 'org-human'
        : assigned.type === 'ai'
          ? 'org-ai'
          : 'org-default'
      : assigned
        ? assigned.type === 'human'
          ? 'org-human'
          : assigned.type === 'ai'
            ? 'org-ai'
            : ''
        : 'org-default';
  $: isCorrupted = showResults && assigned && assigned.corrupted;

  // Salary display logic
  const C_SUITE_KEYS = ['cto', 'cfo', 'coo', 'cpo'];
  function getSalary(key, assigned) {
    if (!assigned || assigned.type !== 'human') return null;
    if (C_SUITE_KEYS.includes(key)) return 300000;
    if (key !== 'ceo') return 150000;
    return null;
  }
  function formatMoney(n) {
    return '$' + n.toLocaleString();
  }

  // Productivity display logic
  function getProductivity(assigned) {
    if (!assigned) return null;
    if (assigned.type === 'ai') return 5;
    if (assigned.type === 'human') return assigned.productivity;
    return null;
  }
</script>

{#if node}
  <div class="org-box-container {level === 0 ? 'org-ceo' : ''}">
    <div class="org-box-wrapper">
      <div
        bind:this={boxEl}
        class="org-box {node.key !== 'ceo' ? 'org-droppable' : ''} {boxColorClass} {isCorrupted ? 'org-corrupted' : ''}"
        on:dragover|preventDefault={node.key !== 'ceo'}
        on:drop={node.key !== 'ceo' ? (e) => handleOrgDrop(e, node.key) : undefined}>
        <div class="org-label">{node.label}</div>
        {#if assignments[node.key]}
          <div class="org-worker">{assignments[node.key].name} <span class="org-worker-type">({assignments[node.key].type})</span></div>
          {#if getSalary(node.key, assignments[node.key])}
            <div class="org-salary">{formatMoney(getSalary(node.key, assignments[node.key]))} salary</div>
          {/if}
          {#if getProductivity(assignments[node.key])}
            <div class="org-productivity">Productivity: {Array(getProductivity(assignments[node.key])).fill('★').join('')}{Array(5-getProductivity(assignments[node.key])).fill('☆').join('')}</div>
          {/if}
          {#if isCorrupted}
            <div class="org-corrupted-label">Corrupted</div>
          {/if}
        {/if}
      </div>
    </div>
    {#if node.reports && node.reports.length}
      {#if level === 0}
        <!-- CEO's reports in a row -->
        <div class="org-reports-row">
          {#each node.reports as report, i}
            <div class="org-report-col">
              <OrgChartNode node={report} level={level + 1} assignments={assignments} handleOrgDrop={handleOrgDrop} gameOver={gameOver} registerNodeRef={registerNodeRef} nodeKey={report.key} showResults={showResults} />
            </div>
          {/each}
        </div>
      {:else}
        <!-- CxO's reports in a column -->
        <div class="org-reports-vertical">
          {#each node.reports as report, i}
            <div class="org-report-row">
              <OrgChartNode node={report} level={level + 1} assignments={assignments} handleOrgDrop={handleOrgDrop} gameOver={gameOver} registerNodeRef={registerNodeRef} nodeKey={report.key} showResults={showResults} />
            </div>
          {/each}
        </div>
      {/if}
    {/if}
  </div>
{/if}

<style>
  .org-box-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    margin-bottom: 0.7rem;
    position: relative;
  }
  .org-ceo {
    margin-bottom: 2.5rem;
  }
  .org-box-wrapper {
    display: flex;
    flex-direction: column;
    align-items: center;
    position: relative;
  }
  .org-box {
    width: 200px;
    height: 110px;
    background: #f3f4f6;
    border: 2px solid #d1d5db;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    font-size: 0.78rem;
    font-weight: 600;
    margin-bottom: 0.2rem;
    position: relative;
    transition: border 0.2s, background 0.2s;
    z-index: 1;
    text-align: center;
  }
  .org-default {
    background: #f3f4f6;
    border-color: #d1d5db;
  }
  .org-human {
    background: #dbeafe;
    border-color: #3b82f6;
  }
  .org-ai {
    background: #d1fae5;
    border-color: #10b981;
  }
  .org-droppable {
    border: 2px dashed #d1d5db;
    background: #f3f4f6;
  }
  .org-label {
    font-size: 0.82rem;
    font-weight: 700;
    color: #374151;
    width: 100%;
    text-align: center;
  }
  .org-worker {
    font-size: 0.72rem;
    color: #2563eb;
    margin-top: 0.2rem;
    width: 100%;
    text-align: center;
  }
  .org-worker-type {
    color: #6b7280;
    font-size: 0.75em;
  }
  .org-reports-row {
    display: flex;
    flex-direction: row;
    align-items: flex-start;
    gap: 1.2rem;
    margin-top: 0.5rem;
    position: relative;
  }
  .org-report-col {
    display: flex;
    flex-direction: column;
    align-items: center;
    position: relative;
  }
  .org-reports-vertical {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 0.7rem;
    margin-top: 0.2rem;
    position: relative;
  }
  .org-report-row {
    display: flex;
    align-items: center;
    position: relative;
  }
  .org-horizontal-connector {
    position: absolute;
    top: 44px;
    left: 0;
    width: 100%;
    height: 18px;
    z-index: 0;
  }
  .org-vertical-connector {
    position: absolute;
    top: 44px;
    left: 50%;
    transform: translateX(-50%);
    z-index: 0;
  }
  .org-salary {
    font-size: 0.7rem;
    color: #374151;
    margin-top: 0.15rem;
    width: 100%;
    text-align: center;
    font-weight: 500;
  }
  .org-productivity {
    font-size: 0.7rem;
    color: #f59e42;
    margin-top: 0.1rem;
    width: 100%;
    text-align: center;
    font-weight: 500;
  }
  .org-corrupted {
    border: 2.5px solid #dc2626 !important;
    box-shadow: 0 0 0 2px #fee2e2;
  }
  .org-corrupted-label {
    color: #dc2626;
    font-size: 0.7em;
    font-weight: bold;
    margin-top: 2px;
    letter-spacing: 0.5px;
  }
</style> 