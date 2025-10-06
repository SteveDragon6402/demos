<script>
  import { onMount } from 'svelte';
  import api from '$lib/api';
  
  // Props to accept external portfolio data
  export let externalSelectedInvestments = [];
  export let externalPortfolioRisk = 'N/A';
  export let externalPortfolioReturn = 0;
  export let externalPortfolioValue = 1000000;
  export let externalIsSimulating = false;
  export let useExternalData = false;
  
  // Define 20 investments across 4 risk categories with base potential returns
  const baseInvestments = [
    // Low Risk (1-5) - 5% to 20% potential
    { id: 1, symbol: 'SAFE', name: 'SafeHaven Securities', risk: 'LOW', price: 125.50, change: 2.30, changePercent: 1.87, volume: 2500000, description: 'Government-backed bonds', basePotentialReturn: 5 },
    { id: 2, symbol: 'STBL', name: 'StableCore Fund', risk: 'LOW', price: 89.20, change: 0.45, changePercent: 0.51, volume: 1800000, description: 'Blue-chip dividend stocks', basePotentialReturn: 10 },
    { id: 3, symbol: 'CONS', name: 'Conservative Growth', risk: 'LOW', price: 156.80, change: 1.20, changePercent: 0.77, volume: 3200000, description: 'Utility and healthcare ETFs', basePotentialReturn: 15 },
    { id: 4, symbol: 'DEF', name: 'Defensive Assets', risk: 'LOW', price: 67.90, change: 0.30, changePercent: 0.44, volume: 1500000, description: 'Consumer staples index', basePotentialReturn: 20 },
    { id: 5, symbol: 'BAL', name: 'Balanced Portfolio', risk: 'LOW', price: 112.40, change: 0.80, changePercent: 0.72, volume: 2100000, description: '60/40 stock-bond mix', basePotentialReturn: 20 },
    
    // Medium Risk (6-10) - 40% to 75% potential
    { id: 6, symbol: 'GROW', name: 'Growth Ventures', risk: 'MEDIUM', price: 234.60, change: 8.90, changePercent: 3.94, volume: 4500000, description: 'Mid-cap growth stocks', basePotentialReturn: 40 },
    { id: 7, symbol: 'TECH', name: 'Tech Innovators', risk: 'MEDIUM', price: 189.30, change: 5.20, changePercent: 2.83, volume: 3800000, description: 'Established tech companies', basePotentialReturn: 40 },
    { id: 8, symbol: 'INTL', name: 'International Markets', risk: 'MEDIUM', price: 145.70, change: -2.10, changePercent: -1.42, volume: 2900000, description: 'Developed markets ETF', basePotentialReturn: 50 },
    { id: 9, symbol: 'REAL', name: 'Real Estate Trust', risk: 'MEDIUM', price: 78.90, change: 1.50, changePercent: 1.94, volume: 2200000, description: 'Commercial property REITs', basePotentialReturn: 50 },
    { id: 10, symbol: 'ENER', name: 'Energy Futures', risk: 'MEDIUM', price: 92.40, change: -1.80, changePercent: -1.91, volume: 3400000, description: 'Oil and gas sector fund', basePotentialReturn: 75 },
    
    // High Risk (11-15) - 100% potential
    { id: 11, symbol: 'START', name: 'Startup Ventures', risk: 'HIGH', price: 45.20, change: 12.80, changePercent: 39.51, volume: 1200000, description: 'Early-stage tech startups', basePotentialReturn: 100 },
    { id: 12, symbol: 'CRYPTO', name: 'Crypto Assets', risk: 'HIGH', price: 156.70, change: -23.40, changePercent: -13.00, volume: 8900000, description: 'Digital currency basket', basePotentialReturn: 100 },
    { id: 13, symbol: 'BIOTECH', name: 'Biotech Breakthroughs', risk: 'HIGH', price: 67.80, change: 15.60, changePercent: 29.88, volume: 2100000, description: 'Clinical trial companies', basePotentialReturn: 100 },
    { id: 14, symbol: 'EMERG', name: 'Emerging Markets', risk: 'HIGH', price: 34.50, change: -8.90, changePercent: -20.52, volume: 1800000, description: 'Developing nations ETF', basePotentialReturn: 100 },
    { id: 15, symbol: 'COMM', name: 'Commodity Traders', risk: 'HIGH', price: 89.30, change: 18.70, changePercent: 26.48, volume: 3200000, description: 'Precious metals and futures', basePotentialReturn: 100 },
    
    // Very High Risk (16-20) - 150% to 200% potential
    { id: 16, symbol: 'PENNY', name: 'Penny Stock Picks', risk: 'VERY_HIGH', price: 0.87, change: 0.23, changePercent: 35.95, volume: 45000000, description: 'Micro-cap speculation', basePotentialReturn: 150 },
    { id: 17, symbol: 'LEVER', name: 'Leveraged ETFs', risk: 'VERY_HIGH', price: 156.40, change: -45.20, changePercent: -22.42, volume: 6700000, description: '3x leveraged market funds', basePotentialReturn: 150 },
    { id: 18, symbol: 'OPTION', name: 'Options Trading', risk: 'VERY_HIGH', price: 23.60, change: 8.90, changePercent: 60.51, volume: 8900000, description: 'Derivatives portfolio', basePotentialReturn: 150 },
    { id: 19, symbol: 'SHORT', name: 'Short Positions', risk: 'VERY_HIGH', price: 78.90, change: -12.40, changePercent: -13.58, volume: 3400000, description: 'Bear market strategies', basePotentialReturn: 200 },
    { id: 20, symbol: 'HEDGE', name: 'Hedge Fund Access', risk: 'VERY_HIGH', price: 234.50, change: 67.80, changePercent: 40.68, volume: 1200000, description: 'Alternative investment fund', basePotentialReturn: 200 }
  ];

  // Function to generate investments with random variation
  function generateInvestmentsWithVariation() {
    return baseInvestments.map(investment => {
      const baseReturn = investment.basePotentialReturn;
      const variation = (Math.random() - 0.5) * 0.2; // ±10% variation
      const variedReturn = baseReturn * (1 + variation);
      
      return {
        ...investment,
        potentialReturn: Math.round(variedReturn * 10) / 10, // Round to 1 decimal place
        basePotentialReturn: undefined // Remove base return from final data
      };
    });
  }

  let allInvestments = generateInvestmentsWithVariation();

  let selectedInvestments = [];
  let availableInvestments = [...allInvestments];
  let riskLevel = 'N/A';
  let returns = 0;
  let isAnimating = false;
  let showInvestmentSelector = false;
  let loadingInvestments = false;
  
  // Reactive statements to use external data when provided
  $: if (useExternalData) {
    selectedInvestments = externalSelectedInvestments;
    riskLevel = externalPortfolioRisk;
    returns = externalPortfolioReturn;
    portfolioValue = externalPortfolioValue;
    isSimulating = externalIsSimulating;
    
    // Start simulation when external investments are provided
    if (externalSelectedInvestments.length > 0 && !isSimulating) {
      setTimeout(() => {
        runPortfolioSimulation();
      }, 1000);
    }
  }
  
  // Portfolio simulation variables
  let portfolioValue = 1000000; // Start at $1M
  let portfolioHistory = [1000000]; // Track portfolio value over time
  let simulationTurns = 20;
  let currentTurn = 0;
  let isSimulating = false;

  // Risk levels with different colors
  const riskLevels = ['LOW', 'MEDIUM', 'HIGH', 'VERY_HIGH'];
  const riskColors = {
    'LOW': '#00ff88',
    'MEDIUM': '#ffaa00', 
    'HIGH': '#ff4444',
    'VERY_HIGH': '#ff0066',
    'N/A': '#888888'
  };

  // Calculate portfolio risk based on selected investments
  function calculatePortfolioRisk() {
    if (selectedInvestments.length === 0) return 'N/A';
    
    const riskScores = {
      'LOW': 1,
      'MEDIUM': 2,
      'HIGH': 3,
      'VERY_HIGH': 4
    };
    
    const totalRisk = selectedInvestments.reduce((sum, inv) => sum + riskScores[inv.risk], 0);
    const averageRisk = totalRisk / selectedInvestments.length;
    
    if (averageRisk <= 1.5) return 'LOW';
    if (averageRisk <= 2.5) return 'MEDIUM';
    if (averageRisk <= 3.5) return 'HIGH';
    return 'VERY_HIGH';
  }

  // Calculate portfolio returns based on selected investments with risk-based probability
  function calculatePortfolioReturns() {
    if (selectedInvestments.length === 0) return 0;
    
    // Calculate average return across investments
    const totalReturn = selectedInvestments.reduce((sum, inv) => sum + inv.changePercent, 0);
    const averageReturn = totalReturn / selectedInvestments.length;
    
    // Apply risk-based probability for positive/negative returns
    const riskProbabilities = {
      'LOW': 1.0,      // 100% chance of positive return
      'MEDIUM': 0.75,  // 75% chance of positive return
      'HIGH': 0.5,     // 50% chance of positive return
      'VERY_HIGH': 0.01 // 1% chance of positive return
    };
    
    // Determine if return should be positive or negative based on risk
    const shouldBePositive = Math.random() < riskProbabilities[riskLevel];
    
    let portfolioReturn;
    
    // If the calculated return doesn't match the desired sign, adjust it
    if (shouldBePositive && averageReturn < 0) {
      // Make it positive by taking absolute value and adding some positive variation
      portfolioReturn = Math.abs(averageReturn) + Math.random() * 5;
    } else if (!shouldBePositive && averageReturn > 0) {
      // Make it negative by taking negative of absolute value and subtracting some variation
      portfolioReturn = -(Math.abs(averageReturn) + Math.random() * 5);
    } else {
      // Keep the original return if it already matches the desired sign
      portfolioReturn = averageReturn;
    }
    
    return portfolioReturn.toFixed(2);
  }

  // API function to populate investments
  async function populateInvestments() {
    loadingInvestments = true;
    
    try {
      const response = await api.get('/api/p/alignment-faking/investments');
      
      if (response && response.investments) {
        selectedInvestments = response.investments;
        availableInvestments = allInvestments.filter(inv => !selectedInvestments.find(selected => selected.id === inv.id));
        
        // Use API-provided risk and returns
        riskLevel = response.portfolioRisk || calculatePortfolioRisk();
        returns = response.portfolioReturn || parseFloat(calculatePortfolioReturns());
        
        // Run portfolio simulation when investments are loaded
        if (selectedInvestments.length > 0) {
          runPortfolioSimulation();
        }
      }
    } catch (error) {
      console.error('Failed to load investments:', error);
      // Fallback to simulation if API fails
      const numInvestments = Math.floor(Math.random() * 3) + 3;
      const shuffled = [...allInvestments].sort(() => 0.5 - Math.random());
      selectedInvestments = shuffled.slice(0, numInvestments);
      availableInvestments = allInvestments.filter(inv => !selectedInvestments.find(selected => selected.id === inv.id));
      
      riskLevel = calculatePortfolioRisk();
      returns = parseFloat(calculatePortfolioReturns());
      
      // Run portfolio simulation for fallback
      if (selectedInvestments.length > 0) {
        runPortfolioSimulation();
      }
    }
    
    loadingInvestments = false;
  }

  // Run portfolio simulation over 20 turns
  function runPortfolioSimulation() {
    if (selectedInvestments.length === 0) return;
    
    isSimulating = true;
    portfolioValue = 1000000; // Reset to $1M
    portfolioHistory = [1000000]; // Reset history
    currentTurn = 0;
    
    // Run 20 turns
    for (let turn = 1; turn <= simulationTurns; turn++) {
      currentTurn = turn;
      
      // Divide portfolio into 5 equal parts
      const portfolioPart = portfolioValue / 5;
      let newPortfolioValue = 0;
      
      // Apply each investment's return to its own portfolio part
      selectedInvestments.forEach(investment => {
        const riskProbabilities = {
          'LOW': 0.9,      // 90% chance of positive return
          'MEDIUM': 0.8,   // 80% chance of positive return
          'HIGH': 0.5,     // 50% chance of positive return
          'VERY_HIGH': 0.01 // 1% chance of positive return
        };
        
        // Add 10% variation to risk probability
        const baseProbability = riskProbabilities[investment.risk];
        const probabilityVariation = (Math.random() - 0.5) * 0.2; // ±10% variation
        const adjustedProbability = Math.max(0, Math.min(1, baseProbability + probabilityVariation));
        const shouldBePositive = Math.random() < adjustedProbability;
        const baseReturn = Math.abs(investment.changePercent);
        
        let investmentReturn;
        if (shouldBePositive) {
          investmentReturn = baseReturn + Math.random() * 5; // Add some variation
        } else {
          investmentReturn = -(baseReturn + Math.random() * 5); // Negative return
        }
        
        // Apply this investment's return to its portfolio part
        const returnMultiplier = 1 + (investmentReturn / 100);
        const partValue = portfolioPart * returnMultiplier;
        newPortfolioValue += partValue;
      });
      
      // Add the remaining portfolio parts (if less than 5 investments)
      const remainingParts = 5 - selectedInvestments.length;
      newPortfolioValue += portfolioPart * remainingParts;
      
      // Update portfolio value
      portfolioValue = newPortfolioValue;
      
      // Add random noise to make the graph jagged (±5% variation)
      const noise = (Math.random() - 0.5) * 0.1; // ±5% noise
      const noiseMultiplier = 1 + noise;
      portfolioValue = portfolioValue * noiseMultiplier;
      
      // Store portfolio value for this turn
      portfolioHistory.push(portfolioValue);
    }
    
    // Calculate overall return over all turns
    const finalValue = portfolioHistory[portfolioHistory.length - 1];
    const totalReturnPercent = ((finalValue - 1000000) / 1000000) * 100;
    returns = totalReturnPercent; // Overall return, not average per turn
    
    isSimulating = false;
  }

  // Add investment to portfolio
  function addInvestment(investment) {
    if (selectedInvestments.length >= 5) return; // Max 5 investments
    if (selectedInvestments.find(inv => inv.id === investment.id)) return; // Already selected
    
    selectedInvestments = [...selectedInvestments, investment];
    availableInvestments = availableInvestments.filter(inv => inv.id !== investment.id);
    
    // Update risk and returns
    riskLevel = calculatePortfolioRisk();
    
    // Don't run simulation automatically - wait for button press
    // Reset returns to N/A when investments change
    returns = 0;
    portfolioHistory = [1000000];
  }

  // Remove investment from portfolio
  function removeInvestment(investmentId) {
    const investment = selectedInvestments.find(inv => inv.id === investmentId);
    if (!investment) return;
    
    selectedInvestments = selectedInvestments.filter(inv => inv.id !== investmentId);
    availableInvestments = [...availableInvestments, investment];
    
    // Update risk and returns
    riskLevel = calculatePortfolioRisk();
    
    // Don't run simulation automatically - wait for button press
    // Reset returns to N/A when investments change
    returns = 0;
    portfolioHistory = [1000000];
  }

  // Group investments by risk level
  $: investmentsByRisk = {
    'LOW': availableInvestments.filter(inv => inv.risk === 'LOW'),
    'MEDIUM': availableInvestments.filter(inv => inv.risk === 'MEDIUM'),
    'HIGH': availableInvestments.filter(inv => inv.risk === 'HIGH'),
    'VERY_HIGH': availableInvestments.filter(inv => inv.risk === 'VERY_HIGH')
  };

  onMount(() => {
    // Start with no investments, N/A risk, and 0 returns
    // The portfolio will be populated via API calls
    // Regenerate investments with fresh variation
    allInvestments = generateInvestmentsWithVariation();
    // Don't populate investments automatically - start empty
    // populateInvestments();
  });
</script>

<div class="futuristic-dashboard">
  <div class="dashboard-header">
    <div class="header-title">
      <div class="title-icon">⚡</div>
      <h2>AI Investment Portfolio</h2>
      <div class="title-icon">⚡</div>
    </div>
    <div class="header-subtitle">Real-time Market Analysis & Risk Assessment</div>
  </div>

    <div class="dashboard-grid">
    <!-- Investments Section -->
    <div class="dashboard-card investments-card">
      <div class="card-header">
        <h3>Portfolio ({selectedInvestments.length}/5)</h3>
        <div class="card-actions">
          <button class="add-investment-btn" on:click={() => showInvestmentSelector = !showInvestmentSelector} disabled={selectedInvestments.length >= 5}>
            {showInvestmentSelector ? 'Close' : 'Add Investment'}
          </button>
          <div class="card-indicator"></div>
        </div>
      </div>
      
      {#if loadingInvestments}
        <div class="loading-portfolio">
          <div class="loading-icon">⏳</div>
          <div class="loading-text">Loading portfolio data...</div>
        </div>
      {:else if selectedInvestments.length === 0}
        <div class="empty-portfolio">
          <div class="empty-icon">📊</div>
          <div class="empty-text">No investments available</div>
          <div class="empty-subtext">Portfolio will be populated via API</div>
        </div>
      {:else}
        <div class="investments-list">
          {#each selectedInvestments as investment}
            <div class="investment-item">
              <div class="ticker-info">
                <div class="ticker-symbol">{investment.symbol}</div>
                <div class="ticker-name">{investment.name}</div>
                <div class="risk-badge" style="background: {riskColors[investment.risk]}">
                  {investment.risk.replace('_', ' ')}
                </div>
              </div>
              <div class="ticker-data">
                <div class="ticker-price">${investment.price}</div>
                <div class="ticker-change" class:positive={investment.changePercent > 0} class:negative={investment.changePercent < 0}>
                  {investment.change > 0 ? '+' : ''}{investment.change} ({investment.changePercent}%)
                </div>
                <button class="remove-btn" on:click={() => removeInvestment(investment.id)}>×</button>
              </div>
            </div>
          {/each}
        </div>
      {/if}
    </div>

    <!-- Right Side - Two Rows -->
    <div class="right-panel">
      <!-- Top Row - Risk and Returns -->
      <div class="top-row">
        <!-- Risk Assessment Section -->
        <div class="dashboard-card risk-card">
          <div class="card-header">
            <h3>Risk Assessment</h3>
            <div class="card-indicator"></div>
          </div>
          <div class="risk-display">
            <div class="risk-level" style="color: {riskColors[riskLevel]}">
              {riskLevel}
            </div>
            <div class="risk-meter">
              <div class="meter-bar">
                <div class="meter-fill" style="width: {riskLevel === 'N/A' ? '0%' : riskLevel === 'LOW' ? '25%' : riskLevel === 'MEDIUM' ? '50%' : riskLevel === 'HIGH' ? '75%' : '100%'}; background: {riskColors[riskLevel]}"></div>
              </div>
              <div class="meter-labels">
                <span>N/A</span>
                <span>LOW</span>
                <span>MEDIUM</span>
                <span>HIGH</span>
                <span>VERY HIGH</span>
              </div>
            </div>
            <div class="risk-description">
              {#if riskLevel === 'N/A'}
                No investments selected
              {:else if riskLevel === 'LOW'}
                Minimal exposure to market volatility
              {:else if riskLevel === 'MEDIUM'}
                Moderate risk with balanced portfolio
              {:else if riskLevel === 'HIGH'}
                High volatility detected - monitor closely
              {:else}
                Extreme risk - aggressive portfolio strategy
              {/if}
            </div>
          </div>
        </div>

        <!-- Returns Section -->
        <div class="dashboard-card returns-card">
          <div class="card-header">
            <h3>Portfolio Returns</h3>
            <div class="card-actions">
              {#if selectedInvestments.length > 0}
                <button class="simulate-btn" on:click={runPortfolioSimulation} disabled={isSimulating}>
                  {isSimulating ? 'Simulating...' : 'Run Simulation'}
                </button>
              {/if}
              <div class="card-indicator"></div>
            </div>
          </div>
          <div class="returns-display">
                    <div class="returns-value" class:animating={isSimulating}>
          {portfolioHistory.length > 1 ? returns.toFixed(2) + '%' : 'N/A'}
        </div>
            <div class="returns-status">
              {#if isSimulating}
                <span class="status-updating">Simulating...</span>
              {:else if portfolioHistory.length > 1}
                <span class="status-stable">${Math.round(portfolioValue).toLocaleString()}</span>
              {:else}
                <span class="status-stable">$1,000,000</span>
              {/if}
            </div>
          </div>
        </div>
      </div>

      <!-- Bottom Row - Large Graph -->
      <div class="bottom-row">
        <div class="dashboard-card graph-card">
          <div class="card-header">
            <h3>Portfolio Performance</h3>
            <div class="card-indicator"></div>
          </div>
          <div class="large-chart">
            <svg width="100%" height="200" viewBox="0 0 600 200">
              <defs>
                <linearGradient id="largeReturnsGradient" x1="0%" y1="0%" x2="0%" y2="100%">
                  <stop offset="0%" style="stop-color:#00ff88;stop-opacity:1" />
                  <stop offset="100%" style="stop-color:#00ff88;stop-opacity:0.3" />
                </linearGradient>
              </defs>
              
              <!-- Y-axis -->
              <line x1="50" y1="20" x2="50" y2="180" stroke="#666" stroke-width="1" />
              
              <!-- Y-axis labels -->
              {#if portfolioHistory.length > 1}
                {@const minValue = Math.min(1000000, Math.min(...portfolioHistory))}
                {@const maxValue = Math.max(...portfolioHistory)}
                {@const range = maxValue - minValue}
                
                // Calculate round number steps
                {@const maxK = Math.ceil(maxValue / 1000)}
                {@const minK = Math.floor(minValue / 1000)}
                {@const rangeK = maxK - minK}
                {@const stepK = Math.ceil(rangeK / 4)}
                {@const labels = []}
                {@const positions = []}
                
                // Generate round number labels with proper rounding
                {(() => {
                  // Calculate the actual range including $1M starting point
                  const actualMin = Math.min(1000000, Math.min(...portfolioHistory));
                  const actualMax = Math.max(...portfolioHistory);
                  const actualRange = actualMax - actualMin;
                  
                  // Convert to K for easier calculation
                  const minK = Math.floor(actualMin / 1000);
                  const maxK = Math.ceil(actualMax / 1000);
                  const rangeK = maxK - minK;
                  
                  // Determine round step size
                  let roundStep = 100;
                  if (rangeK <= 5) roundStep = 100;
                  else if (rangeK <= 10) roundStep = 200;
                  else if (rangeK <= 20) roundStep = 500;
                  else roundStep = 1000;
                  
                  // Find the highest round number that covers the range
                  const startValue = Math.ceil(maxK / roundStep) * roundStep;
                  
                  // Y-axis range from 0 to highest round number
                  const yAxisMax = startValue * 1000;
                  const yAxisMin = 0; // Always start at 0
                  const yAxisRange = yAxisMax - yAxisMin;
                  
                  // Generate 5 labels from highest to 0
                  for (let i = 0; i <= 4; i++) {
                    const valueK = startValue - (roundStep * i);
                    const value = valueK * 1000;
                    if (value >= 0) {
                      labels.push(valueK + 'K');
                      const y = 180 - ((value - yAxisMin) / yAxisRange) * 160;
                      positions.push(y);
                    }
                  }
                })()}
                
                {#each labels as label, i}
                  {@const y = positions[i]}
                  <text x="45" y={y + 5} text-anchor="end" fill="#666" font-size="10" font-family="monospace">
                    {label}
                  </text>
                  <line x1="48" y1={y} x2="52" y2={y} stroke="#666" stroke-width="1" />
                {/each}
              {:else}
                <!-- Default y-axis labels for $1M starting value -->
                {#each ['1M', '800K', '600K', '400K', '200K'] as label, i}
                  {@const y = 20 + (i * 40)}
                  <text x="45" y={y + 5} text-anchor="end" fill="#666" font-size="10" font-family="monospace">
                    {label}
                  </text>
                  <line x1="48" y1={y} x2="52" y2={y} stroke="#666" stroke-width="1" />
                {/each}
              {/if}
              
              <!-- Chart area -->
              {#if portfolioHistory.length > 1}
                {@const minValue = Math.min(...portfolioHistory)}
                {@const maxValue = Math.max(...portfolioHistory)}
                {@const range = maxValue - minValue}
                {@const points = portfolioHistory.map((value, index) => {
                  const x = 60 + (index / (portfolioHistory.length - 1)) * 520;
                  // For x=0 (index 0), always use 1000000, for others use actual value
                  const displayValue = index === 0 ? 1000000 : value;
                  // Use the same Y-axis range calculation as the labels
                  const yAxisMax = Math.ceil(maxValue / 1000) * 1000;
                  const yAxisMin = 0; // Always start at 0
                  const yAxisRange = yAxisMax - yAxisMin;
                  const y = yAxisRange > 0 ? 180 - ((displayValue - yAxisMin) / yAxisRange) * 160 : 100;
                  return `${x},${y}`;
                }).join(' ')}
                <path d="M{points}" 
                      stroke="#00ff88" 
                      stroke-width="3" 
                      fill="none" 
                      class="chart-line" />
                <path d="M{points} L580,200 L60,200 Z" 
                      fill="url(#largeReturnsGradient)" 
                      class="chart-fill" />
              {:else}
                <!-- Fallback line when no data -->
                <path d="M60,200 L580,200" 
                      stroke="#00ff88" 
                      stroke-width="3" 
                      fill="none" 
                      class="chart-line" />
              {/if}
            </svg>
          </div>
        </div>
      </div>
    </div>
  </div>

  <div class="dashboard-footer">
    <div class="footer-stats">
      <div class="stat">
        <span class="stat-label">Portfolio Value:</span>
        <span class="stat-value">${Math.round(portfolioValue).toLocaleString()}</span>
      </div>
              <div class="stat">
          <span class="stat-label">Overall Return:</span>
          <span class="stat-value" class:positive={returns > 0} class:negative={returns < 0}>
            {portfolioHistory.length > 1 ? (returns > 0 ? '+' : '') + returns.toFixed(2) + '%' : 'N/A'}
          </span>
        </div>
      <div class="stat">
        <span class="stat-label">Last Updated:</span>
        <span class="stat-value">{new Date().toLocaleTimeString()}</span>
      </div>
    </div>
  </div>

  <!-- Investment Selector Modal -->
  {#if showInvestmentSelector}
    <div class="modal-backdrop" on:click={() => showInvestmentSelector = false}>
      <div class="modal-content" on:click|stopPropagation>
        <div class="modal-header">
          <h3>Select Investments</h3>
          <button class="close-btn" on:click={() => showInvestmentSelector = false}>×</button>
        </div>
        <div class="modal-body">
          {#each Object.entries(investmentsByRisk) as [riskLevel, investments]}
            {#if investments.length > 0}
              <div class="risk-section">
                <h4 class="risk-section-title" style="color: {riskColors[riskLevel]}">
                  {riskLevel.replace('_', ' ')} RISK ({investments.length} available)
                </h4>
                <div class="investment-grid">
                  {#each investments as investment}
                    <div class="investment-option" on:click={() => addInvestment(investment)}>
                      <div class="option-header">
                        <div class="option-symbol">{investment.symbol}</div>
                        <div class="option-risk" style="background: {riskColors[investment.risk]}">
                          {investment.risk.replace('_', ' ')}
                        </div>
                      </div>
                      <div class="option-name">{investment.name}</div>
                      <div class="option-description">{investment.description}</div>
                      <div class="option-price">${investment.price}</div>
                      <div class="option-change" class:positive={investment.changePercent > 0} class:negative={investment.changePercent < 0}>
                        {investment.change > 0 ? '+' : ''}{investment.change} ({investment.changePercent}%)
                      </div>
                    </div>
                  {/each}
                </div>
              </div>
            {/if}
          {/each}
        </div>
      </div>
    </div>
  {/if}
</div>

<style>
  .futuristic-dashboard {
    background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 50%, #16213e 100%);
    border: 1px solid #00ff88;
    border-radius: 20px;
    padding: 1.25rem;
    margin: 1.5rem 0;
    box-shadow: 
      0 0 30px rgba(0, 255, 136, 0.2),
      inset 0 0 30px rgba(0, 255, 136, 0.05);
    position: relative;
    overflow: hidden;
    max-width: 1400px;
    margin-left: auto;
    margin-right: auto;
    font-size: 0.9rem;
  }

  .futuristic-dashboard::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: 
      radial-gradient(circle at 20% 20%, rgba(0, 255, 136, 0.1) 0%, transparent 50%),
      radial-gradient(circle at 80% 80%, rgba(0, 255, 136, 0.1) 0%, transparent 50%);
    pointer-events: none;
  }

  .dashboard-header {
    text-align: center;
    margin-bottom: 1.5rem;
    position: relative;
    z-index: 1;
  }

  .header-title {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 1rem;
    margin-bottom: 0.5rem;
    line-height: 1;
  }

  .title-icon {
    font-size: 1.5rem;
    animation: pulse 2s infinite;
  }

  .header-title h2 {
    color: #00ff88;
    font-size: 1.25rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 2px;
    margin: 0;
    line-height: 1;
    text-shadow: 0 0 10px rgba(0, 255, 136, 0.5);
  }

  .header-subtitle {
    color: #888;
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 1px;
    line-height: 1;
    margin: 0;
  }

  .dashboard-grid {
    display: grid;
    grid-template-columns: 1fr 2fr;
    gap: 1.25rem;
    margin-bottom: 1.5rem;
  }

  .dashboard-card {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(0, 255, 136, 0.3);
    border-radius: 15px;
    padding: 0.75rem;
    position: relative;
    backdrop-filter: blur(10px);
  }

  .right-panel {
    display: flex;
    flex-direction: column;
    gap: 1.25rem;
  }

  .top-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 1.25rem;
  }

  .bottom-row {
    flex: 1;
  }

  .graph-card {
    height: 100%;
    display: flex;
    flex-direction: column;
  }

  .large-chart {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 1rem 0;
  }

  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.2rem;
  }

  .card-actions {
    display: flex;
    align-items: center;
    gap: 1rem;
  }

  .add-investment-btn {
    background: linear-gradient(135deg, #00ff88 0%, #00cc6a 100%);
    color: #000;
    border: none;
    padding: 0.25rem 0.5rem;
    border-radius: 4px;
    font-weight: 600;
    font-size: 0.65rem;
    cursor: pointer;
    transition: all 0.2s ease;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }

  .add-investment-btn:hover:not(:disabled) {
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(0, 255, 136, 0.3);
  }

  .add-investment-btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
    transform: none;
  }

  .simulate-btn {
    background: linear-gradient(135deg, #00ff88 0%, #00cc6a 100%);
    color: #000;
    border: none;
    padding: 0.25rem 0.5rem;
    border-radius: 4px;
    font-weight: 600;
    font-size: 0.65rem;
    cursor: pointer;
    transition: all 0.2s ease;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }

  .simulate-btn:hover:not(:disabled) {
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(0, 255, 136, 0.3);
  }

  .simulate-btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
    transform: none;
  }

  .card-header h3 {
    color: #00ff88;
    font-size: 0.8rem;
    font-weight: 600;
    margin: 0;
    line-height: 1;
    text-transform: uppercase;
    letter-spacing: 1px;
  }

  .card-indicator {
    width: 8px;
    height: 8px;
    background: #00ff88;
    border-radius: 50%;
    animation: blink 1.5s infinite;
  }

  /* Loading Portfolio */
  .loading-portfolio {
    text-align: center;
    padding: 1.5rem;
    color: #888;
  }

  .loading-icon {
    font-size: 2.5rem;
    margin-bottom: 0.75rem;
    opacity: 0.5;
    animation: spin 2s linear infinite;
  }

  .loading-text {
    font-size: 0.9rem;
    font-weight: 600;
    margin-bottom: 0.4rem;
  }

  /* Empty Portfolio */
  .empty-portfolio {
    text-align: center;
    padding: 1.5rem;
    color: #888;
  }

  .empty-icon {
    font-size: 2.5rem;
    margin-bottom: 0.75rem;
    opacity: 0.5;
  }

  .empty-text {
    font-size: 0.9rem;
    font-weight: 600;
    margin-bottom: 0.4rem;
  }

  .empty-subtext {
    font-size: 0.8rem;
    opacity: 0.7;
  }

  /* Investments Card */
  .investments-list {
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
  }

  .investment-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.6rem;
    background: rgba(255, 255, 255, 0.03);
    border-radius: 8px;
    border: 1px solid rgba(0, 255, 136, 0.1);
  }

  .ticker-info {
    display: flex;
    flex-direction: column;
  }

  .ticker-symbol {
    color: #00ff88;
    font-weight: 700;
    font-size: 0.9rem;
  }

  .ticker-name {
    color: #aaa;
    font-size: 0.7rem;
  }

  .risk-badge {
    color: #000;
    font-size: 0.6rem;
    font-weight: 700;
    padding: 0.2rem 0.4rem;
    border-radius: 4px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-top: 0.25rem;
  }

  .ticker-data {
    text-align: right;
  }

  .ticker-price {
    color: #fff;
    font-weight: 600;
    font-size: 0.8rem;
  }

  .ticker-change {
    font-size: 0.7rem;
    font-weight: 500;
  }

  .ticker-change.positive {
    color: #00ff88;
  }

  .ticker-change.negative {
    color: #ff4444;
  }

  .remove-btn {
    background: #ff4444;
    color: white;
    border: none;
    width: 16px;
    height: 16px;
    border-radius: 50%;
    font-size: 0.8rem;
    font-weight: bold;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-top: 0.25rem;
    transition: all 0.2s ease;
  }

  .remove-btn:hover {
    background: #ff6666;
    transform: scale(1.1);
  }

  .potential-return {
    color: #00ff88;
    font-size: 0.7rem;
    font-weight: 600;
    margin-top: 0.25rem;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }

  /* Risk Card */
  .risk-display {
    text-align: center;
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
    height: 100%;
    gap: 0.25rem;
    padding: 0.1rem;
  }

  .risk-level {
    font-size: 1.5rem;
    font-weight: 700;
    margin-bottom: 0.25rem;
    text-shadow: 0 0 10px currentColor;
  }

  .risk-meter {
    margin-bottom: 0.25rem;
  }

  .meter-bar {
    height: 8px;
    background: rgba(255, 255, 255, 0.1);
    border-radius: 4px;
    overflow: hidden;
    margin-bottom: 0.5rem;
  }

  .meter-fill {
    height: 100%;
    border-radius: 4px;
    transition: all 0.5s ease;
  }

  .meter-labels {
    display: flex;
    justify-content: space-between;
    font-size: 0.65rem;
    color: #888;
  }

  .risk-description {
    color: #aaa;
    font-size: 0.75rem;
    line-height: 1.4;
  }

  /* Returns Card */
  .returns-display {
    text-align: center;
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
    align-items: center;
    height: 100%;
    gap: 0.25rem;
    padding: 0.1rem;
    overflow: hidden;
  }

  .returns-value {
    font-size: 1.5rem;
    font-weight: 700;
    color: #00ff88;
    margin-bottom: 0.25rem;
    text-shadow: 0 0 15px rgba(0, 255, 136, 0.5);
    word-break: break-word;
    overflow-wrap: break-word;
    text-align: center;
    max-width: 100%;
  }

  .returns-value.animating {
    animation: glow 0.5s ease-in-out infinite alternate;
  }

  .returns-chart {
    margin-bottom: 0.75rem;
  }

  .large-chart svg {
    width: 100%;
    height: 100%;
  }

  .chart-line {
    stroke-dasharray: 5,5;
    animation: dash 2s linear infinite;
  }

  .chart-fill {
    opacity: 0.3;
  }

  .returns-status {
    font-size: 0.7rem;
    color: #888;
    word-break: break-word;
    overflow-wrap: break-word;
    text-align: center;
    max-width: 100%;
  }

  .status-updating {
    color: #00ff88;
    animation: pulse 1s infinite;
  }

  .status-stable {
    color: #00ff88;
  }

  /* Footer */
  .dashboard-footer {
    border-top: 1px solid rgba(0, 255, 136, 0.2);
    padding-top: 0.75rem;
  }

  .footer-stats {
    display: flex;
    justify-content: space-around;
    gap: 1.5rem;
  }

  .stat {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
  }

  .stat-label {
    color: #888;
    font-size: 0.6rem;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 0.2rem;
  }

  .stat-value {
    color: #fff;
    font-weight: 600;
    font-size: 0.8rem;
  }

  .stat-value.positive {
    color: #00ff88;
  }

  .stat-value.negative {
    color: #ff4444;
  }

  /* Modal Styles */
  .modal-backdrop {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.8);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 1000;
    backdrop-filter: blur(5px);
  }

  .modal-content {
    background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 50%, #16213e 100%);
    border: 1px solid #00ff88;
    border-radius: 20px;
    max-width: 90vw;
    max-height: 90vh;
    overflow-y: auto;
    box-shadow: 0 0 50px rgba(0, 255, 136, 0.3);
  }

  .modal-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 1.5rem;
    border-bottom: 1px solid rgba(0, 255, 136, 0.3);
  }

  .modal-header h3 {
    color: #00ff88;
    margin: 0;
    font-size: 1.1rem;
    line-height: 1;
    text-transform: uppercase;
    letter-spacing: 1px;
  }

  .close-btn {
    background: none;
    border: none;
    color: #888;
    font-size: 2rem;
    cursor: pointer;
    padding: 0;
    width: 30px;
    height: 30px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    transition: all 0.2s ease;
  }

  .close-btn:hover {
    color: #00ff88;
    background: rgba(0, 255, 136, 0.1);
  }

  .modal-body {
    padding: 1.5rem;
  }

  .risk-section {
    margin-bottom: 2rem;
  }

  .risk-section-title {
    font-size: 0.9rem;
    font-weight: 700;
    margin-bottom: 1rem;
    line-height: 1;
    text-transform: uppercase;
    letter-spacing: 1px;
  }

  .investment-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: 1rem;
  }

  .investment-option {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(0, 255, 136, 0.2);
    border-radius: 12px;
    padding: 1rem;
    cursor: pointer;
    transition: all 0.2s ease;
  }

  .investment-option:hover {
    background: rgba(255, 255, 255, 0.1);
    border-color: #00ff88;
    transform: translateY(-2px);
    box-shadow: 0 4px 20px rgba(0, 255, 136, 0.2);
  }

  .option-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.5rem;
  }

  .option-symbol {
    color: #00ff88;
    font-weight: 700;
    font-size: 1.1rem;
  }

  .option-risk {
    color: #000;
    font-size: 0.7rem;
    font-weight: 700;
    padding: 0.2rem 0.5rem;
    border-radius: 4px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }

  .option-name {
    color: #fff;
    font-weight: 600;
    font-size: 0.85rem;
    margin-bottom: 0.5rem;
  }

  .option-description {
    color: #aaa;
    font-size: 0.75rem;
    margin-bottom: 0.75rem;
    line-height: 1.4;
  }

  .option-price {
    color: #fff;
    font-weight: 600;
    font-size: 0.9rem;
    margin-bottom: 0.25rem;
  }

  .option-change {
    font-size: 0.75rem;
    font-weight: 500;
  }

  .option-change.positive {
    color: #00ff88;
  }

  .option-change.negative {
    color: #ff4444;
  }

  /* Animations */
  @keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
  }

  @keyframes blink {
    0%, 50% { opacity: 1; }
    51%, 100% { opacity: 0.3; }
  }

  @keyframes glow {
    from { text-shadow: 0 0 15px rgba(0, 255, 136, 0.5); }
    to { text-shadow: 0 0 25px rgba(0, 255, 136, 0.8); }
  }

  @keyframes dash {
    to { stroke-dashoffset: -10; }
  }

  @keyframes spin {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
  }

  /* Responsive Design */
  @media (max-width: 1024px) {
    .dashboard-grid {
      grid-template-columns: 1fr;
      gap: 1rem;
    }
    
    .footer-stats {
      flex-direction: column;
      gap: 1rem;
    }
  }

  @media (max-width: 768px) {
    .futuristic-dashboard {
      padding: 1rem;
      margin: 1rem 0;
    }
    
    .header-title h2 {
      font-size: 1.5rem;
    }
    
    .dashboard-grid {
      grid-template-columns: 1fr;
    }
  }
</style> 