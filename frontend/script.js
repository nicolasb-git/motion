// Motion Detection Frontend Controller
class MotionDetectionController {
    constructor() {
        this.apiUrl = 'http://192.168.1.53:8080';
        this.isConnected = false;
        this.monitoringInterval = null;
        this.currentStatus = {};
        
        this.initializeElements();
        this.bindEvents();
        this.loadStoredSettings();
    }

    initializeElements() {
        // Connection elements
        this.apiUrlInput = document.getElementById('apiUrl');
        this.testConnectionBtn = document.getElementById('testConnection');
        this.connectionStatus = document.getElementById('connectionStatus');

        // Status elements
        this.displayStatus = document.getElementById('displayStatus');
        this.motionStatus = document.getElementById('motionStatus');
        this.thresholdStatus = document.getElementById('thresholdStatus');
        this.areaStatus = document.getElementById('areaStatus');
        this.temperatureStatus = document.getElementById('temperatureStatus');

        // Control elements
        this.enableDisplayBtn = document.getElementById('enableDisplay');
        this.disableDisplayBtn = document.getElementById('disableDisplay');
        this.thresholdInput = document.getElementById('thresholdInput');
        this.areaInput = document.getElementById('areaInput');
        this.thresholdValue = document.getElementById('thresholdValue');
        this.areaValue = document.getElementById('areaValue');
        this.updateConfigBtn = document.getElementById('updateConfig');

        // Monitoring elements
        this.toggleMonitoringBtn = document.getElementById('toggleMonitoring');
        this.monitoringContent = document.getElementById('monitoringContent');

        // Log elements
        this.logContent = document.getElementById('logContent');
        this.clearLogBtn = document.getElementById('clearLog');
    }

    bindEvents() {
        // Connection events
        this.testConnectionBtn.addEventListener('click', () => this.testConnection());
        this.apiUrlInput.addEventListener('change', () => this.updateApiUrl());

        // Display control events
        this.enableDisplayBtn.addEventListener('click', () => this.enableDisplay());
        this.disableDisplayBtn.addEventListener('click', () => this.disableDisplay());

        // Configuration events
        this.thresholdInput.addEventListener('input', (e) => {
            this.thresholdValue.textContent = e.target.value;
        });
        this.areaInput.addEventListener('input', (e) => {
            this.areaValue.textContent = e.target.value;
        });
        this.updateConfigBtn.addEventListener('click', () => this.updateConfiguration());

        // Monitoring events
        this.toggleMonitoringBtn.addEventListener('click', () => this.toggleMonitoring());

        // Log events
        this.clearLogBtn.addEventListener('click', () => this.clearLog());
    }

    loadStoredSettings() {
        const storedUrl = localStorage.getItem('motionDetectionApiUrl');
        if (storedUrl) {
            this.apiUrl = storedUrl;
            this.apiUrlInput.value = storedUrl;
        }
    }

    updateApiUrl() {
        this.apiUrl = this.apiUrlInput.value;
        localStorage.setItem('motionDetectionApiUrl', this.apiUrl);
        this.updateConnectionStatus(false);
        this.log('API URL updated', 'info');
    }

    async testConnection() {
        try {
            this.testConnectionBtn.disabled = true;
            this.testConnectionBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Testing...';

            const response = await this.makeApiCall('/status');
            
            if (response) {
                this.updateConnectionStatus(true);
                this.updateStatusDisplay(response);
                this.showToast('Connection successful!', 'success');
                this.log('Connection test successful', 'success');
            } else {
                this.updateConnectionStatus(false);
                this.showToast('Connection failed', 'error');
                this.log('Connection test failed', 'error');
            }
        } catch (error) {
            this.updateConnectionStatus(false);
            this.showToast(`Connection error: ${error.message}`, 'error');
            this.log(`Connection error: ${error.message}`, 'error');
        } finally {
            this.testConnectionBtn.disabled = false;
            this.testConnectionBtn.innerHTML = '<i class="fas fa-plug"></i> Test Connection';
        }
    }

    async makeApiCall(endpoint, method = 'GET', data = null) {
        const url = `${this.apiUrl}${endpoint}`;
        
        try {
            const options = {
                method: method,
                headers: {
                    'Content-Type': 'application/json',
                },
                mode: 'cors',
                credentials: 'omit'
            };

            if (data && method === 'POST') {
                options.body = JSON.stringify(data);
            }

            const response = await fetch(url, options);
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }

            return await response.json();
        } catch (error) {
            if (error.name === 'TypeError' && error.message.includes('fetch')) {
                throw new Error('Network error - check if the API server is running and accessible');
            }
            if (error.message.includes('CORS')) {
                throw new Error('CORS error - ensure you are using the frontend server, not opening HTML directly');
            }
            throw error;
        }
    }

    updateConnectionStatus(connected) {
        this.isConnected = connected;
        this.connectionStatus.className = `connection-status ${connected ? 'connected' : 'disconnected'}`;
        this.connectionStatus.innerHTML = `
            <i class="fas fa-circle"></i>
            <span>${connected ? 'Connected' : 'Disconnected'}</span>
        `;

        // Enable/disable controls based on connection
        const controls = [this.enableDisplayBtn, this.disableDisplayBtn, this.updateConfigBtn];
        controls.forEach(control => {
            control.disabled = !connected;
        });
    }

    updateStatusDisplay(status) {
        this.currentStatus = status;

        // Update display status
        const displayText = document.getElementById('displayText');
        displayText.textContent = status.display_enabled ? 'Enabled' : 'Disabled';
        displayText.className = `status-text ${status.display_enabled ? 'active' : 'inactive'}`;

        // Update motion detection status
        const motionText = document.getElementById('motionText');
        motionText.textContent = status.motion_detection_active ? 'Active' : 'Inactive';
        motionText.className = `status-text ${status.motion_detection_active ? 'active' : 'inactive'}`;

        // Update threshold
        const thresholdText = document.getElementById('thresholdText');
        thresholdText.textContent = status.threshold;

        // Update area
        const areaText = document.getElementById('areaText');
        areaText.textContent = status.min_area;

        // Update temperature
        this.updateTemperatureDisplay(status);

        // Update input values
        this.thresholdInput.value = status.threshold;
        this.thresholdValue.textContent = status.threshold;
        this.areaInput.value = status.min_area;
        this.areaValue.textContent = status.min_area;
    }

    updateTemperatureDisplay(status) {
        const temperatureText = document.getElementById('temperatureText');
        const temperatureDetails = document.getElementById('temperatureDetails');
        
        if (status.temperature_celsius !== null && status.temperature_celsius !== undefined) {
            const tempC = status.temperature_celsius;
            const tempF = status.temperature_fahrenheit;
            
            temperatureText.textContent = `${tempC.toFixed(1)}°C`;
            temperatureDetails.textContent = `${tempF.toFixed(1)}°F`;
            
            // Set temperature status class based on temperature ranges
            temperatureText.className = 'status-text';
            if (tempC < 50) {
                temperatureText.classList.add('temperature-normal');
            } else if (tempC < 70) {
                temperatureText.classList.add('temperature-warning');
            } else {
                temperatureText.classList.add('temperature-danger');
            }
            
            this.log(`Temperature updated: ${tempC.toFixed(1)}°C (${tempF.toFixed(1)}°F)`, 'info');
        } else {
            temperatureText.textContent = 'Unknown';
            temperatureDetails.textContent = 'Temperature not available';
            temperatureText.className = 'status-text temperature-error';
            this.log('Temperature data not available in status response', 'warning');
        }
    }

    async getTemperature() {
        try {
            const response = await this.makeApiCall('/temperature');
            if (response && response.status === 'success') {
                return response;
            } else {
                throw new Error(response?.message || 'Failed to get temperature');
            }
        } catch (error) {
            this.log(`Failed to get temperature: ${error.message}`, 'error');
            return null;
        }
    }

    async enableDisplay() {
        try {
            const response = await this.makeApiCall('/enable_display');
            if (response) {
                this.showToast('Display enabled successfully', 'success');
                this.log('Display enabled', 'success');
                await this.refreshStatus();
            }
        } catch (error) {
            this.showToast(`Failed to enable display: ${error.message}`, 'error');
            this.log(`Failed to enable display: ${error.message}`, 'error');
        }
    }

    async disableDisplay() {
        try {
            const response = await this.makeApiCall('/disable_display');
            if (response) {
                this.showToast('Display disabled successfully', 'success');
                this.log('Display disabled', 'success');
                await this.refreshStatus();
            }
        } catch (error) {
            this.showToast(`Failed to disable display: ${error.message}`, 'error');
            this.log(`Failed to disable display: ${error.message}`, 'error');
        }
    }

    async updateConfiguration() {
        const threshold = parseInt(this.thresholdInput.value);
        const minArea = parseInt(this.areaInput.value);

        try {
            const response = await this.makeApiCall('/config', 'POST', {
                threshold: threshold,
                min_area: minArea
            });

            if (response) {
                this.showToast('Configuration updated successfully', 'success');
                this.log(`Configuration updated: threshold=${threshold}, min_area=${minArea}`, 'success');
                await this.refreshStatus();
            }
        } catch (error) {
            this.showToast(`Failed to update configuration: ${error.message}`, 'error');
            this.log(`Failed to update configuration: ${error.message}`, 'error');
        }
    }

    async refreshStatus() {
        try {
            const response = await this.makeApiCall('/status');
            if (response) {
                this.updateStatusDisplay(response);
            }
        } catch (error) {
            this.log(`Failed to refresh status: ${error.message}`, 'error');
        }
    }

    toggleMonitoring() {
        if (this.monitoringInterval) {
            this.stopMonitoring();
        } else {
            this.startMonitoring();
        }
    }

    startMonitoring() {
        this.monitoringInterval = setInterval(async () => {
            await this.refreshStatus();
            this.updateMonitoringDisplay();
        }, 2000);

        this.toggleMonitoringBtn.innerHTML = '<i class="fas fa-stop"></i> Stop Monitoring';
        this.toggleMonitoringBtn.className = 'btn btn-danger';
        this.log('Monitoring started', 'info');
    }

    stopMonitoring() {
        if (this.monitoringInterval) {
            clearInterval(this.monitoringInterval);
            this.monitoringInterval = null;
        }

        this.toggleMonitoringBtn.innerHTML = '<i class="fas fa-play"></i> Start Monitoring';
        this.toggleMonitoringBtn.className = 'btn btn-secondary';
        this.log('Monitoring stopped', 'info');
    }

    updateMonitoringDisplay() {
        if (!this.currentStatus || Object.keys(this.currentStatus).length === 0) {
            return;
        }

        const timestamp = new Date().toLocaleTimeString();
        
        this.monitoringContent.innerHTML = `
            <div class="monitoring-data">
                <div class="monitoring-item">
                    <h4>Last Update</h4>
                    <p>${timestamp}</p>
                </div>
                <div class="monitoring-item">
                    <h4>Display</h4>
                    <p>${this.currentStatus.display_enabled ? 'Enabled' : 'Disabled'}</p>
                </div>
                <div class="monitoring-item">
                    <h4>Motion Detection</h4>
                    <p>${this.currentStatus.motion_detection_active ? 'Active' : 'Inactive'}</p>
                </div>
                <div class="monitoring-item">
                    <h4>Threshold</h4>
                    <p>${this.currentStatus.threshold}</p>
                </div>
                <div class="monitoring-item">
                    <h4>Min Area</h4>
                    <p>${this.currentStatus.min_area}</p>
                </div>
                <div class="monitoring-item">
                    <h4>Temperature</h4>
                    <p>${this.currentStatus.temperature_celsius !== null ? 
                        `${this.currentStatus.temperature_celsius.toFixed(1)}°C` : 'Error'}</p>
                </div>
            </div>
        `;
    }

    log(message, type = 'info') {
        const timestamp = new Date().toLocaleTimeString();
        const logEntry = document.createElement('div');
        logEntry.className = 'log-entry';
        
        logEntry.innerHTML = `
            <span class="log-time">${timestamp}</span>
            <span class="log-message">${message}</span>
        `;

        this.logContent.appendChild(logEntry);
        this.logContent.scrollTop = this.logContent.scrollHeight;

        // Keep only last 100 log entries
        const entries = this.logContent.querySelectorAll('.log-entry');
        if (entries.length > 100) {
            entries[0].remove();
        }
    }

    clearLog() {
        this.logContent.innerHTML = `
            <div class="log-entry">
                <span class="log-time">System Ready</span>
                <span class="log-message">Log cleared</span>
            </div>
        `;
        this.log('Log cleared', 'info');
    }

    showToast(message, type = 'info') {
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        
        const icon = type === 'success' ? 'fa-check-circle' : 
                    type === 'error' ? 'fa-exclamation-circle' : 'fa-info-circle';
        
        toast.innerHTML = `
            <i class="fas ${icon}"></i>
            <span>${message}</span>
        `;

        const container = document.getElementById('toastContainer');
        container.appendChild(toast);

        // Auto-remove toast after 5 seconds
        setTimeout(() => {
            if (toast.parentNode) {
                toast.remove();
            }
        }, 5000);
    }
}

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.motionController = new MotionDetectionController();
    
    // Add some initial logging
    window.motionController.log('Frontend loaded successfully', 'info');
    window.motionController.log('Ready to connect to motion detection system', 'info');
});

// Handle page visibility changes to pause monitoring when tab is hidden
document.addEventListener('visibilitychange', () => {
    if (window.motionController && window.motionController.monitoringInterval) {
        if (document.hidden) {
            window.motionController.log('Tab hidden - monitoring paused', 'info');
        } else {
            window.motionController.log('Tab visible - monitoring resumed', 'info');
        }
    }
});
