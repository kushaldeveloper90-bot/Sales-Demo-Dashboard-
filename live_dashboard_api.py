"""
FastAPI Live Dashboard Backend
Run: uvicorn live_dashboard_api:app --reload
"""

from fastapi import FastAPI, WebSocket
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import asyncio
import json
import numpy as np
from datetime import datetime, timedelta
import uuid

app = FastAPI(title="Live Dashboard API")

# Store active connections
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    async def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
    
    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                print(f"Error broadcasting: {e}")

manager = ConnectionManager()

# Store data
class DataStore:
    def __init__(self):
        self.reset()
    
    def reset(self):
        self.timestamps = []
        self.sales = []
        self.users = []
        self.cpu = []
        self.memory = []
        self.response_time = []
    
    def add_data(self):
        """Add new random data point"""
        self.timestamps.append(datetime.now().isoformat())
        
        # Keep last 100 points
        if len(self.timestamps) > 100:
            self.timestamps.pop(0)
            self.sales.pop(0)
            self.users.pop(0)
            self.cpu.pop(0)
            self.memory.pop(0)
            self.response_time.pop(0)
        
        # Add new data
        last_sales = self.sales[-1] if self.sales else 5000
        self.sales.append(float(last_sales + np.random.randn() * 100))
        self.users.append(int(np.random.randint(100, 1000)))
        self.cpu.append(float(np.random.uniform(20, 90)))
        self.memory.append(float(np.random.uniform(30, 85)))
        self.response_time.append(float(np.random.randint(50, 500)))
    
    def get_metrics(self):
        """Get current metrics"""
        return {
            'total_sales': self.sales[-1] if self.sales else 0,
            'users_online': self.users[-1] if self.users else 0,
            'avg_response_time': np.mean(self.response_time[-10:]) if self.response_time else 0,
            'cpu_usage': self.cpu[-1] if self.cpu else 0,
            'memory_usage': self.memory[-1] if self.memory else 0,
        }
    
    def get_all_data(self):
        """Get all data for charts"""
        return {
            'timestamps': self.timestamps,
            'sales': self.sales,
            'users': self.users,
            'cpu': self.cpu,
            'memory': self.memory,
            'response_time': self.response_time,
        }

data_store = DataStore()

# Initialize with some data
for _ in range(20):
    data_store.add_data()

@app.get("/", response_class=HTMLResponse)
async def get():
    """Serve HTML dashboard"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Live Dashboard - FastAPI</title>
        <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            
            .container {
                max-width: 1400px;
                margin: 0 auto;
                background: white;
                border-radius: 15px;
                box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
                padding: 30px;
            }
            
            h1 {
                color: #333;
                margin-bottom: 10px;
                text-align: center;
            }
            
            .subtitle {
                text-align: center;
                color: #999;
                margin-bottom: 30px;
            }
            
            .metrics {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 20px;
                margin-bottom: 30px;
            }
            
            .metric-card {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 20px;
                border-radius: 10px;
                box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
                transition: transform 0.2s;
            }
            
            .metric-card:hover {
                transform: translateY(-5px);
            }
            
            .metric-label {
                font-size: 12px;
                opacity: 0.9;
                text-transform: uppercase;
                letter-spacing: 1px;
                margin-bottom: 10px;
            }
            
            .metric-value {
                font-size: 28px;
                font-weight: bold;
            }
            
            .charts {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
                gap: 20px;
                margin-bottom: 30px;
            }
            
            .chart {
                background: white;
                border: 1px solid #eee;
                border-radius: 10px;
                padding: 15px;
                box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
            }
            
            .chart h3 {
                color: #333;
                margin-bottom: 15px;
                font-size: 16px;
            }
            
            .status {
                text-align: center;
                color: #666;
                font-size: 12px;
                margin-top: 20px;
                padding-top: 20px;
                border-top: 1px solid #eee;
            }
            
            .status.connected {
                color: #4caf50;
            }
            
            .status.disconnected {
                color: #f44336;
            }
            
            .dot {
                display: inline-block;
                width: 8px;
                height: 8px;
                border-radius: 50%;
                margin-right: 8px;
                animation: pulse 2s infinite;
            }
            
            .dot.connected {
                background-color: #4caf50;
            }
            
            .dot.disconnected {
                background-color: #f44336;
            }
            
            @keyframes pulse {
                0%, 100% { opacity: 1; }
                50% { opacity: 0.5; }
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>📊 Live Dashboard</h1>
            <p class="subtitle">Real-time data visualization with WebSocket streaming</p>
            
            <div class="metrics">
                <div class="metric-card">
                    <div class="metric-label">💰 Total Sales</div>
                    <div class="metric-value" id="sales">$0</div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">👥 Users Online</div>
                    <div class="metric-value" id="users">0</div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">⚡ Avg Response Time</div>
                    <div class="metric-value" id="response">0ms</div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">💻 CPU Usage</div>
                    <div class="metric-value" id="cpu">0%</div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">💾 Memory Usage</div>
                    <div class="metric-value" id="memory">0%</div>
                </div>
            </div>
            
            <div class="charts">
                <div class="chart">
                    <h3>📈 Sales Trend</h3>
                    <div id="salesChart" style="height: 300px;"></div>
                </div>
                <div class="chart">
                    <h3>👥 Users Online</h3>
                    <div id="usersChart" style="height: 300px;"></div>
                </div>
                <div class="chart">
                    <h3>⚡ Response Time</h3>
                    <div id="responseChart" style="height: 300px;"></div>
                </div>
                <div class="chart">
                    <h3>💻 System Resources</h3>
                    <div id="resourcesChart" style="height: 300px;"></div>
                </div>
            </div>
            
            <div class="status" id="status">
                <span class="dot disconnected"></span>
                <span>Connecting...</span>
            </div>
        </div>
        
        <script>
            let ws;
            let data = {
                timestamps: [],
                sales: [],
                users: [],
                cpu: [],
                memory: [],
                response_time: []
            };
            
            function connectWebSocket() {
                ws = new WebSocket('ws://localhost:8000/ws');
                
                ws.onopen = function(event) {
                    console.log('WebSocket connected');
                    document.getElementById('status').innerHTML = '<span class="dot connected"></span><span>Connected - Live updates</span>';
                    document.getElementById('status').classList.add('connected');
                };
                
                ws.onmessage = function(event) {
                    const message = JSON.parse(event.data);
                    
                    // Update metrics
                    document.getElementById('sales').textContent = '$' + Math.round(message.metrics.total_sales).toLocaleString();
                    document.getElementById('users').textContent = message.metrics.users_online;
                    document.getElementById('response').textContent = Math.round(message.metrics.avg_response_time) + 'ms';
                    document.getElementById('cpu').textContent = message.metrics.cpu_usage.toFixed(1) + '%';
                    document.getElementById('memory').textContent = message.metrics.memory_usage.toFixed(1) + '%';
                    
                    // Update data
                    data = message.data;
                    
                    // Update charts
                    updateCharts();
                };
                
                ws.onerror = function(event) {
                    console.error('WebSocket error:', event);
                    document.getElementById('status').innerHTML = '<span class="dot disconnected"></span><span>Connection error</span>';
                    document.getElementById('status').classList.remove('connected');
                };
                
                ws.onclose = function(event) {
                    console.log('WebSocket closed');
                    document.getElementById('status').innerHTML = '<span class="dot disconnected"></span><span>Disconnected</span>';
                    document.getElementById('status').classList.remove('connected');
                    setTimeout(connectWebSocket, 3000);
                };
            }
            
            function updateCharts() {
                // Sales Chart
                Plotly.react('salesChart', [
                    {
                        x: data.timestamps,
                        y: data.sales,
                        type: 'scatter',
                        mode: 'lines+markers',
                        fill: 'tozeroy',
                        line: {color: '#667eea', width: 2},
                        fillcolor: 'rgba(102, 126, 234, 0.2)'
                    }
                ], {
                    margin: {l: 50, r: 20, t: 20, b: 40},
                    plot_bgcolor: '#f9f9f9',
                    paper_bgcolor: 'white',
                    xaxis: {showgrid: false},
                    yaxis: {showgrid: true, gridcolor: '#eee'}
                }, {responsive: true});
                
                // Users Chart
                Plotly.react('usersChart', [
                    {
                        x: data.timestamps,
                        y: data.users,
                        type: 'scatter',
                        mode: 'lines+markers',
                        fill: 'tozeroy',
                        line: {color: '#764ba2', width: 2},
                        fillcolor: 'rgba(118, 75, 162, 0.2)'
                    }
                ], {
                    margin: {l: 50, r: 20, t: 20, b: 40},
                    plot_bgcolor: '#f9f9f9',
                    paper_bgcolor: 'white',
                    xaxis: {showgrid: false},
                    yaxis: {showgrid: true, gridcolor: '#eee'}
                }, {responsive: true});
                
                // Response Time Chart
                Plotly.react('responseChart', [
                    {
                        x: data.timestamps,
                        y: data.response_time,
                        type: 'scatter',
                        mode: 'lines+markers',
                        fill: 'tozeroy',
                        line: {color: '#f093fb', width: 2},
                        fillcolor: 'rgba(240, 147, 251, 0.2)'
                    }
                ], {
                    margin: {l: 50, r: 20, t: 20, b: 40},
                    plot_bgcolor: '#f9f9f9',
                    paper_bgcolor: 'white',
                    xaxis: {showgrid: false},
                    yaxis: {showgrid: true, gridcolor: '#eee'}
                }, {responsive: true});
                
                // Resources Chart
                Plotly.react('resourcesChart', [
                    {
                        x: data.timestamps,
                        y: data.cpu,
                        name: 'CPU',
                        type: 'scatter',
                        mode: 'lines',
                        line: {color: '#667eea', width: 2}
                    },
                    {
                        x: data.timestamps,
                        y: data.memory,
                        name: 'Memory',
                        type: 'scatter',
                        mode: 'lines',
                        line: {color: '#764ba2', width: 2}
                    }
                ], {
                    margin: {l: 50, r: 20, t: 20, b: 40},
                    plot_bgcolor: '#f9f9f9',
                    paper_bgcolor: 'white',
                    xaxis: {showgrid: false},
                    yaxis: {showgrid: true, gridcolor: '#eee'}
                }, {responsive: true});
            }
            
            connectWebSocket();
        </script>
    </body>
    </html>
    """

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for live data streaming"""
    await manager.connect(websocket)
    try:
        while True:
            # Add new data point
            data_store.add_data()
            
            # Send data to client
            message = {
                'metrics': data_store.get_metrics(),
                'data': data_store.get_all_data(),
                'timestamp': datetime.now().isoformat()
            }
            
            await manager.broadcast(message)
            
            # Update every 1 second
            await asyncio.sleep(1)
    except Exception as e:
        manager.disconnect(websocket)
        print(f"WebSocket error: {e}")

@app.get("/api/data")
async def get_data():
    """REST endpoint to get current data"""
    return {
        'metrics': data_store.get_metrics(),
        'data': data_store.get_all_data()
    }

@app.get("/api/health")
async def health():
    """Health check endpoint"""
    return {'status': 'healthy', 'timestamp': datetime.now().isoformat()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
