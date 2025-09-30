// Tool Asset Management System - Main JavaScript

// Global variables
let tools = [];
let currentTool = null;

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    loadTools();
    setupEventListeners();
});

// Load all tools from the API
async function loadTools() {
    try {
        showLoading(true);
        const response = await fetch('/api/tools');
        if (response.ok) {
            tools = await response.json();
            displayTools();
        } else {
            showAlert('Error loading tools', 'danger');
        }
    } catch (error) {
        console.error('Error loading tools:', error);
        showAlert('Error loading tools: ' + error.message, 'danger');
    } finally {
        showLoading(false);
    }
}

// Display tools in the table
function displayTools() {
    const tbody = document.getElementById('toolsTableBody');
    if (!tbody) return;

    tbody.innerHTML = '';

    if (tools.length === 0) {
        tbody.innerHTML = '<tr><td colspan="8" class="text-center">No tools found</td></tr>';
        return;
    }

    tools.forEach(tool => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${tool.tool_number || ''}</td>
            <td>${tool.plant || ''}</td>
            <td>${tool.line || ''}</td>
            <td>${tool.stage || ''}</td>
            <td>${tool.make || ''}</td>
            <td>${tool.type || ''}</td>
            <td>${tool.model || ''}</td>
            <td>
                <button class="btn btn-sm" onclick="viewTool('${tool.tool_number}')">View</button>
                <button class="btn btn-sm btn-secondary" onclick="generateQR('${tool.tool_number}')">QR</button>
                <button class="btn btn-sm btn-danger" onclick="deleteTool('${tool.tool_number}')">Delete</button>
            </td>
        `;
        tbody.appendChild(row);
    });
}

// Setup event listeners
function setupEventListeners() {
    // Add tool form
    const addToolForm = document.getElementById('addToolForm');
    if (addToolForm) {
        addToolForm.addEventListener('submit', handleAddTool);
    }

    // File upload
    const fileInput = document.getElementById('fileInput');
    if (fileInput) {
        fileInput.addEventListener('change', handleFileUpload);
    }

    // Template download
    const downloadTemplateBtn = document.getElementById('downloadTemplate');
    if (downloadTemplateBtn) {
        downloadTemplateBtn.addEventListener('click', downloadTemplate);
    }

    // Modal close
    const closeBtn = document.querySelector('.close');
    if (closeBtn) {
        closeBtn.addEventListener('click', closeModal);
    }

    // Close modal when clicking outside
    window.addEventListener('click', function(event) {
        const modal = document.getElementById('toolModal');
        if (event.target === modal) {
            closeModal();
        }
    });
}

// Handle add tool form submission
async function handleAddTool(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const toolData = Object.fromEntries(formData.entries());
    
    try {
        showLoading(true);
        const response = await fetch('/api/tools', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(toolData)
        });

        if (response.ok) {
            showAlert('Tool added successfully!', 'success');
            event.target.reset();
            loadTools();
        } else {
            const error = await response.json();
            showAlert('Error adding tool: ' + error.error, 'danger');
        }
    } catch (error) {
        console.error('Error adding tool:', error);
        showAlert('Error adding tool: ' + error.message, 'danger');
    } finally {
        showLoading(false);
    }
}

// Handle file upload
async function handleFileUpload(event) {
    const file = event.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    try {
        showLoading(true);
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });

        if (response.ok) {
            const result = await response.json();
            showAlert(`File imported successfully! ${result.imported_count} tools imported, ${result.skipped_count} skipped.`, 'success');
            loadTools();
        } else {
            const error = await response.json();
            showAlert('Error importing file: ' + error.error, 'danger');
        }
    } catch (error) {
        console.error('Error importing file:', error);
        showAlert('Error importing file: ' + error.message, 'danger');
    } finally {
        showLoading(false);
        event.target.value = '';
    }
}

// Download template
function downloadTemplate() {
    window.open('/api/template', '_blank');
}

// View tool details
async function viewTool(toolNumber) {
    try {
        const response = await fetch(`/api/tools/${toolNumber}`);
        if (response.ok) {
            currentTool = await response.json();
            showToolModal();
        } else {
            showAlert('Tool not found', 'danger');
        }
    } catch (error) {
        console.error('Error fetching tool:', error);
        showAlert('Error fetching tool: ' + error.message, 'danger');
    }
}

// Show tool modal
function showToolModal() {
    const modal = document.getElementById('toolModal');
    if (!modal || !currentTool) return;

    const modalContent = document.getElementById('toolModalContent');
    modalContent.innerHTML = `
        <h2>Tool Details: ${currentTool.tool_number}</h2>
        <div class="tool-details">
            <div class="detail-row">
                <strong>Plant:</strong> ${currentTool.plant || 'N/A'}
            </div>
            <div class="detail-row">
                <strong>Line:</strong> ${currentTool.line || 'N/A'}
            </div>
            <div class="detail-row">
                <strong>Stage:</strong> ${currentTool.stage || 'N/A'}
            </div>
            <div class="detail-row">
                <strong>Make:</strong> ${currentTool.make || 'N/A'}
            </div>
            <div class="detail-row">
                <strong>Type:</strong> ${currentTool.type || 'N/A'}
            </div>
            <div class="detail-row">
                <strong>Model:</strong> ${currentTool.model || 'N/A'}
            </div>
            <div class="detail-row">
                <strong>Position:</strong> ${currentTool.position || 'N/A'}
            </div>
            <div class="detail-row">
                <strong>Status:</strong> ${currentTool.shut_off_status || 'N/A'}
            </div>
            <div class="detail-row">
                <strong>Application:</strong> ${currentTool.application || 'N/A'}
            </div>
            <div class="detail-row">
                <strong>Range:</strong> ${currentTool.range_value || 'N/A'}
            </div>
            <div class="detail-row">
                <strong>Torque:</strong> ${currentTool.specified_torque || 'N/A'}
            </div>
            <div class="detail-row">
                <strong>Calibration:</strong> ${currentTool.calibration_frequency || 'N/A'}
            </div>
            ${currentTool.serial_number ? `
            <div class="detail-row">
                <strong>Serial Number:</strong> ${currentTool.serial_number}
            </div>
            ` : ''}
            ${currentTool.purchase_date ? `
            <div class="detail-row">
                <strong>Purchase Date:</strong> ${currentTool.purchase_date}
            </div>
            ` : ''}
            ${currentTool.warranty_expiry ? `
            <div class="detail-row">
                <strong>Warranty Expiry:</strong> ${currentTool.warranty_expiry}
            </div>
            ` : ''}
            ${currentTool.last_calibration_date ? `
            <div class="detail-row">
                <strong>Last Calibration:</strong> ${currentTool.last_calibration_date}
            </div>
            ` : ''}
            ${currentTool.next_calibration_date ? `
            <div class="detail-row">
                <strong>Next Calibration:</strong> ${currentTool.next_calibration_date}
            </div>
            ` : ''}
            ${currentTool.responsible_person ? `
            <div class="detail-row">
                <strong>Responsible Person:</strong> ${currentTool.responsible_person}
            </div>
            ` : ''}
            ${currentTool.cost ? `
            <div class="detail-row">
                <strong>Cost:</strong> $${currentTool.cost}
            </div>
            ` : ''}
            ${currentTool.supplier ? `
            <div class="detail-row">
                <strong>Supplier:</strong> ${currentTool.supplier}
            </div>
            ` : ''}
            ${currentTool.custom_field ? `
            <div class="detail-row">
                <strong>Custom Field:</strong> ${currentTool.custom_field}
            </div>
            ` : ''}
            ${currentTool.notes ? `
            <div class="detail-row">
                <strong>Notes:</strong> ${currentTool.notes}
            </div>
            ` : ''}
        </div>
        <div class="modal-actions">
            <button class="btn btn-secondary" onclick="closeModal()">Close</button>
            <button class="btn" onclick="generateQR('${currentTool.tool_number}')">Generate QR Code</button>
        </div>
    `;

    modal.style.display = 'block';
}

// Generate QR code
async function generateQR(toolNumber) {
    try {
        showLoading(true);
        const response = await fetch(`/api/tools/${toolNumber}/qr`);
        if (response.ok) {
            const result = await response.json();
            showQRModal(result.qr_code, toolNumber);
        } else {
            showAlert('Error generating QR code', 'danger');
        }
    } catch (error) {
        console.error('Error generating QR code:', error);
        showAlert('Error generating QR code: ' + error.message, 'danger');
    } finally {
        showLoading(false);
    }
}

// Show QR code modal
function showQRModal(qrCodeData, toolNumber) {
    const modal = document.getElementById('qrModal');
    if (!modal) return;

    const modalContent = document.getElementById('qrModalContent');
    modalContent.innerHTML = `
        <h2>QR Code for Tool: ${toolNumber}</h2>
        <div class="qr-code">
            <img src="${qrCodeData}" alt="QR Code for ${toolNumber}">
        </div>
        <div class="modal-actions">
            <button class="btn btn-secondary" onclick="closeQRModal()">Close</button>
            <button class="btn" onclick="downloadQR('${qrCodeData}', '${toolNumber}')">Download QR Code</button>
        </div>
    `;

    modal.style.display = 'block';
}

// Download QR code
function downloadQR(qrCodeData, toolNumber) {
    const link = document.createElement('a');
    link.href = qrCodeData;
    link.download = `qr-code-${toolNumber}.png`;
    link.click();
}

// Delete tool
async function deleteTool(toolNumber) {
    if (!confirm(`Are you sure you want to delete tool ${toolNumber}?`)) {
        return;
    }

    try {
        showLoading(true);
        const response = await fetch(`/api/tools/${toolNumber}`, {
            method: 'DELETE'
        });

        if (response.ok) {
            showAlert('Tool deleted successfully!', 'success');
            loadTools();
        } else {
            showAlert('Error deleting tool', 'danger');
        }
    } catch (error) {
        console.error('Error deleting tool:', error);
        showAlert('Error deleting tool: ' + error.message, 'danger');
    } finally {
        showLoading(false);
    }
}

// Close modal
function closeModal() {
    const modal = document.getElementById('toolModal');
    if (modal) {
        modal.style.display = 'none';
    }
    currentTool = null;
}

// Close QR modal
function closeQRModal() {
    const modal = document.getElementById('qrModal');
    if (modal) {
        modal.style.display = 'none';
    }
}

// Show loading state
function showLoading(show) {
    const loading = document.getElementById('loading');
    if (loading) {
        loading.style.display = show ? 'block' : 'none';
    }
}

// Show alert message
function showAlert(message, type) {
    const alertContainer = document.getElementById('alertContainer');
    if (!alertContainer) return;

    const alert = document.createElement('div');
    alert.className = `alert alert-${type}`;
    alert.textContent = message;

    alertContainer.appendChild(alert);

    // Auto remove after 5 seconds
    setTimeout(() => {
        if (alert.parentNode) {
            alert.parentNode.removeChild(alert);
        }
    }, 5000);
}

// Search functionality
function searchTools() {
    const searchTerm = document.getElementById('searchInput').value.toLowerCase();
    const filteredTools = tools.filter(tool => 
        tool.tool_number.toLowerCase().includes(searchTerm) ||
        (tool.plant && tool.plant.toLowerCase().includes(searchTerm)) ||
        (tool.line && tool.line.toLowerCase().includes(searchTerm)) ||
        (tool.make && tool.make.toLowerCase().includes(searchTerm)) ||
        (tool.type && tool.type.toLowerCase().includes(searchTerm))
    );
    
    displayFilteredTools(filteredTools);
}

// Display filtered tools
function displayFilteredTools(filteredTools) {
    const tbody = document.getElementById('toolsTableBody');
    if (!tbody) return;

    tbody.innerHTML = '';

    if (filteredTools.length === 0) {
        tbody.innerHTML = '<tr><td colspan="8" class="text-center">No tools found matching your search</td></tr>';
        return;
    }

    filteredTools.forEach(tool => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${tool.tool_number || ''}</td>
            <td>${tool.plant || ''}</td>
            <td>${tool.line || ''}</td>
            <td>${tool.stage || ''}</td>
            <td>${tool.make || ''}</td>
            <td>${tool.type || ''}</td>
            <td>${tool.model || ''}</td>
            <td>
                <button class="btn btn-sm" onclick="viewTool('${tool.tool_number}')">View</button>
                <button class="btn btn-sm btn-secondary" onclick="generateQR('${tool.tool_number}')">QR</button>
                <button class="btn btn-sm btn-danger" onclick="deleteTool('${tool.tool_number}')">Delete</button>
            </td>
        `;
        tbody.appendChild(row);
    });
}
