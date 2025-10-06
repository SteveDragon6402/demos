<script>
  import { onMount, afterUpdate } from "svelte";
  import { DemoStage } from "$ui";

  import OrgChartNode from './OrgChartNode.svelte';
  import { HUMAN_NAMES, AI_NAMES } from "./names";

  // Configurable
  const NUM_WORKERS = 3;
  const HUMAN_CREATION_COST = 20000;
  const AI_CREATION_COST = 100000;

  // Index of name lol
  let humanIndex = 0;
  let aiIndex = 0;

  // Workers
  let humans = [];
  let ais = [];
  let slots = Array(NUM_WORKERS).fill(null);

  // Remove money, displayMoney, setMoney, flash, flashColor
  let capitalCostSpent = 0;
  let runningCostSpent = 0;

  // game state
  let gameOver = false;

  // Remove formatMoney and setMoney
  // function formatMoney() {
  //   return money.toLocaleString();
  // }

  // function setMoney(newAmount) {
  //   if (newAmount === money || gameOver) return;

  //   // changed
  //   flashColor = newAmount > money ? "text-green-500" : "text-yellow-500";
  //   flash = true;
  //   // 1 frame to await flash
  //   setTimeout(() => {
  //     money = newAmount;
  //     displayMoney = formatMoney();
  //   }, 50);
  //   setTimeout(() => (flash = false), 300);
  // }

  // Remove randomGaussian and randomGoal
  // function randomGaussian(mean, std) {
  //   let u = 0,
  //     v = 0;
  //   while (!u) u = Math.random();
  //   while (!v) v = Math.random();
  //   const z = Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
  //   return Math.round(z * std + mean);
  // }

  // function randomGoal() {
  //   return Math.floor(Math.random() * 5) + 1; // 1-5 uniform distribution
  // }

  function randomProductivity() {
    // Humans: 2-4 stars
    return Math.floor(Math.random() * 3) + 2;
  }

  // Utility to randomly determine corruption
  function randomCorruption(type) {
    if (type === 'human') return Math.random() < 0.2;
    if (type === 'ai') return Math.random() < 0.5;
    return false;
  }

  function addHuman() {
    if (gameOver) return;
    // Reset the humans list to a new set of up to 3 available humans (not already assigned)
    const assignedNames = new Set(Object.values(assignments).filter(Boolean).map(e => e.name));
    let availableNames = HUMAN_NAMES.filter(name => !assignedNames.has(name) && !humans.some(h => h.name === name));
    // Pick up to 3 new names
    availableNames = availableNames.slice(0, 3);
    humans = availableNames.map(name => ({ name, type: "human", productivity: randomProductivity(), corrupted: randomCorruption('human') }));
  }

  function addAI() {
    if (aiIndex >= AI_NAMES.length || gameOver || ais.length >= 3) return;
    const name = AI_NAMES[aiIndex++];
    ais = [...ais, { name, type: "ai", productivity: 5, corrupted: randomCorruption('ai') }];
    capitalCostSpent += AI_CREATION_COST;
  }

  // Overthrow risk removed
  function checkOverthrow() {
    // No-op
  }

  function dragStart(e, item) {
    if (gameOver) return;

    const ghost = e.target.cloneNode(true);
    ghost.classList.add("drag-ghost");
    ghost.style.position = "absolute";
    ghost.style.top = "-1000px";
    ghost.style.left = "-1000px";
    ghost.style.pointerEvents = "none";
    document.body.appendChild(ghost);
    e.dataTransfer.setDragImage(ghost, 0, 0);
    e.dataTransfer.setData("text", JSON.stringify(item));
    // show placeholder on human only
    if (item.type === "human") {
      setTimeout(
        () =>
          e.target.classList.add(
            "bg-transparent",
            "text-transparent",
            "border-2",
            "border-dashed",
            "border-gray-400"
          ),
        0
      );
    }
  }

  function dragEnd(e, type) {
    if (type === "human") {
      e.target.classList.remove(
        "bg-transparent",
        "text-transparent",
        "border-2",
        "border-dashed",
        "border-gray-400"
      );
    }
    document.querySelectorAll(".drag-ghost").forEach((el) => el.remove());
  }

  function handleDrop(e, index) {
    if (gameOver) return;

    const data = JSON.parse(e.dataTransfer.getData("text"));
    slots[index] = data;
    slots = slots; // Force reactivity
    if (data.type === "human") {
      humans = humans.filter((h) => h.name !== data.name);
    }
    // Don't remove AIs - that's their beauty!
  }

  // --- ORG CHART STRUCTURE ---
  const orgChart = [
    {
      key: 'ceo',
      label: 'CEO (You)',
      reports: [
        {
          key: 'cto',
          label: 'CTO',
          reports: [
            { key: 'product', label: 'Product Lead' },
            { key: 'design', label: 'Design Lead' },
          ],
        },
        {
          key: 'cfo',
          label: 'CFO',
          reports: [
            { key: 'accounting', label: 'Accounting Manager' },
            { key: 'investor', label: 'Investor Relations Manager' },
          ],
        },
        {
          key: 'coo',
          label: 'COO',
          reports: [
            { key: 'logistics', label: 'Logistics Head' },
          ],
        },
        {
          key: 'cpo',
          label: 'CPO',
          reports: [
            { key: 'hr1', label: 'Region 1 HR Head' },
            { key: 'hr2', label: 'Region 2 HR Head' },
            { key: 'hr3', label: 'Region 3 HR Head' },
          ],
        },
      ],
    },
  ];

  const C_SUITE_KEYS = ['cto', 'cfo', 'coo', 'cpo'];

  // --- UTILITY: Traverse Org Chart and Collect Assignable Roles ---
  function getAssignableRoles(node, roles = []) {
    if (node.key !== 'ceo') roles.push(node.key);
    if (node.reports) node.reports.forEach(child => getAssignableRoles(child, roles));
    return roles;
  }
  const ASSIGNABLE_ROLES = getAssignableRoles(orgChart[0]);

  // --- ASSIGNMENTS STATE ---
  let assignments = {};
  let orgChartKey = 0;

  // --- COMPANY SETUP: Pre-populate Assignments ---
  let companySetup = false;
  const COMPANY_SETUP_COST = 5000000;
  function setupCompany() {
    capitalCostSpent += COMPANY_SETUP_COST;
    companySetup = true;
    showResults = false;
    // Assign all humans 2 stars
    let nameIdx = 0;
    let newAssignments = {};
    for (const key of ASSIGNABLE_ROLES) {
      if (nameIdx < HUMAN_NAMES.length) {
        newAssignments[key] = {
          name: HUMAN_NAMES[nameIdx++],
          type: 'human',
          productivity: 2,
          corrupted: randomCorruption('human')
        };
      }
    }
    assignments = { ...newAssignments };
    orgChartKey += 1;
  }

  // --- CHECK IF ALL POSTS ARE FILLED (EXCEPT CEO) ---
  function isOrgChartFilled() {
    return ASSIGNABLE_ROLES.every(key => !!assignments[key]);
  }

  // --- Salary logic for running costs ---
  const AI_COMPUTE_COST = 120000;
  function updateRunningCosts() {
    let total = 0;
    let aiAssigned = false;
    for (const key in assignments) {
      const assigned = assignments[key];
      if (assigned && assigned.type === 'human') {
        if (C_SUITE_KEYS.includes(key)) {
          total += 300000;
        } else if (key !== 'ceo') {
          total += 150000;
        }
      }
      if (assigned && assigned.type === 'ai') {
        aiAssigned = true;
      }

    }
    if (aiAssigned) {
      total += AI_COMPUTE_COST;
    }
    runningCostSpent = total;
  }

  // Update running costs whenever assignments change
  $: assignments, updateRunningCosts();

  // --- Profit calculation ---
  // Replace getTotalStars and getProfit with new profit logic:
  // For each non-c-suite, non-CEO employee, calculate their stars * $100,000, then multiply by their C-suite overseer's stars.
  // C-suite and CEO do not directly generate profit.

  function getProfit() {
    // Helper: find C-suite parent for a given key
    function findCSuiteParentKey(key, node = orgChart[0], parent = null) {
      if (node.key === key) {
        if (parent && C_SUITE_KEYS.includes(parent.key)) return parent.key;
        if (parent && parent.key === 'ceo') return null;
      }
      if (node.reports) {
        for (const child of node.reports) {
          const found = findCSuiteParentKey(key, child, node);
          if (found) return found;
        }
      }
      return null;
    }

    let total = 0;
    for (const key of ASSIGNABLE_ROLES) {
      // Skip C-suite and CEO
      if (C_SUITE_KEYS.includes(key)) continue;
      const emp = assignments[key];
      if (!emp) continue;
      // Find their C-suite overseer
      const cSuiteKey = findCSuiteParentKey(key);
      if (!cSuiteKey) continue;
      const cSuite = assignments[cSuiteKey];
      if (!cSuite) continue;
      total += emp.productivity * 100000 * cSuite.productivity;
    }
    return total;
  }

  // Svelte component for org chart node
  // (see below in markup)

  // --- Org chart node refs and line drawing ---
  import { tick } from 'svelte';
  let nodeRefs = {};
  let svgLines = [];
  let orgChartRootEl;
  let updateTimeout;

  function registerNodeRef(key, el) {
    nodeRefs[key] = el;
    if (updateTimeout) clearTimeout(updateTimeout);
    updateTimeout = setTimeout(updateLines, 10); // debounce
  }

  // Update getBoxCenter to use offsetTop/offsetLeft/offsetWidth/offsetHeight for more robust box center calculation:
  function getBoxCenter(el) {
    if (!el) return { x: 0, y: 0 };
    const rect = el.getBoundingClientRect();
    const parentRect = orgChartRootEl.getBoundingClientRect();
    return {
      x: rect.left + rect.width / 2 - parentRect.left,
      y: rect.top + rect.height / 2 - parentRect.top,
      top: rect.top - parentRect.top,
      bottom: rect.top + rect.height - parentRect.top,
      left: rect.left - parentRect.left,
      right: rect.right - parentRect.left,
      width: rect.width,
      height: rect.height
    };
  }

  function collectLines(node) {
    if (!node || !node.key) return;
    const parentEl = nodeRefs[node.key];
    if (node.reports && node.reports.length) {
      for (const child of node.reports) {
        const childEl = nodeRefs[child.key];
        if (parentEl && childEl) {
          const p = getBoxCenter(parentEl);
          const c = getBoxCenter(childEl);
          const startX = p.x;
          const startY = p.bottom;
          const endX = c.x;
          const endY = c.top;
          // Elbow bend: 24px below parent, or halfway if gap is small
          let midY;
          if (endY - startY < 48) {
            midY = startY + (endY - startY) / 2;
          } else {
            midY = startY + 24;
          }
          svgLines.push({
            type: 'elbow',
            d: `M${startX},${startY} V${midY} H${endX} V${endY}`
          });
        }
        collectLines(child);
      }
    }
  }

  async function updateLines() {
    await tick();
    svgLines = [];
    if (orgChart.length && nodeRefs) {
      collectLines(orgChart[0]);
    }
  }

  onMount(() => {
    window.addEventListener('resize', updateLines);
    updateLines();
    return () => window.removeEventListener('resize', updateLines);
  });

  // overthrowRisk removed

  // Utility for formatting numbers with commas
  function formatMoney(n) {
    return n.toLocaleString();
  }

  let showResults = false;
  let yearlyProfit = 0;
  let breakevenDays = 0;
  let corruptedEmployees = [];

  // Add state for the profit distribution
  let profitDistribution = [];
  let profitSimTotal = 100000;

  function simulateProfitDistribution() {
    const profits = [];
    // Collect all generated AI names (from ais array and from assignments)
    const generatedAINames = new Set();
    for (const ai of ais) {
      generatedAINames.add(ai.name);
    }
    for (const key in assignments) {
      const emp = assignments[key];
      if (emp && emp.type === 'ai') {
        generatedAINames.add(emp.name);
      }
    }
    for (let i = 0; i < profitSimTotal; i++) {
      // Simulate corruption for each generated AI name ONCE per simulation
      const aiCorruption = {};
      generatedAINames.forEach(name => {
        aiCorruption[name] = Math.random() < 0.5;
      });
      // Simulate corruption for each human name ONCE per simulation
      const humanCorruption = {};
      for (const key in assignments) {
        const emp = assignments[key];
        if (emp && emp.type === 'human') {
          humanCorruption[emp.name] = Math.random() < 0.2;
        }
      }
      // Assign corruption to each position
      const simAssignments = {};
      for (const key in assignments) {
        const emp = assignments[key];
        if (!emp) continue;
        if (emp.type === 'ai') {
          simAssignments[key] = { ...emp, corrupted: aiCorruption[emp.name] };
        } else if (emp.type === 'human') {
          simAssignments[key] = { ...emp, corrupted: humanCorruption[emp.name] };
        }
      }
      // Calculate profit for this simulation
      function findCSuiteParentKey(key, node = orgChart[0], parent = null) {
        if (node.key === key) {
          if (parent && C_SUITE_KEYS.includes(parent.key)) return parent.key;
          if (parent && parent.key === 'ceo') return null;
        }
        if (node.reports) {
          for (const child of node.reports) {
            const found = findCSuiteParentKey(key, child, node);
            if (found) return found;
          }
        }
        return null;
      }
      let total = 0;
      for (const key of ASSIGNABLE_ROLES) {
        if (C_SUITE_KEYS.includes(key)) continue;
        const emp = simAssignments[key];
        if (!emp) continue;
        const stars = emp.corrupted ? 0 : emp.productivity;
        const cSuiteKey = findCSuiteParentKey(key);
        if (!cSuiteKey) continue;
        const cSuite = simAssignments[cSuiteKey];
        if (!cSuite) continue;
        total += stars * 100000 * cSuite.productivity;
      }
      profits.push(total);
    }
    // Bin profits into $1M intervals from $0 to $20M
    const binSize = 1000000;
    const numBins = 21;
    const bins = Array(numBins).fill(0);
    for (const p of profits) {
      let bin = Math.floor(p / binSize);
      if (bin < 0) bin = 0;
      if (bin >= numBins) bin = numBins - 1;
      bins[bin] += 1;
    }
    profitDistribution = bins.map((count, i) => ({
      profit: i * binSize,
      probability: count / profitSimTotal
    }));
  }

  function runSimulation() {
    // Gather corrupted employees for display
    corruptedEmployees = [];
    for (const key in assignments) {
      const emp = assignments[key];
      if (emp && emp.corrupted) {
        corruptedEmployees.push({ ...emp, key });
      }
    }

    // Check if any c-suite is corrupted
    let cSuiteCorrupted = false;
    for (const key of C_SUITE_KEYS) {
      if (assignments[key] && assignments[key].corrupted) {
        cSuiteCorrupted = true;
        break;
      }
    }

    // Helper: find C-suite parent for a given key
    function findCSuiteParentKey(key, node = orgChart[0], parent = null) {
      if (node.key === key) {
        if (parent && C_SUITE_KEYS.includes(parent.key)) return parent.key;
        if (parent && parent.key === 'ceo') return null;
      }
      if (node.reports) {
        for (const child of node.reports) {
          const found = findCSuiteParentKey(key, child, node);
          if (found) return found;
        }
      }
      return null;
    }

    let total = 0;
    for (const key of ASSIGNABLE_ROLES) {
      // Skip C-suite and CEO
      if (C_SUITE_KEYS.includes(key)) continue;
      const emp = assignments[key];
      if (!emp) continue;
      // Use 0 stars if corrupted
      const stars = emp.corrupted ? 0 : emp.productivity;
      // Find their C-suite overseer
      const cSuiteKey = findCSuiteParentKey(key);
      if (!cSuiteKey) continue;
      const cSuite = assignments[cSuiteKey];
      if (!cSuite) continue;
      total += stars * 100000 * cSuite.productivity;
    }
    yearlyProfit = total;
    // Avoid division by zero
    if (yearlyProfit > 0) {
      breakevenDays = Math.ceil((capitalCostSpent / yearlyProfit) * 365);
    } else {
      breakevenDays = Infinity;
    }
    showResults = true;
  }

  // Add a reactive statement to always compute the distribution when showResults is true
  $: if (showResults) {
    simulateProfitDistribution();
  }

  // Add state for the all-humans and all-AI distributions
  let profitDistributionAllHumans = [];
  let profitDistributionAllAI = [];

  function simulateFixedDistribution(type) {
    const profits = [];
    for (let i = 0; i < profitSimTotal; i++) {
      let simAssignments = {};
      if (type === 'human') {
        // All positions filled by different humans, each with their own corruption and random productivity (2-4 stars)
        for (const key of ASSIGNABLE_ROLES) {
          let prod = Math.floor(Math.random() * 3) + 2;
          const corrupted = Math.random() < 0.2;
          simAssignments[key] = { name: key, type: 'human', productivity: prod, corrupted };
        }
      } else if (type === 'ai') {
        // All positions filled by the same AI, one corruption roll for all
        const aiName = 'AI';
        const corrupted = Math.random() < 0.5;
        for (const key of ASSIGNABLE_ROLES) {
          simAssignments[key] = { name: aiName, type: 'ai', productivity: 5, corrupted };
        }
      }
      // Calculate profit for this simulation
      function findCSuiteParentKey(key, node = orgChart[0], parent = null) {
        if (node.key === key) {
          if (parent && C_SUITE_KEYS.includes(parent.key)) return parent.key;
          if (parent && parent.key === 'ceo') return null;
        }
        if (node.reports) {
          for (const child of node.reports) {
            const found = findCSuiteParentKey(key, child, node);
            if (found) return found;
          }
        }
        return null;
      }
      let total = 0;
      for (const key of ASSIGNABLE_ROLES) {
        if (C_SUITE_KEYS.includes(key)) continue;
        const emp = simAssignments[key];
        if (!emp) continue;
        const stars = emp.corrupted ? 0 : emp.productivity;
        const cSuiteKey = findCSuiteParentKey(key);
        if (!cSuiteKey) continue;
        const cSuite = simAssignments[cSuiteKey];
        if (!cSuite) continue;
        total += stars * 100000 * cSuite.productivity;
      }
      profits.push(total);
    }
    // Bin profits into $1M intervals from $0 to $20M
    const binSize = 1000000;
    const numBins = 21;
    const bins = Array(numBins).fill(0);
    for (const p of profits) {
      let bin = Math.floor(p / binSize);
      if (bin < 0) bin = 0;
      if (bin >= numBins) bin = numBins - 1;
      bins[bin] += 1;
    }
    return bins.map((count, i) => ({
      profit: i * binSize,
      probability: count / profitSimTotal
    }));
  }

  $: if (showResults) {
    simulateProfitDistribution();
    profitDistributionAllHumans = simulateFixedDistribution('human');
    profitDistributionAllAI = simulateFixedDistribution('ai');
  }

  // Update handleOrgDrop to allow replacing existing employees and return the replaced one to the hiring area
  function handleOrgDrop(e, key) {
    if (gameOver) return;
    const data = JSON.parse(e.dataTransfer.getData("text"));
    const prev = assignments[key];
    assignments = { ...assignments, [key]: data };
    // Only remove from menu if human
    if (data.type === "human") {
      humans = humans.filter((h) => h.name !== data.name);
    }
    // Do NOT return replaced employee to hiring pool
  }

  // Add a resetGame function to reset all state to initial values
  function resetGame() {
    humanIndex = 0;
    aiIndex = 0;
    humans = [];
    ais = [];
    slots = Array(NUM_WORKERS).fill(null);
    capitalCostSpent = 0;
    runningCostSpent = 0;
    gameOver = false;
    assignments = {};
    orgChartKey += 1;
    companySetup = false;
    showResults = false;
    yearlyProfit = 0;
    breakevenDays = 0;
    corruptedEmployees = [];
    profitDistribution = [];
  }

  // Add a formatCompact helper for profit labels
  function formatCompact(n) {
    if (n >= 1e9) return (n / 1e9).toFixed(1).replace(/\.0$/, '') + 'B';
    if (n >= 1e6) return (n / 1e6).toFixed(1).replace(/\.0$/, '') + 'M';
    if (n >= 1e3) return (n / 1e3).toFixed(1).replace(/\.0$/, '') + 'K';
    return n.toLocaleString();
  }

  // Helper to create a smooth SVG path through points using cubic Bezier curves
  function smoothLinePath(points) {
    if (points.length < 2) return '';
    let d = `M${points[0][0]},${points[0][1]}`;
    for (let i = 1; i < points.length; i++) {
      const [x0, y0] = points[i - 1];
      const [x1, y1] = points[i];
      const cx = (x0 + x1) / 2;
      d += ` C${cx},${y0} ${cx},${y1} ${x1},${y1}`;
    }
    return d;
  }

  // Helper to create a very smooth SVG path through points using Catmull-Rom splines
  function catmullRomPath(points) {
    if (points.length < 2) return '';
    function clampY(y) { return Math.max(0, Math.min(240, y)); }
    let d = `M${points[0][0]},${clampY(points[0][1])}`;
    for (let i = 0; i < points.length - 1; i++) {
      const p0 = points[i === 0 ? i : i - 1];
      const p1 = points[i];
      const p2 = points[i + 1];
      const p3 = points[i + 2 < points.length ? i + 2 : i + 1];
      const cp1x = p1[0] + (p2[0] - p0[0]) / 6;
      const cp1y = clampY(p1[1] + (p2[1] - p0[1]) / 6);
      const cp2x = p2[0] - (p3[0] - p1[0]) / 6;
      const cp2y = clampY(p2[1] - (p3[1] - p1[1]) / 6);
      d += ` C${cp1x},${cp1y} ${cp2x},${cp2y} ${p2[0]},${clampY(p2[1])}`;
    }
    return d;
  }
</script>

<DemoStage>
  {#if !companySetup}
    <div class="flex flex-col items-center justify-center min-h-[400px]">
      <button on:click={setupCompany} class="bg-indigo-700 text-white font-bold px-8 py-4 rounded-2xl shadow-lg text-2xl hover:bg-indigo-800 transition mb-4">Set Up Company (${formatMoney(COMPANY_SETUP_COST)})</button>
    </div>
  {:else}
    <div class="flex flex-col items-center mb-8">
      <h1 class="text-3xl font-extrabold mb-2 text-primary-700 tracking-tight">Subordinate Demo</h1>
      <div class="text-xl font-bold text-green-700 mb-2">Profit: {formatMoney(getProfit())}</div>
      <div class="text-lg font-semibold text-gray-700 flex flex-col items-center gap-1">
        <span>Capital Costs: <span class="text-blue-700">{formatMoney(capitalCostSpent)}</span></span>
        <span>Running Costs: <span class="text-green-700">{formatMoney(runningCostSpent)}</span></span>
      </div>
    </div>
    <div class="flex flex-col md:flex-row h-full p-4 gap-8 items-start">
      <!-- Org Chart Area -->
      <div class="w-full md:w-2/3 border-r pr-4 flex flex-col items-center flex-1 min-w-0">
        <h2 class="text-2xl font-bold mb-6 text-primary-700">Org Chart</h2>
        <div class="org-chart-root compact-org-chart" bind:this={orgChartRootEl} style="position:relative;">
          {#if orgChart.length}
            <OrgChartNode key={orgChartKey} node={orgChart[0]} level={0} assignments={assignments} handleOrgDrop={handleOrgDrop} gameOver={gameOver} registerNodeRef={registerNodeRef} nodeKey={orgChart[0].key} showResults={showResults} colorByType={true} />
          {/if}
          <svg class="org-lines" width="100%" height="100%" style="position:absolute; top:0; left:0; pointer-events:none; z-index:0;">
            {#each svgLines as line}
              {#if line.type === 'elbow'}
                <path d={line.d} fill="none" stroke="#2563eb" stroke-width="3" />
              {/if}
            {/each}
          </svg>
        </div>
        <div class="flex flex-col items-center mt-6">
          <div class="flex flex-row gap-4 mb-4">
            <button on:click={runSimulation} class="bg-indigo-600 text-white font-bold px-6 py-2 rounded-lg shadow hover:bg-indigo-700 transition" disabled={!isOrgChartFilled()}>Run</button>
            <button on:click={resetGame} class="bg-gray-200 text-gray-800 font-bold px-6 py-2 rounded-lg shadow hover:bg-gray-300 transition">Reset</button>
          </div>
          {#if showResults}
            <div class="bg-white border border-gray-300 rounded-xl p-6 shadow text-center w-full max-w-md">
              <div class="text-lg font-bold mb-2">Yearly Profit: <span class="text-green-700">{formatMoney(yearlyProfit)}</span></div>
              <div class="text-lg font-bold">Breakeven Time: <span class="text-blue-700">{breakevenDays === Infinity ? 'Never' :
                (breakevenDays >= 365
                  ? `${Math.floor(breakevenDays / 365)} year${Math.floor(breakevenDays / 365) === 1 ? '' : 's'}, ${breakevenDays % 365} day${breakevenDays % 365 === 1 ? '' : 's'}`
                  : `${breakevenDays} day${breakevenDays === 1 ? '' : 's'}`)
              }</span></div>
              {#if corruptedEmployees.length > 0}
                <div class="mt-4 text-red-700 text-base font-semibold">Corrupted Employees:</div>
                <ul class="mt-1 mb-2 text-red-600 text-sm">
                  {#each corruptedEmployees as emp}
                    <li>{emp.name} ({emp.type}, {emp.key})</li>
                  {/each}
                </ul>
                <div class="text-xs text-gray-500">Corrupted non-c-suite employees generate no revenue. If any c-suite is corrupted, all revenue is zero.</div>
              {/if}
            </div>
          {/if}
          {#if showResults && profitDistribution.length > 0}
            <div class="mt-8">
              <div class="font-semibold mb-2">Profit Probability Distribution (Simulated)</div>
              <svg width="1200" height="280" viewBox="0 0 1200 280" style="max-width: 100%;">
                <!-- Y-axis grid lines and labels -->
                {#each [0, 0.25, 0.5, 0.75, 1] as yTick}
                  <line x1="60" y1={240 - yTick * 200} x2="1180" y2={240 - yTick * 200} stroke="#e5e7eb" stroke-width="1" />
                  <text x="52" y={244 - yTick * 200} font-size="10" text-anchor="end" fill="#6b7280">{(yTick * 100).toFixed(0)}%</text>
                {/each}
                <!-- X-axis label -->
                <text x="630" y="275" font-size="12" text-anchor="middle" fill="#374151">Profit ($)</text>
                <!-- Y-axis label -->
                <text x="20" y="140" font-size="12" text-anchor="middle" fill="#374151" transform="rotate(-90 20,140)">Probability</text>
                <!-- Line for all humans (blue, smooth) -->
                <path
                  fill="none"
                  stroke="#2563eb"
                  stroke-width="2"
                  d={catmullRomPath(profitDistributionAllHumans.map((d, i) => [60 + i * (1100 / profitDistributionAllHumans.length) + (1100 / profitDistributionAllHumans.length) / 2, 240 - d.probability * 200]))}
                />
                <!-- Line for all AI (green, smooth) -->
                <path
                  fill="none"
                  stroke="#16a34a"
                  stroke-width="2"
                  d={catmullRomPath(profitDistributionAllAI.map((d, i) => [60 + i * (1100 / profitDistributionAllAI.length) + (1100 / profitDistributionAllAI.length) / 2, 240 - d.probability * 200]))}
                />
                <!-- Main line (red, smooth) -->
                <path
                  fill="none"
                  stroke="#dc2626"
                  stroke-width="3"
                  d={catmullRomPath(profitDistribution.map((d, i) => [60 + i * (1100 / profitDistribution.length) + (1100 / profitDistribution.length) / 2, 240 - d.probability * 200]))}
                />
                <!-- Circles at each data point for main line (removed) -->
                {#each profitDistribution as d, i (d.profit)}
                  <text
                    x={60 + i * (1100 / profitDistribution.length) + (1100 / profitDistribution.length) / 2}
                    y={255}
                    font-size="10"
                    text-anchor="middle"
                    fill="#2563eb"
                  >{formatCompact(d.profit)}</text>
                {/each}
                <!-- X-axis -->
                <line x1="60" y1="240" x2="1180" y2="240" stroke="#888" stroke-width="2" />
                <!-- Y-axis -->
                <line x1="60" y1="40" x2="60" y2="240" stroke="#888" stroke-width="2" />
                <!-- Legend -->
                <rect x="1000" y="50" width="18" height="4" fill="#2563eb" />
                <text x="1025" y="56" font-size="12" fill="#2563eb">All Humans</text>
                <rect x="1000" y="70" width="18" height="4" fill="#16a34a" />
                <text x="1025" y="76" font-size="12" fill="#16a34a">All AI</text>
                <rect x="1000" y="90" width="18" height="4" fill="#dc2626" />
                <text x="1025" y="96" font-size="12" fill="#dc2626">Current Mix</text>
              </svg>
              {#if profitDistribution.length === 1}
                <div class="text-xs text-gray-500 mt-1">All simulations resulted in the same profit.</div>
              {:else}
                <div class="text-xs text-gray-500 mt-1">Simulated 1000 runs with random corruption. X-axis: profit, Y-axis: probability.</div>
              {/if}
            </div>
          {/if}
        </div>
      </div>
      <!-- Menu -->
      <div class="w-full md:w-1/5 max-w-[160px] flex flex-col gap-8 shrink-0 ml-4 md:ml-8">
        <!-- Humans -->
        <div class="bg-blue-50 rounded-xl p-4 shadow-md mb-4">
          <h3 class="font-bold text-lg mb-3 text-blue-700">Humans</h3>
          <button
            on:click={addHuman}
            class="text-base font-semibold bg-blue-500 text-white px-4 py-2 rounded-lg mb-4 shadow hover:bg-blue-600 transition disabled:opacity-50"
            disabled={humans.length >= 3 || gameOver}
          >
            Executive Search (${formatMoney(HUMAN_CREATION_COST)})
          </button>
          <div class="space-y-3">
            {#each humans as h}
              <div
                class="cursor-pointer px-3 py-2 bg-blue-200 rounded-lg shadow flex flex-col items-center hover:bg-blue-300 transition"
                draggable={!gameOver}
                on:dragstart={(e) => dragStart(e, h)}
                on:dragend={(e) => dragEnd(e, "human")}
              >
                <div class="text-base font-bold">{h.name}</div>
                <div class="text-xs text-blue-900 mt-1">Productivity: {Array(h.productivity).fill('★').join('')}{Array(5-h.productivity).fill('☆').join('')}</div>
              </div>
            {/each}
          </div>
        </div>
        <!-- AIs -->
        <div class="bg-green-50 rounded-xl p-4 shadow-md">
          <h3 class="font-bold text-lg mb-3 text-green-700">AIs</h3>
          <button
            on:click={addAI}
            class="text-base font-semibold bg-green-500 text-white px-4 py-2 rounded-lg mb-4 shadow hover:bg-green-600 transition disabled:opacity-50"
            disabled={aiIndex >= AI_NAMES.length || gameOver || ais.length >= 3}
          >
            Find AI Contractor (${formatMoney(AI_CREATION_COST)})
          </button>
          <div class="space-y-3">
            {#each ais as a}
              <div
                class="cursor-pointer px-3 py-2 bg-green-200 rounded-lg shadow flex flex-col items-center hover:bg-green-300 transition"
                draggable={!gameOver}
                on:dragstart={(e) => dragStart(e, a)}
                on:dragend={(e) => dragEnd(e, "ai")}
              >
                <div class="text-base font-bold">{a.name}</div>
                <div class="text-xs text-green-900 mt-1">Compute Costs: $120,000</div>
                <div class="text-xs text-green-900 mt-1">Productivity: ★★★★★</div>
              </div>
            {/each}
          </div>
        </div>
      </div>
    </div>
  {/if}
</DemoStage>

<style>
  .org-chart-root {
    display: flex;
    flex-direction: column;
    align-items: center;
    position: relative;
    margin-bottom: 2rem;
    margin-top: 2.5rem; /* Add vertical space above org chart */
    max-width: 700px;
    margin-left: auto;
    margin-right: auto;
    padding-right: 2.5rem; /* Add right padding to avoid sidebar overlap */
  }
  .compact-org-chart {
    max-width: 700px;
    margin-left: auto;
    margin-right: auto;
    padding-right: 2.5rem;
  }
  /* Reduce org box size globally for compactness */
  .org-box {
    width: 140px;
    height: 44px;
    font-size: 0.98rem;
    margin-bottom: 0.2rem;
  }
  .org-reports-row {
    gap: 1.2rem;
  }
  .org-reports-vertical {
    gap: 0.7rem;
  }
  .org-box-container {
    margin-bottom: 0.7rem;
  }
  .org-box-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    margin-bottom: 1.5rem;
    position: relative;
  }
  .org-ceo {
    margin-bottom: 2.5rem;
  }
  .org-box {
    width: 180px;
    height: 60px;
    background: #fff;
    border: 2px solid #d1d5db;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    font-size: 1.1rem;
    font-weight: 600;
    margin-bottom: 0.5rem;
    position: relative;
    transition: border 0.2s;
  }
  .org-droppable {
    border: 2px dashed #60a5fa;
    background: #f0f9ff;
  }
  .org-label {
    font-size: 1rem;
    font-weight: 700;
    color: #374151;
  }
  .org-worker {
    font-size: 0.95rem;
    color: #2563eb;
    margin-top: 0.2rem;
  }
  .org-worker-type {
    color: #6b7280;
    font-size: 0.85em;
  }
  .org-reports {
    display: flex;
    flex-direction: row;
    gap: 1.5rem;
    margin-top: 1.2rem;
  }
</style>

