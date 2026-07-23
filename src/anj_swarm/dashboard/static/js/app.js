// D3 Graph Setup
const container = document.getElementById('d3-graph-container');
const width = container.clientWidth || 800;
const height = container.clientHeight || 350;

const svg = d3.select("#d3-graph-container")
    .append("svg")
    .attr("width", "100%")
    .attr("height", "100%")
    .attr("viewBox", `0 0 ${width} ${height}`);

// Graph State
const nodes = [];
const links = [];

const simulation = d3.forceSimulation(nodes)
    .force("charge", d3.forceManyBody().strength(-500))
    .force("center", d3.forceCenter(width / 2, height / 2))
    .force("link", d3.forceLink(links).id(d => d.id).distance(150))
    .force("collide", d3.forceCollide().radius(50));

let link = svg.append("g").attr("class", "links").selectAll(".link");
let node = svg.append("g").attr("class", "nodes").selectAll(".node");

function updateGraph(event) {
    if (!event.agent_id) return;
    
    // Add node if not exists
    let existingNode = nodes.find(n => n.id === event.agent_id);
    if (!existingNode) {
        existingNode = {
            id: event.agent_id,
            role: event.agent_role || "agent",
            color: event.agent_role === "planner" ? "#3b82f6" : "#10b981"
        };
        nodes.push(existingNode);
        
        // Simple linear linking for now based on arrival
        if (nodes.length > 1) {
            links.push({
                source: nodes[nodes.length - 2].id,
                target: existingNode.id
            });
        }
    }
    
    // Update D3 Data
    node = node.data(nodes, d => d.id);
    node.exit().remove();
    const nodeEnter = node.enter().append("g")
        .attr("class", "node")
        .call(d3.drag()
            .on("start", dragstarted)
            .on("drag", dragged)
            .on("end", dragended));
            
    nodeEnter.append("circle")
        .attr("r", 25)
        .attr("fill", d => d.color);
        
    nodeEnter.append("text")
        .attr("dy", 45)
        .attr("dx", -25)
        .text(d => d.id);
        
    node = nodeEnter.merge(node);
    
    link = link.data(links, d => d.source.id + "-" + d.target.id);
    link.exit().remove();
    const linkEnter = link.enter().append("line").attr("class", "link");
    link = linkEnter.merge(link);
    
    simulation.nodes(nodes);
    simulation.force("link").links(links);
    simulation.alpha(1).restart();
    
    // Animate active node
    node.select("circle")
        .transition()
        .duration(300)
        .attr("stroke", d => d.id === event.agent_id ? "#fff" : "rgba(255,255,255,0.08)")
        .attr("stroke-width", d => d.id === event.agent_id ? "4px" : "2px");
}

simulation.on("tick", () => {
    link
        .attr("x1", d => d.source.x)
        .attr("y1", d => d.source.y)
        .attr("x2", d => d.target.x)
        .attr("y2", d => d.target.y);
        
    node
        .attr("transform", d => `translate(${d.x},${d.y})`);
});

// Drag functions
function dragstarted(event, d) {
  if (!event.active) simulation.alphaTarget(0.3).restart();
  d.fx = d.x;
  d.fy = d.y;
}
function dragged(event, d) {
  d.fx = event.x;
  d.fy = event.y;
}
function dragended(event, d) {
  if (!event.active) simulation.alphaTarget(0);
  d.fx = null;
  d.fy = null;
}

// Formatting helper for log content
function formatLogContent(data) {
    let contentHtml = '';
    let rawText = '';
    
    if (data.data && data.data.review) {
        rawText = String(data.data.review);
    } else if (data.data && data.data.code) {
        rawText = String(data.data.code);
        // Automatically wrap in markdown backticks if the model didn't provide them
        if (!rawText.includes("```")) {
            rawText = "```python\n" + rawText + "\n```";
        }
    } else if (data.data && data.data.plan) {
        rawText = Array.isArray(data.data.plan) ? data.data.plan.join('\n') : String(data.data.plan);
    } else if (data.data) {
        // Fallback for raw JSON events (like agent_start)
        return `<pre style="font-family: monospace; white-space: pre-wrap; font-size: 0.8rem; color: #888;">${JSON.stringify(data.data)}</pre>`;
    }
    
    if (rawText) {
        // DeepSeek-R1 sometimes omits the starting <think> tag because it's a special token, 
        // but it always outputs the closing </think> tag. We split on it to perfectly separate the thoughts.
        if (rawText.includes("</think>")) {
            let parts = rawText.split("</think>");
            let thoughts = parts[0].replace("<think>", "").trim();
            let output = parts.slice(1).join("</think>").trim();
            
            rawText = `<div class="think-block"><div class="think-header">&lt;thinking&gt;</div>\n\n${thoughts}\n</div>\n\n${output}`;
        }
        
        // Parse the markdown using marked.js
        let parsedHtml = marked.parse(rawText);
        contentHtml = `<div class="markdown-body">${parsedHtml}</div>`;
    }
    
    return contentHtml;
}

// WebSocket Connection
const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
const ws = new WebSocket(`${protocol}//${window.location.host}/ws`);
let eventCount = 0;

ws.onmessage = function(event) {
    const data = JSON.parse(event.data);
    
    // Update Stats
    eventCount++;
    document.getElementById('events-count').textContent = eventCount;
    document.getElementById('active-agents-count').textContent = nodes.length;
    
    if (data.data && data.data.task) {
        document.getElementById('current-task').textContent = data.data.task;
    }
    
    // Update Graph
    updateGraph(data);
    
    // Append to Terminal
    const stream = document.getElementById('log-stream');
    const entry = document.createElement('div');
    entry.className = 'log-entry';
    
    let contentHtml = formatLogContent(data);
    
    entry.innerHTML = `
        <div>
            <span class="log-time">[${new Date(data.timestamp).toLocaleTimeString()}]</span>
            <span class="log-agent">[${data.agent_id || 'System'}]</span>
            <span class="log-type">${data.event_type}</span>
        </div>
        <div class="log-data">${contentHtml}</div>
    `;
    
    stream.appendChild(entry);
    stream.scrollTop = stream.scrollHeight;
};

ws.onopen = function() {
    console.log("Connected to Swarm Telemetry");
};
ws.onclose = function() {
    console.log("Disconnected from Swarm Telemetry");
};

// Tab Switching Logic
document.addEventListener('DOMContentLoaded', () => {
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');

    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            // Remove active classes
            tabBtns.forEach(b => b.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active-tab'));

            // Add active class to clicked button
            btn.classList.add('active');

            // Show target content
            const targetId = btn.getAttribute('data-target');
            document.getElementById(targetId).classList.add('active-tab');
            
            // Load content dynamically
            if (targetId === 'tab-metrics') {
                fetchMetrics();
            } else if (targetId === 'tab-logs') {
                fetchHistory();
            }
        });
    });
});

async function fetchMetrics() {
    try {
        const res = await fetch('/api/metrics');
        const data = await res.json();
        if (data.gpu_name) {
            document.getElementById('gpu-name').textContent = data.gpu_name;
            document.getElementById('gpu-mem-used').textContent = data.memory_used_mb;
            document.getElementById('gpu-mem-total').textContent = data.memory_total_mb;
            document.getElementById('gpu-util').textContent = data.utilization + '%';
        }
    } catch (e) {
        console.error("Failed to load metrics", e);
    }
}

async function fetchHistory() {
    try {
        const res = await fetch('/api/history');
        const data = await res.json();
        const container = document.getElementById('history-list');
        container.innerHTML = ''; // Clear
        
        if (data.sessions.length === 0) {
            container.innerHTML = '<p style="color: var(--text-muted)">No historical sessions found.</p>';
            return;
        }
        
        data.sessions.forEach(session => {
            const wrapper = document.createElement('div');
            wrapper.className = 'stat-card history-card';
            wrapper.style.display = 'block';
            
            const header = document.createElement('div');
            header.style.display = 'flex';
            header.style.justifyContent = 'space-between';
            header.style.alignItems = 'center';
            header.innerHTML = `
                <div>
                    <div class="stat-label">Session ID: <span style="color: white">${session.session_id}</span></div>
                    <div style="font-size: 0.8rem; color: #555; margin-top: 4px;">${new Date(session.timestamp).toLocaleString()}</div>
                </div>
                <div style="text-align: right;">
                    <div class="stat-value" style="font-size: 1.2rem;">${session.events} Events</div>
                    <div class="stat-label">File: ${session.filename}</div>
                </div>
            `;
            
            const details = document.createElement('div');
            details.className = 'history-details';
            details.innerHTML = '<div style="color: var(--text-muted); text-align: center;">Loading logs...</div>';
            
            wrapper.appendChild(header);
            wrapper.appendChild(details);
            container.appendChild(wrapper);
            
            wrapper.addEventListener('click', async () => {
                const isExpanded = details.classList.toggle('expanded');
                if (isExpanded && !details.hasLoaded) {
                    try {
                        const logRes = await fetch(`/api/history/${session.filename}`);
                        const logData = await logRes.json();
                        if (logData.events) {
                            details.innerHTML = '<div class="terminal-window" style="height: 250px;"></div>';
                            const term = details.querySelector('.terminal-window');
                            
                            logData.events.forEach(evt => {
                                const entry = document.createElement('div');
                                entry.className = 'log-entry';
                                
                                let contentHtml = formatLogContent(evt);
                                
                                entry.innerHTML = `
                                    <div>
                                        <span class="log-time">[${new Date(evt.timestamp).toLocaleTimeString()}]</span>
                                        <span class="log-agent">[${evt.agent_id || 'System'}]</span>
                                        <span class="log-type">${evt.event_type}</span>
                                    </div>
                                    <div class="log-data">${contentHtml}</div>
                                `;
                                term.appendChild(entry);
                            });
                            details.hasLoaded = true;
                        }
                    } catch (e) {
                        details.innerHTML = '<div style="color: red;">Error loading logs</div>';
                    }
                }
            });
        });
    } catch (e) {
        console.error("Failed to load history", e);
    }
}
