// Services and Requests Management
let currentServiceType = '';

document.addEventListener('DOMContentLoaded', function() {
    initializeServices();
    loadUserRequests();
});

function initializeServices() {
    // Add event listeners to service cards
    const serviceCards = document.querySelectorAll('.service-card');
    serviceCards.forEach(card => {
        card.addEventListener('click', function() {
            const serviceType = this.getAttribute('data-service') || 
                               this.querySelector('h3').textContent.toLowerCase().split(' ')[0];
            openRequestModal(serviceType);
        });
    });

    // Initialize file upload validation
    const fileInputs = document.querySelectorAll('input[type="file"]');
    fileInputs.forEach(input => {
        input.addEventListener('change', function() {
            validateFileUpload(this);
        });
    });

    // Initialize report form
    const reportForm = document.getElementById('reportForm');
    if (reportForm) {
        reportForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            await submitReport();
        });
    }
}

function openRequestModal(serviceType) {
    currentServiceType = serviceType;
    const modal = document.getElementById('requestModal');
    const modalTitle = document.getElementById('modalTitle');
    const serviceTypeInput = document.getElementById('serviceType');
    
    // Set modal title based on service type
    const serviceTitles = {
        'clearance': 'Barangay Clearance Request',
        'residency': 'Certificate of Residency Request',
        'indigency': 'Certificate of Indigency Request',
        'id': 'Barangay ID Application',
        'appointment': 'Schedule Appointment',
        'business': 'Business Permit Application',
        'completion': 'Certificate of Completion',
        'goodmoral': 'Certificate of Good Moral Character'
    };
    
    modalTitle.textContent = serviceTitles[serviceType] || 'Service Request';
    serviceTypeInput.value = serviceType;
    modal.style.display = 'block';
    
    // Reset form
    const requestForm = document.getElementById('requestForm');
    if (requestForm) {
        requestForm.reset();
    }
}

function closeModal() {
    const modal = document.getElementById('requestModal');
    if (modal) {
        modal.style.display = 'none';
        const requestForm = document.getElementById('requestForm');
        if (requestForm) {
            requestForm.reset();
        }
        currentServiceType = '';
    }
}

function closeViewModal() {
    const viewModal = document.getElementById('viewModal');
    if (viewModal) {
        viewModal.style.display = 'none';
    }
}

// Close modal when clicking outside
window.onclick = function(event) {
    const modal = document.getElementById('requestModal');
    const viewModal = document.getElementById('viewModal');
    
    if (event.target === modal) {
        closeModal();
    }
    if (event.target === viewModal) {
        closeViewModal();
    }
}

async function submitRequest() {
    const details = document.getElementById('requestDetails');
    const attachmentInput = document.getElementById('attachment');
    
    if (!validateServiceRequest()) {
        return;
    }
    
    // Validate file if attached
    if (attachmentInput && attachmentInput.files.length > 0) {
        if (!validateFileUpload(attachmentInput)) {
            return;
        }
    }
    
    const submitBtn = document.querySelector('#requestForm button[type="button"]');
    const originalText = showLoading(submitBtn, 'Submitting...');
    
    try {
        // Prepare form data
        const formData = new FormData();
        formData.append('service_type', currentServiceType);
        formData.append('details', details.value.trim());
        
        if (attachmentInput && attachmentInput.files.length > 0) {
            formData.append('attachment', attachmentInput.files[0]);
        }
        
        const response = await fetch('/submit_request', {
            method: 'POST',
            headers: {
                'X-Requested-With': 'XMLHttpRequest'
            },
            body: formData
        });
        
        const data = await response.json();
        
        if (data.success) {
            showNotification('Request submitted successfully!', 'success');
            closeModal();
            
            // Reload user requests
            loadUserRequests();
        } else {
            showNotification(data.message || 'Error submitting request', 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        showNotification('Error submitting request. Please try again.', 'error');
    } finally {
        hideLoading(submitBtn, originalText);
    }
}

async function submitReport() {
    if (!validateReport()) {
        return;
    }
    
    const type = document.getElementById('reportType').value;
    const description = document.getElementById('reportDescription').value;
    const location = document.getElementById('reportLocation').value;
    const mediaInput = document.getElementById('reportMedia');
    
    const submitBtn = document.querySelector('#reportForm button[type="submit"]');
    const originalText = showLoading(submitBtn, 'Submitting Report...');
    
    try {
        const formData = new FormData();
        formData.append('type', type);
        formData.append('description', description.trim());
        formData.append('location', location.trim());
        
        if (mediaInput && mediaInput.files.length > 0) {
            formData.append('media', mediaInput.files[0]);
        }
        
        const response = await fetch('/submit_report', {
            method: 'POST',
            headers: {
                'X-Requested-With': 'XMLHttpRequest'
            },
            body: formData
        });
        
        const data = await response.json();
        
        if (data.success) {
            showNotification('Report submitted successfully!', 'success');
            // Reset form
            document.getElementById('reportForm').reset();
            document.getElementById('mediaPreview').innerHTML = '';
        } else {
            showNotification(data.message || 'Error submitting report', 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        showNotification('Error submitting report. Please try again.', 'error');
    } finally {
        hideLoading(submitBtn, originalText);
    }
}

async function loadUserRequests() {
    const requestsList = document.getElementById('requestsList');
    if (!requestsList) return;
    
    try {
        const response = await fetch('/user_requests');
        const requests = await response.json();
        
        updateRequestsList(requests);
    } catch (error) {
        console.error('Error fetching requests:', error);
        requestsList.innerHTML = '<div class="error-message">Error loading requests. Please try again.</div>';
    }
}

function updateRequestsList(requests) {
    const container = document.getElementById('requestsList');
    if (!container) return;
    
    container.innerHTML = '';
    
    if (requests.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-inbox"></i>
                <h3>No requests found</h3>
                <p>Submit your first service request to get started.</p>
            </div>
        `;
        return;
    }
    
    requests.forEach(request => {
        const requestElement = document.createElement('div');
        requestElement.className = 'request-item';
        requestElement.innerHTML = `
            <div class="request-header">
                <h4>${request.service_type.replace(/_/g, ' ').toUpperCase()}</h4>
                <span class="status-badge status-${request.status}">${request.status}</span>
            </div>
            <p class="request-details">${request.details}</p>
            <div class="request-footer">
                <small><i class="far fa-calendar"></i> ${formatDate(request.date)}</small>
                ${request.attachment ? '<small><i class="fas fa-paperclip"></i> Has attachment</small>' : ''}
            </div>
        `;
        container.appendChild(requestElement);
    });
}

function previewMedia(input) {
    const preview = document.getElementById('mediaPreview');
    if (!preview) return;
    
    preview.innerHTML = '';
    
    if (input.files && input.files[0]) {
        const reader = new FileReader();
        
        reader.onload = function(e) {
            if (input.files[0].type.startsWith('image/')) {
                const img = document.createElement('img');
                img.src = e.target.result;
                img.style.maxWidth = '200px';
                img.style.maxHeight = '200px';
                img.style.borderRadius = '8px';
                preview.appendChild(img);
            } else if (input.files[0].type.startsWith('video/')) {
                const video = document.createElement('video');
                video.src = e.target.result;
                video.controls = true;
                video.style.maxWidth = '200px';
                video.style.maxHeight = '200px';
                preview.appendChild(video);
            } else {
                const fileInfo = document.createElement('div');
                fileInfo.className = 'file-info';
                fileInfo.innerHTML = `
                    <i class="fas fa-file"></i>
                    <div>
                        <strong>${input.files[0].name}</strong>
                        <small>${(input.files[0].size / 1024).toFixed(1)} KB</small>
                    </div>
                `;
                preview.appendChild(fileInfo);
            }
        };
        
        reader.readAsDataURL(input.files[0]);
    }
}

function showNotification(message, type = 'info') {
    // Remove existing notifications
    const existingNotifications = document.querySelectorAll('.notification');
    existingNotifications.forEach(notification => notification.remove());
    
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <div class="notification-content">
            <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : 'info-circle'}"></i>
            <span>${message}</span>
        </div>
        <button class="notification-close" onclick="this.parentElement.remove()">
            <i class="fas fa-times"></i>
        </button>
    `;
    
    // Add to page
    document.body.appendChild(notification);
    
    // Show with animation
    setTimeout(() => {
        notification.classList.add('show');
    }, 10);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.classList.remove('show');
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.parentNode.removeChild(notification);
                }
            }, 300);
        }
    }, 5000);
}

// Add CSS for notifications
const notificationStyles = `
    .notification {
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 1rem 1.5rem;
        border-radius: 10px;
        box-shadow: 0 5px 20px rgba(0,0,0,0.15);
        z-index: 9999;
        transform: translateX(100%);
        opacity: 0;
        transition: all 0.3s ease;
        max-width: 400px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
    }
    
    .notification.show {
        transform: translateX(0);
        opacity: 1;
    }
    
    .notification-success {
        background: linear-gradient(135deg, #48bb78, #38a169);
        color: white;
    }
    
    .notification-error {
        background: linear-gradient(135deg, #f56565, #e53e3e);
        color: white;
    }
    
    .notification-info {
        background: linear-gradient(135deg, #4299e1, #3182ce);
        color: white;
    }
    
    .notification-content {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        flex: 1;
    }
    
    .notification-close {
        background: none;
        border: none;
        color: white;
        cursor: pointer;
        padding: 0;
        font-size: 1rem;
        opacity: 0.7;
        transition: opacity 0.3s;
    }
    
    .notification-close:hover {
        opacity: 1;
    }
    
    .request-item {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 3px 10px rgba(0,0,0,0.05);
        margin-bottom: 1rem;
        transition: transform 0.3s;
    }
    
    .request-item:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(0,0,0,0.1);
    }
    
    .request-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 1rem;
    }
    
    .request-details {
        color: #666;
        margin-bottom: 1rem;
        line-height: 1.6;
    }
    
    .request-footer {
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 0.875rem;
        color: #999;
    }
    
    .empty-state {
        text-align: center;
        padding: 3rem;
        color: #a0aec0;
    }
    
    .empty-state i {
        font-size: 3rem;
        margin-bottom: 1rem;
        opacity: 0.5;
    }
`;

// Add styles to page
const styleSheet = document.createElement('style');
styleSheet.textContent = notificationStyles;
document.head.appendChild(styleSheet);

// Add keyboard support for modals
document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') {
        closeModal();
        closeViewModal();
    }
});

// Initialize date pickers if any
function initializeDatePickers() {
    const dateInputs = document.querySelectorAll('input[type="date"]');
    dateInputs.forEach(input => {
        // Set minimum date to today
        const today = new Date().toISOString().split('T')[0];
        input.min = today;
        
        // Set maximum date to 1 year from now
        const maxDate = new Date();
        maxDate.setFullYear(maxDate.getFullYear() + 1);
        input.max = maxDate.toISOString().split('T')[0];
    });
}

// Call initialization functions
document.addEventListener('DOMContentLoaded', function() {
    initializeDatePickers();
    
    // Add loading animation to buttons
    const buttons = document.querySelectorAll('.btn');
    buttons.forEach(button => {
        button.addEventListener('click', function() {
            if (this.getAttribute('type') === 'submit' || this.getAttribute('onclick')) {
                const originalText = this.innerHTML;
                this.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
                this.disabled = true;
                
                // Reset after 5 seconds (safety net)
                setTimeout(() => {
                    this.innerHTML = originalText;
                    this.disabled = false;
                }, 5000);
            }
        });
    });
});