// QR Code Scanner for Tool Asset Management System

let video = null;
let canvas = null;
let context = null;
let scanning = false;

// Initialize QR scanner
function initQRScanner() {
    video = document.getElementById('video');
    canvas = document.getElementById('canvas');
    context = canvas.getContext('2d');
    
    if (!video || !canvas) {
        console.error('Video or canvas element not found');
        return;
    }

    // Request camera access
    navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } })
        .then(stream => {
            video.srcObject = stream;
            video.play();
            scanning = true;
            scanQRCode();
        })
        .catch(error => {
            console.error('Error accessing camera:', error);
            showAlert('Error accessing camera: ' + error.message, 'danger');
        });
}

// Scan for QR codes
function scanQRCode() {
    if (!scanning || !video || !canvas) return;

    if (video.readyState === video.HAVE_ENOUGH_DATA) {
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        context.drawImage(video, 0, 0, canvas.width, canvas.height);

        const imageData = context.getImageData(0, 0, canvas.width, canvas.height);
        const code = jsQR(imageData.data, imageData.width, imageData.height);

        if (code) {
            handleQRCode(code.data);
        }
    }

    if (scanning) {
        requestAnimationFrame(scanQRCode);
    }
}

// Handle scanned QR code
async function handleQRCode(qrData) {
    try {
        // Stop scanning
        scanning = false;
        stopCamera();

        // Show loading
        showAlert('Processing QR code...', 'info');

        // Send QR data to server
        const response = await fetch('/api/scan', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ qr_data: qrData })
        });

        if (response.ok) {
            const result = await response.json();
            displayScanResult(result.tool_data);
        } else {
            const error = await response.json();
            showAlert('Error processing QR code: ' + error.error, 'danger');
        }
    } catch (error) {
        console.error('Error processing QR code:', error);
        showAlert('Error processing QR code: ' + error.message, 'danger');
    }
}

// Display scan result
function displayScanResult(toolData) {
    const resultContainer = document.getElementById('scanResult');
    if (!resultContainer) return;

    resultContainer.innerHTML = `
        <div class="scan-result">
            <h3>Tool Found: ${toolData.tool_number}</h3>
            <div class="tool-details">
                <div class="detail-row">
                    <strong>Plant:</strong> ${toolData.plant || 'N/A'}
                </div>
                <div class="detail-row">
                    <strong>Line:</strong> ${toolData.line || 'N/A'}
                </div>
                <div class="detail-row">
                    <strong>Stage:</strong> ${toolData.stage || 'N/A'}
                </div>
                <div class="detail-row">
                    <strong>Make:</strong> ${toolData.make || 'N/A'}
                </div>
                <div class="detail-row">
                    <strong>Type:</strong> ${toolData.type || 'N/A'}
                </div>
                <div class="detail-row">
                    <strong>Model:</strong> ${toolData.model || 'N/A'}
                </div>
                <div class="detail-row">
                    <strong>Position:</strong> ${toolData.position || 'N/A'}
                </div>
                <div class="detail-row">
                    <strong>Status:</strong> ${toolData.shut_off_status || 'N/A'}
                </div>
                <div class="detail-row">
                    <strong>Application:</strong> ${toolData.application || 'N/A'}
                </div>
                <div class="detail-row">
                    <strong>Range:</strong> ${toolData.range_value || 'N/A'}
                </div>
                <div class="detail-row">
                    <strong>Torque:</strong> ${toolData.specified_torque || 'N/A'}
                </div>
                <div class="detail-row">
                    <strong>Calibration:</strong> ${toolData.calibration_frequency || 'N/A'}
                </div>
                ${toolData.serial_number ? `
                <div class="detail-row">
                    <strong>Serial Number:</strong> ${toolData.serial_number}
                </div>
                ` : ''}
                ${toolData.purchase_date ? `
                <div class="detail-row">
                    <strong>Purchase Date:</strong> ${toolData.purchase_date}
                </div>
                ` : ''}
                ${toolData.warranty_expiry ? `
                <div class="detail-row">
                    <strong>Warranty Expiry:</strong> ${toolData.warranty_expiry}
                </div>
                ` : ''}
                ${toolData.last_calibration_date ? `
                <div class="detail-row">
                    <strong>Last Calibration:</strong> ${toolData.last_calibration_date}
                </div>
                ` : ''}
                ${toolData.next_calibration_date ? `
                <div class="detail-row">
                    <strong>Next Calibration:</strong> ${toolData.next_calibration_date}
                </div>
                ` : ''}
                ${toolData.responsible_person ? `
                <div class="detail-row">
                    <strong>Responsible Person:</strong> ${toolData.responsible_person}
                </div>
                ` : ''}
                ${toolData.cost ? `
                <div class="detail-row">
                    <strong>Cost:</strong> $${toolData.cost}
                </div>
                ` : ''}
                ${toolData.supplier ? `
                <div class="detail-row">
                    <strong>Supplier:</strong> ${toolData.supplier}
                </div>
                ` : ''}
                ${toolData.custom_field ? `
                <div class="detail-row">
                    <strong>Custom Field:</strong> ${toolData.custom_field}
                </div>
                ` : ''}
                ${toolData.notes ? `
                <div class="detail-row">
                    <strong>Notes:</strong> ${toolData.notes}
                </div>
                ` : ''}
            </div>
            <div class="scan-actions">
                <button class="btn" onclick="startScanning()">Scan Another</button>
                <button class="btn btn-secondary" onclick="goHome()">Go Home</button>
            </div>
        </div>
    `;

    resultContainer.style.display = 'block';
}

// Start scanning
function startScanning() {
    const resultContainer = document.getElementById('scanResult');
    if (resultContainer) {
        resultContainer.style.display = 'none';
    }
    
    initQRScanner();
}

// Stop camera
function stopCamera() {
    if (video && video.srcObject) {
        const tracks = video.srcObject.getTracks();
        tracks.forEach(track => track.stop());
        video.srcObject = null;
    }
}

// Go to home page
function goHome() {
    window.location.href = '/';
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

// Initialize when page loads
document.addEventListener('DOMContentLoaded', function() {
    // Check if we're on the scanner page
    if (window.location.pathname === '/scan') {
        initQRScanner();
    }
});
