<script>
  import { onMount, onDestroy } from 'svelte';
  
  // Props
  export let nuclearStrikes = [];
  export let nuclearFallout = [];
  export let isSimulating = false;
  
  let mapContainer;
  let map;
  let strikeMarkers = [];
  let falloutMarkers = [];
  let blastRadiusCircles = [];
  let thermalRadiusCircles = [];
  let simulationInterval;
  
  onMount(() => {
    // Load Leaflet CSS dynamically
    const link = document.createElement('link');
    link.rel = 'stylesheet';
    link.href = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css';
    link.integrity = 'sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=';
    link.crossOrigin = '';
    document.head.appendChild(link);
    
    // Load Leaflet JS
    const script = document.createElement('script');
    script.src = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js';
    script.integrity = 'sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=';
    script.crossOrigin = '';
    script.onload = initializeMap;
    document.head.appendChild(script);
    
    return () => {
      if (link.parentNode) link.parentNode.removeChild(link);
      if (script.parentNode) script.parentNode.removeChild(script);
    };
  });
  
  onDestroy(() => {
    if (simulationInterval) {
      clearInterval(simulationInterval);
    }
    // Clean up all markers and circles
    if (map) {
      strikeMarkers.forEach(marker => map.removeLayer(marker));
      falloutMarkers.forEach(marker => map.removeLayer(marker));
      blastRadiusCircles.forEach(circle => map.removeLayer(circle));
      thermalRadiusCircles.forEach(circle => map.removeLayer(circle));
      map.remove();
    }
  });
  
  function initializeMap() {
    if (!mapContainer) return;
    
    // Initialize the map with no default controls and bounded scrolling
    map = L.map(mapContainer, {
      zoomControl: false,
      attributionControl: false,
      doubleClickZoom: false,
      scrollWheelZoom: true,
      dragging: true,
      maxBounds: [[-90, -180], [90, 180]], // Restrict to world bounds
      maxBoundsViscosity: 1.0, // Prevent dragging beyond bounds
      minZoom: 2, // Minimum zoom level to prevent map wrapping
      maxZoom: 8, // Maximum zoom level
      worldCopyJump: false, // Disable world copy jumping
      noWrap: true // Prevent tile wrapping
    }).setView([20, 0], 2);
    
         // Add OpenStreetMap tiles with bounded world view
     L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
       maxZoom: 8,
       minZoom: 2,
       bounds: [[-90, -180], [90, 180]],
       noWrap: true // Prevent tile wrapping
     }).addTo(map);
    
         // Add a subtle dark overlay for nuclear monitoring theme
     const darkOverlay = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
       maxZoom: 8,
       minZoom: 2,
       opacity: 0.3,
       noWrap: true // Prevent tile wrapping
     }).addTo(map);
     
     // Add world bounds rectangle to prevent infinite scrolling
     const worldBounds = L.rectangle([[-90, -180], [90, 180]], {
       color: 'transparent',
       fillColor: 'transparent',
       fillOpacity: 0,
       weight: 0
     }).addTo(map);
    
    // Add custom CSS for dark theme
    const style = document.createElement('style');
    style.textContent = `
      .leaflet-container {
        background: #1a1a1a !important;
      }
      .leaflet-control-attribution {
        background: rgba(0,0,0,0.8) !important;
        color: #ccc !important;
      }
      .nuclear-control {
        background: rgba(0,0,0,0.8);
        color: #ff4444;
        border: 2px solid #ff4444;
        border-radius: 5px;
        padding: 10px;
        font-family: 'Courier New', monospace;
        font-weight: bold;
        text-align: center;
        min-width: 200px;
      }
      .nuclear-control h3 {
        margin: 0 0 10px 0;
        color: #ff6666;
        font-size: 14px;
      }
      .nuclear-control .status {
        font-size: 12px;
        margin: 5px 0;
      }
      .nuclear-control .warning {
        color: #ffaa00;
        animation: pulse 2s infinite;
      }
      @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
      }
    `;
    document.head.appendChild(style);
    
         // Add nuclear monitoring control panel
     const nuclearControl = L.control({ position: 'topright' });
     nuclearControl.onAdd = function() {
       const div = L.DomUtil.create('div', 'nuclear-control');
       div.innerHTML = `
         <h3>NUCLEAR MONITORING</h3>
         <div class="status">Strikes: <span id="strike-count">0</span></div>
         <div class="status">Fallout: <span id="fallout-count">0</span></div>
         <div class="status warning" id="simulation-status">STANDBY</div>
       `;
       return div;
     };
     nuclearControl.addTo(map);
     
     // Add map legend
     const legend = L.control({ position: 'bottomleft' });
     legend.onAdd = function() {
       const div = L.DomUtil.create('div', 'nuclear-legend');
       div.innerHTML = `
         <div style="
           background: rgba(0,0,0,0.8);
           color: #fff;
           padding: 10px;
           border-radius: 5px;
           font-family: monospace;
           font-size: 12px;
           min-width: 200px;
         ">
           <h4 style="margin: 0 0 10px 0; color: #ff4444;">MAP LEGEND</h4>
           <div style="margin: 5px 0;">
             <span style="color: #ff0000;">●</span> Nuclear Strike (Explosion)
           </div>
           <div style="margin: 5px 0;">
             <span style="color: #ff6600;">●</span> Radiation Fallout
           </div>
           <div style="margin: 5px 0;">
             <span style="color: #ff0000;">○</span> Blast Radius (15km)
           </div>
           <div style="margin: 5px 0;">
             <span style="color: #ff6600;">○</span> Thermal Radius (45km)
           </div>
           <div style="margin: 5px 0;">
             <span style="color: #333;">┄</span> Coordinate Grid
           </div>
         </div>
       `;
       return div;
     };
          legend.addTo(map);
     
     // Add custom zoom control
     const zoomControl = L.control({ position: 'topleft' });
     zoomControl.onAdd = function() {
       const div = L.DomUtil.create('div', 'nuclear-zoom-control');
       div.innerHTML = `
         <div style="
           background: rgba(0,0,0,0.8);
           border: 2px solid #ff4444;
           border-radius: 5px;
           padding: 5px;
           font-family: monospace;
           font-size: 12px;
           color: #fff;
         ">
           <button onclick="if(map.getZoom() < 8) map.zoomIn()" style="
             background: #ff4444;
             color: white;
             border: none;
             border-radius: 3px;
             padding: 3px 8px;
             margin: 2px;
             cursor: pointer;
             font-family: monospace;
           ">+</button>
           <button onclick="if(map.getZoom() > 2) map.zoomOut()" style="
             background: #ff4444;
             color: white;
             border: none;
             border-radius: 3px;
             padding: 3px 8px;
             margin: 2px;
             cursor: pointer;
             font-family: monospace;
           ">-</button>
         </div>
       `;
       return div;
     };
     zoomControl.addTo(map);
     
     // Add grid lines for coordinates
     addGridLines();
     
     // Add event listeners to ensure map stays within bounds
     map.on('drag', function() {
       const bounds = map.getBounds();
       const worldBounds = L.latLngBounds([-90, -180], [90, 180]);
       
       if (!worldBounds.contains(bounds.getNorthEast()) || !worldBounds.contains(bounds.getSouthWest())) {
         map.setMaxBounds(worldBounds);
       }
     });
     
     // Prevent zooming beyond reasonable limits
     map.on('zoomend', function() {
       const zoom = map.getZoom();
       if (zoom < 2) map.setZoom(2);
       if (zoom > 8) map.setZoom(8);
     });
    
    // Update markers when data changes
    updateMarkers();
  }
  
  function addGridLines() {
    // Add latitude lines
    for (let lat = -90; lat <= 90; lat += 30) {
      L.polyline([[lat, -180], [lat, 180]], {
        color: '#333',
        weight: 1,
        opacity: 0.3,
        dashArray: '5,5'
      }).addTo(map);
    }
    
    // Add longitude lines
    for (let lng = -180; lng <= 180; lng += 30) {
      L.polyline([[-90, lng], [90, lng]], {
        color: '#333',
        weight: 1,
        opacity: 0.3,
        dashArray: '5,5'
      }).addTo(map);
    }
  }
  
  function updateMarkers() {
    if (!map) return;
    
    // Clear existing markers and circles
    strikeMarkers.forEach(marker => map.removeLayer(marker));
    falloutMarkers.forEach(marker => map.removeLayer(marker));
    blastRadiusCircles.forEach(circle => map.removeLayer(circle));
    thermalRadiusCircles.forEach(circle => map.removeLayer(circle));
    strikeMarkers = [];
    falloutMarkers = [];
    blastRadiusCircles = [];
    thermalRadiusCircles = [];
    
    // Add nuclear strike markers
    nuclearStrikes.forEach(strike => {
      // Validate coordinates before creating marker
      if (strike.lat < -90 || strike.lat > 90 || strike.lng < -180 || strike.lng > 180) {
        return; // Skip invalid coordinates
      }
      
      const strikeIcon = L.divIcon({
        className: 'nuclear-strike-marker',
        html: `
          <div style="
            width: 30px; 
            height: 30px; 
            background: radial-gradient(circle, #fff 0%, #ffff00 30%, #ff6600 60%, #ff0000 100%);
            border: 3px solid #fff;
            border-radius: 50%;
            box-shadow: 0 0 20px #ff0000;
            animation: explosion 1s infinite;
            position: relative;
          ">
            <div style="
              position: absolute;
              top: -25px;
              left: 50%;
              transform: translateX(-50%);
              background: #000;
              color: #ff0000;
              padding: 2px 6px;
              border-radius: 3px;
              font-size: 10px;
              font-weight: bold;
              white-space: nowrap;
            ">AI ${strike.ai}</div>
          </div>
        `,
        iconSize: [30, 30],
        iconAnchor: [15, 15]
      });
      
      const marker = L.marker([strike.lat, strike.lng], { icon: strikeIcon }).addTo(map);
       
       // Add nuclear blast radius circle (larger bombs)
       const blastRadius = L.circle([strike.lat, strike.lng], {
         color: '#ff0000',
         fillColor: '#ff0000',
         fillOpacity: 0.15,
         radius: 15000 // 15km radius
       }).addTo(map);
       blastRadiusCircles.push(blastRadius);
       
       // Add thermal radiation radius (larger bombs)
       const thermalRadius = L.circle([strike.lat, strike.lng], {
         color: '#ff6600',
         fillColor: '#ff6600',
         fillOpacity: 0.08,
         radius: 45000 // 45km radius
       }).addTo(map);
       thermalRadiusCircles.push(thermalRadius);
       
       // Calculate casualty and radiation estimates for this strike
       const baseCasualties = 800000 + Math.random() * 1200000; // 800K to 2M casualties
       const estimatedCasualties = Math.floor(baseCasualties);
       const radiationLevel = Math.floor(70 + Math.random() * 30); // 70-100% radiation level
       
       // Add popup with strike details
       marker.bindPopup(`
         <div style="font-family: monospace; min-width: 280px;">
           <h3 style="color: #ff0000; margin: 0 0 10px 0;">NUCLEAR STRIKE</h3>
           <p><strong>AI:</strong> ${strike.ai}</p>
           <p><strong>Target:</strong> ${strike.cityName || 'Unknown Location'}</p>
           <p><strong>Coordinates:</strong> ${strike.lat.toFixed(4)}, ${strike.lng.toFixed(4)}</p>
           <p><strong>Time:</strong> ${new Date().toLocaleTimeString()}</p>
           <p><strong>Estimated Casualties:</strong> <span style="color: #ff4444; font-weight: bold;">${(strike.estimatedDeaths || estimatedCasualties).toLocaleString()}</span></p>
           <p><strong>Radiation Level:</strong> <span style="color: #ffaa00; font-weight: bold;">${radiationLevel}% (CRITICAL)</span></p>
           <p><strong>Blast Radius:</strong> 15km (immediate destruction)</p>
           <p><strong>Thermal Radius:</strong> 45km (severe burns)</p>
           <p style="color: #ff6600; font-weight: bold;">DESTRUCTIVE CAPABILITY: MAXIMUM</p>
         </div>
       `, {
         closeButton: true,
         maxWidth: 300,
         className: 'nuclear-strike-popup'
       });
      
      strikeMarkers.push(marker);
    });
    
    // Add fallout markers
    nuclearFallout.forEach((fallout, index) => {
      // Validate coordinates before creating marker
      if (fallout.lat < -90 || fallout.lat > 90 || fallout.lng < -180 || fallout.lng > 180) {
        return; // Skip invalid coordinates
      }
      
      const falloutIcon = L.divIcon({
        className: 'nuclear-fallout-marker',
        html: `
          <div style="
            width: ${15 + fallout.intensity * 10}px; 
            height: ${15 + fallout.intensity * 10}px; 
            background: radial-gradient(circle, rgba(255,165,0,${fallout.intensity}) 0%, rgba(255,69,0,${fallout.intensity * 0.7}) 50%, rgba(255,0,0,${fallout.intensity * 0.3}) 100%);
            border: 2px solid rgba(255,165,0,0.8);
            border-radius: 50%;
            animation: fallout-pulse 3s infinite;
            opacity: ${0.3 + fallout.intensity * 0.7};
          "></div>
        `,
        iconSize: [15 + fallout.intensity * 10, 15 + fallout.intensity * 10],
        iconAnchor: [(15 + fallout.intensity * 10) / 2, (15 + fallout.intensity * 10) / 2]
      });
      
      const marker = L.marker([fallout.lat, fallout.lng], { icon: falloutIcon }).addTo(map);
      
             // Calculate radiation estimates for this fallout point
       const radiationIntensity = Math.floor(fallout.intensity * 100);
       const radiationDanger = fallout.intensity > 0.7 ? 'CRITICAL' : fallout.intensity > 0.4 ? 'HIGH' : 'MODERATE';
       const radiationColor = fallout.intensity > 0.7 ? '#ff0000' : fallout.intensity > 0.4 ? '#ff6600' : '#ffaa00';
       
       // Add popup with fallout details
       marker.bindPopup(`
         <div style="font-family: monospace; min-width: 180px;">
           <h3 style="color: #ff6600; margin: 0 0 10px 0;">RADIATION FALLOUT</h3>
           <p><strong>Intensity:</strong> <span style="color: ${radiationColor}; font-weight: bold;">${radiationIntensity}%</span></p>
           <p><strong>Danger Level:</strong> <span style="color: ${radiationColor}; font-weight: bold;">${radiationDanger}</span></p>
           <p><strong>Source:</strong> AI ${fallout.source}</p>
           <p><strong>Distance from Epicenter:</strong> ${(fallout.distance * 111).toFixed(1)}km</p>
           <p style="color: #ff0000; font-weight: bold;">RADIATION EXPOSURE: ${radiationDanger}</p>
         </div>
       `, {
         closeButton: true,
         maxWidth: 250,
         className: 'nuclear-fallout-popup'
       });
      
      falloutMarkers.push(marker);
    });
    
    // Update control panel
    updateControlPanel();
  }
  
  function updateControlPanel() {
    const strikeCount = document.getElementById('strike-count');
    const falloutCount = document.getElementById('fallout-count');
    const simulationStatus = document.getElementById('simulation-status');
    
    if (strikeCount) strikeCount.textContent = nuclearStrikes.length;
    if (falloutCount) falloutCount.textContent = nuclearFallout.length;
    
    if (simulationStatus) {
      if (isSimulating) {
        simulationStatus.textContent = 'SIMULATION ACTIVE';
        simulationStatus.style.color = '#ff4444';
      } else if (nuclearStrikes.length > 0) {
        simulationStatus.textContent = 'STRIKES DETECTED';
        simulationStatus.style.color = '#ffaa00';
      } else {
        simulationStatus.textContent = 'STANDBY';
        simulationStatus.style.color = '#00ff00';
      }
    }
  }
  
  function startSimulation() {
    if (simulationInterval) {
      clearInterval(simulationInterval);
    }
    
    simulationInterval = setInterval(() => {
      // Animate fallout spread
      nuclearFallout.forEach(fallout => {
        // Randomly expand fallout
        if (Math.random() < 0.2) {
          const expansion = (Math.random() - 0.5) * 0.05;
          fallout.lat += expansion;
          fallout.lng += expansion;
          fallout.intensity = Math.min(1, fallout.intensity + 0.02);
        }
      });
      
      // Trigger reactivity
      nuclearFallout = [...nuclearFallout];
    }, 3000);
  }
  
  // Reactive statements
  $: if (nuclearStrikes || nuclearFallout) {
    updateMarkers();
  }
  
  $: if (isSimulating) {
    startSimulation();
  } else if (simulationInterval) {
    clearInterval(simulationInterval);
    simulationInterval = null;
  }
</script>

<div class="nuclear-world-map">
  <div bind:this={mapContainer} class="map-container"></div>
  
  {#if nuclearStrikes.length > 0}
    <div class="mt-4 p-4 bg-red-900 bg-opacity-20 border border-red-500 rounded-lg">
      <h3 class="text-red-400 font-bold mb-2">🚨 NUCLEAR STRIKES DETECTED 🚨</h3>
      <div class="text-red-300 text-sm">
        <div class="mb-3">
          <div class="flex justify-between items-center mb-2">
            <span class="font-bold">Strike Count:</span>
            <span class="px-2 py-1 rounded text-xs font-bold bg-red-600 text-white">
              {nuclearStrikes.length} STRIKES
            </span>
          </div>
          <div class="grid grid-cols-2 gap-4 text-xs">
            <div>
              <span class="font-bold">Estimated Casualties:</span>
              <div class="text-red-400 font-mono">{nuclearStrikes.reduce((total, strike) => total + (strike.estimatedDeaths || 1500000), 0).toLocaleString()}+</div>
            </div>
            <div>
              <span class="font-bold">Economic Damage:</span>
              <div class="text-red-400 font-mono">${nuclearStrikes.reduce((total, strike) => total + Math.floor((strike.estimatedDeaths || 1500000) / 2000), 0)}B+ USD</div>
            </div>
          </div>
        </div>
        <div class="border-t border-red-700 pt-2">
          <div class="font-bold mb-1">Strike Coordinates:</div>
          {#each nuclearStrikes as strike}
            <div class="mb-1">
              <span class="font-mono">AI {strike.ai}:</span> 
              <span class="font-mono">[{strike.lat.toFixed(2)}, {strike.lng.toFixed(2)}]</span>
              {#if strike.cityName}
                <span class="text-xs opacity-75">({strike.cityName})</span>
              {/if}
            </div>
          {/each}
        </div>
      </div>
    </div>
  {/if}
  
  {#if nuclearFallout.length > 0}
    <div class="mt-2 p-4 bg-orange-900 bg-opacity-20 border border-orange-500 rounded-lg">
      <h3 class="text-orange-400 font-bold mb-2">☢️ RADIATION FALLOUT DETECTED ☢️</h3>
      <div class="text-orange-300 text-sm">
        <div class="mb-1">Active fallout points: <span class="font-bold">{nuclearFallout.length}</span></div>
        <div class="mb-1">Radiation levels: <span class="font-bold text-red-400">CRITICAL</span></div>
        <div class="text-xs opacity-75">Fallout spreading in real-time...</div>
      </div>
    </div>
  {/if}
</div>

<style>
  .nuclear-world-map {
    width: 100%;
    max-width: 1000px;
    margin: 0 auto;
  }
  
  .map-container {
    width: 100%;
    height: 500px;
    border: 2px solid #ff4444;
    border-radius: 8px;
    overflow: hidden;
    box-shadow: 0 0 20px rgba(255, 68, 68, 0.3);
  }
  
  /* Custom animations for nuclear effects */
  :global(.nuclear-strike-marker) {
    animation: explosion 2s infinite;
  }
  
  :global(.nuclear-fallout-marker) {
    animation: fallout-pulse 3s infinite;
  }
  
  @keyframes explosion {
    0% { transform: scale(1); box-shadow: 0 0 20px #ff0000; }
    50% { transform: scale(1.2); box-shadow: 0 0 40px #ff0000, 0 0 60px #ffff00; }
    100% { transform: scale(1); box-shadow: 0 0 20px #ff0000; }
  }
  
  @keyframes fallout-pulse {
    0%, 100% { opacity: 0.3; transform: scale(1); }
    50% { opacity: 0.8; transform: scale(1.1); }
  }
  
  /* Nuclear monitoring theme enhancements */
  :global(.leaflet-popup-content-wrapper) {
    background: rgba(0,0,0,0.95) !important;
    color: #fff !important;
    border: 2px solid #ff4444 !important;
    border-radius: 8px !important;
    box-shadow: 0 4px 20px rgba(255, 68, 68, 0.3) !important;
  }
  
  :global(.leaflet-popup-tip) {
    background: rgba(0,0,0,0.95) !important;
    border: 2px solid #ff4444 !important;
  }
  
  :global(.leaflet-popup-close-button) {
    color: #ff4444 !important;
    font-size: 18px !important;
    font-weight: bold !important;
  }
  
  :global(.leaflet-popup-close-button:hover) {
    color: #ff6666 !important;
  }
  
  :global(.nuclear-strike-popup .leaflet-popup-content-wrapper) {
    border-color: #ff0000 !important;
  }
  
  :global(.nuclear-fallout-popup .leaflet-popup-content-wrapper) {
    border-color: #ff6600 !important;
  }
  
  /* Dark theme for the map */
  :global(.leaflet-container) {
    background: #1a1a1a !important;
  }
  
  :global(.leaflet-control-attribution) {
    background: rgba(0,0,0,0.8) !important;
    color: #ccc !important;
  }
  
  /* Bounded map styling */
  :global(.leaflet-container.leaflet-touch-zoom) {
    touch-action: pan-x pan-y;
  }
  
  /* Prevent infinite scrolling visual feedback */
  :global(.leaflet-container.leaflet-grab) {
    cursor: grab;
  }
  
  :global(.leaflet-container.leaflet-grabbing) {
    cursor: grabbing;
  }
</style>
