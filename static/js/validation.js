// Form Validation Functions
document.addEventListener('DOMContentLoaded', function() {
    initializeFormValidations();
    
    // Clear any stored credentials on page load
    clearStoredCredentials();
    
    // Prevent browser auto-fill for login forms
    preventAutoFill();
    
    // Setup logout functionality
    setupLogout();
});

function initializeFormValidations() {
    // Signup form validation
    const signupForm = document.getElementById('signupForm');
    if (signupForm) {
        signupForm.addEventListener('submit', function(e) {
            if (!validateSignup()) {
                e.preventDefault();
                return false;
            }
            // Show loading state on valid submission
            const submitBtn = this.querySelector('button[type="submit"]');
            if (submitBtn) {
                const originalText = showLoading(submitBtn, 'Creating Account...');
                submitBtn.dataset.originalText = originalText;
            }
        });
    }

    // Login form validation
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        // Clear form fields when page loads
        clearLoginForm();
        
        loginForm.addEventListener('submit', function(e) {
            if (!validateLogin()) {
                e.preventDefault();
                return false;
            }
            
            // Show loading state on valid submission
            const submitBtn = this.querySelector('button[type="submit"]');
            if (submitBtn) {
                const originalText = showLoading(submitBtn, 'Signing In...');
                submitBtn.dataset.originalText = originalText;
            }
            
            // Store that we're intentionally submitting
            sessionStorage.setItem('isLoginSubmission', 'true');
            
            return true;
        });
        
        // Prevent accidental submissions
        loginForm.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                const activeElement = document.activeElement;
                if (activeElement && activeElement.type === 'submit') {
                    return true;
                }
                e.preventDefault();
            }
        });
    }

    // Real-time validation for signup form
    setupRealTimeValidation();
}

function setupLogout() {
    // Add logout confirmation to all logout links
    const logoutLinks = document.querySelectorAll('a[href*="logout"], .logout-link');
    logoutLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            if (confirm('Are you sure you want to logout?')) {
                // Clear any session data
                sessionStorage.clear();
                localStorage.clear();
                
                // Allow the link to proceed
                return true;
            } else {
                e.preventDefault();
                return false;
            }
        });
    });
}

// Clear stored credentials and form data
function clearStoredCredentials() {
    // Clear any stored form data
    if (typeof sessionStorage !== 'undefined') {
        sessionStorage.removeItem('isLoginSubmission');
        sessionStorage.removeItem('autoFilled');
    }
    
    // Clear form inputs
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        if (form.id !== 'signupForm') { // Don't clear signup form
            form.reset();
        }
    });
}

// Prevent browser auto-fill
function preventAutoFill() {
    // Set all form inputs to not autocomplete
    const inputs = document.querySelectorAll('input');
    inputs.forEach(input => {
        if (input.type === 'text' || input.type === 'password' || input.type === 'email') {
            input.setAttribute('autocomplete', 'off');
            input.setAttribute('autocorrect', 'off');
            input.setAttribute('autocapitalize', 'off');
            input.setAttribute('spellcheck', 'false');
            
            // Clear any existing values
            if (input.type === 'password') {
                input.value = '';
            }
        }
    });
    
    // Specifically target login form
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.setAttribute('autocomplete', 'off');
        loginForm.setAttribute('autocorrect', 'off');
        loginForm.setAttribute('autocapitalize', 'off');
        
        // Clear username and password fields
        const usernameInput = loginForm.querySelector('input[type="text"], input[name="username"]');
        const passwordInput = loginForm.querySelector('input[type="password"]');
        
        if (usernameInput) {
            usernameInput.value = '';
            usernameInput.addEventListener('focus', function() {
                if (this.value === 'admin' || this.value === 'administrator') {
                    this.value = '';
                }
            });
        }
        
        if (passwordInput) {
            passwordInput.value = '';
        }
    }
}

// Clear login form fields
function clearLoginForm() {
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        // Set a timeout to clear fields after page load
        setTimeout(() => {
            const username = loginForm.querySelector('input[type="text"], input[name="username"]');
            const password = loginForm.querySelector('input[type="password"]');
            
            if (username && (username.value === 'admin' || username.value === '')) {
                username.value = '';
            }
            if (password) {
                password.value = '';
            }
        }, 100);
    }
}

function validateSignup() {
    let isValid = true;
    
    // Clear previous errors
    document.querySelectorAll('.error').forEach(el => el.textContent = '');
    
    // Validate username
    const username = document.getElementById('username');
    if (username) {
        if (username.value.length < 3) {
            showError('usernameError', 'Username must be at least 3 characters');
            isValid = false;
        } else if (username.value.length > 20) {
            showError('usernameError', 'Username must be less than 20 characters');
            isValid = false;
        } else if (username.value.toLowerCase() === 'admin') {
            showError('usernameError', 'Username "admin" is reserved. Please choose another username.');
            isValid = false;
        }
    }
    
    // Validate email
    const email = document.getElementById('email');
    if (email) {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        if (!emailRegex.test(email.value)) {
            showError('emailError', 'Please enter a valid email address');
            isValid = false;
        }
    }
    
    // Validate password
    const password = document.getElementById('password');
    if (password) {
        const passwordStrength = checkPasswordStrength(password.value);
        if (password.value.length < 6) {
            showError('passwordError', 'Password must be at least 6 characters');
            isValid = false;
        } else if (passwordStrength < 2) {
            showError('passwordError', 'Password is too weak. Include uppercase, lowercase, and numbers');
            isValid = false;
        } else if (password.value.toLowerCase().includes('admin')) {
            showError('passwordError', 'Password cannot contain "admin"');
            isValid = false;
        }
    }
    
    // Validate confirm password
    const confirmPassword = document.getElementById('confirmPassword');
    if (password && confirmPassword) {
        if (password.value !== confirmPassword.value) {
            showError('confirmError', 'Passwords do not match');
            isValid = false;
        }
    }
    
    // Validate full name
    const fullName = document.getElementById('full_name');
    if (fullName && fullName.value.trim().length < 2) {
        showError('fullNameError', 'Please enter your full name');
        isValid = false;
    }
    
    // Validate phone number
    const phone = document.getElementById('phone');
    if (phone && phone.value) {
        const phoneRegex = /^[0-9]{10,11}$/;
        if (!phoneRegex.test(phone.value.replace(/\D/g, ''))) {
            showError('phoneError', 'Please enter a valid phone number');
            isValid = false;
        }
    }
    
    return isValid;
}

function validateLogin() {
    const usernameInput = document.getElementById('username');
    const passwordInput = document.getElementById('password');
    
    let isValid = true;
    
    // Clear previous errors
    clearError('usernameError');
    clearError('passwordError');
    
    if (!usernameInput || !usernameInput.value.trim()) {
        showError('usernameError', 'Please enter username');
        isValid = false;
        if (usernameInput) {
            usernameInput.classList.add('error-border');
            usernameInput.focus();
        }
    } else {
        usernameInput.classList.remove('error-border');
    }
    
    if (!passwordInput || !passwordInput.value.trim()) {
        showError('passwordError', 'Please enter password');
        isValid = false;
        if (passwordInput) {
            passwordInput.classList.add('error-border');
            if (usernameInput && usernameInput.value.trim()) {
                passwordInput.focus();
            }
        }
    } else {
        passwordInput.classList.remove('error-border');
    }
    
    // Additional validation to prevent auto-login
    if (usernameInput && usernameInput.value.trim() === '' && passwordInput && passwordInput.value.trim() === '') {
        showError('usernameError', 'Please enter username and password');
        isValid = false;
        if (usernameInput) {
            usernameInput.focus();
        }
    }
    
    return isValid;
}

function validateServiceRequest() {
    const details = document.getElementById('requestDetails');
    
    if (!details || !details.value.trim()) {
        alert('Please provide details for your request');
        if (details) details.focus();
        return false;
    }
    
    if (details.value.trim().length < 10) {
        alert('Please provide more details (at least 10 characters)');
        if (details) details.focus();
        return false;
    }
    
    return true;
}

function validateReport() {
    const description = document.getElementById('reportDescription');
    const location = document.getElementById('reportLocation');
    
    let isValid = true;
    
    if (!description || !description.value.trim()) {
        alert('Please provide a description of the incident');
        if (description) description.focus();
        isValid = false;
    } else if (description.value.trim().length < 10) {
        alert('Please provide a more detailed description (at least 10 characters)');
        if (description) description.focus();
        isValid = false;
    }
    
    if (!location || !location.value.trim()) {
        alert('Please provide the location of the incident');
        if (location) location.focus();
        isValid = false;
    }
    
    return isValid;
}

// File upload validation
function validateFileUpload(input, maxSize = 5 * 1024 * 1024, allowedTypes = ['image/jpeg', 'image/png', 'application/pdf']) {
    if (input.files.length > 0) {
        const file = input.files[0];
        
        if (!allowedTypes.includes(file.type)) {
            alert('Please upload only JPG, PNG, or PDF files');
            input.value = '';
            return false;
        }
        
        if (file.size > maxSize) {
            alert(`File size must be less than ${maxSize / 1024 / 1024}MB`);
            input.value = '';
            return false;
        }
        
        // Validate image dimensions if it's an image
        if (file.type.startsWith('image/')) {
            const img = new Image();
            img.src = URL.createObjectURL(file);
            img.onload = function() {
                if (this.width > 4000 || this.height > 4000) {
                    alert('Image dimensions should not exceed 4000x4000 pixels');
                    input.value = '';
                }
                URL.revokeObjectURL(this.src);
            };
        }
    }
    
    return true;
}

function setupRealTimeValidation() {
    // Password strength indicator
    const passwordInput = document.getElementById('password');
    if (passwordInput) {
        passwordInput.addEventListener('input', function() {
            const strength = checkPasswordStrength(this.value);
            updatePasswordStrengthIndicator(strength);
            
            // Clear error when user starts typing
            if (this.value.length > 0) {
                clearError('passwordError');
                this.classList.remove('error-border');
            }
        });
    }
    
    // Email validation on blur
    const emailInput = document.getElementById('email');
    if (emailInput) {
        emailInput.addEventListener('blur', function() {
            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            const errorElement = document.getElementById('emailError');
            
            if (!emailRegex.test(this.value)) {
                showError('emailError', 'Please enter a valid email address');
                this.classList.add('error-border');
            } else {
                clearError('emailError');
                this.classList.remove('error-border');
                this.classList.add('success-border');
            }
        });
    }
    
    // Phone number formatting
    const phoneInput = document.getElementById('phone');
    if (phoneInput) {
        phoneInput.addEventListener('input', function(e) {
            let value = e.target.value.replace(/\D/g, '');
            if (value.length > 0) {
                value = value.match(/.{1,4}/g).join('-');
            }
            e.target.value = value;
        });
    }
    
    // Username validation for login
    const usernameInput = document.getElementById('username');
    if (usernameInput) {
        usernameInput.addEventListener('input', function() {
            // Clear error when user starts typing
            if (this.value.length > 0) {
                clearError('usernameError');
                this.classList.remove('error-border');
            }
        });
    }
    
    // Password validation for login
    const loginPasswordInput = document.getElementById('password');
    if (loginPasswordInput) {
        loginPasswordInput.addEventListener('input', function() {
            // Clear error when user starts typing
            if (this.value.length > 0) {
                clearError('passwordError');
                this.classList.remove('error-border');
            }
        });
    }
}

function checkPasswordStrength(password) {
    let score = 0;
    
    // Length check
    if (password.length >= 8) score++;
    
    // Lowercase check
    if (/[a-z]/.test(password)) score++;
    
    // Uppercase check
    if (/[A-Z]/.test(password)) score++;
    
    // Number check
    if (/[0-9]/.test(password)) score++;
    
    // Special character check
    if (/[^A-Za-z0-9]/.test(password)) score++;
    
    return score;
}

function updatePasswordStrengthIndicator(strength) {
    const indicator = document.getElementById('passwordStrength');
    if (!indicator) return;
    
    const strengthText = ['Very Weak', 'Weak', 'Fair', 'Good', 'Strong'];
    const strengthColors = ['#f56565', '#ed8936', '#ecc94b', '#48bb78', '#38a169'];
    
    indicator.textContent = strengthText[strength];
    indicator.style.color = strengthColors[strength];
    
    // Update strength bar if exists
    const strengthBar = document.getElementById('passwordStrengthBar');
    if (strengthBar) {
        strengthBar.style.width = `${(strength + 1) * 20}%`;
        strengthBar.style.backgroundColor = strengthColors[strength];
    }
}

function showError(elementId, message) {
    const element = document.getElementById(elementId);
    if (element) {
        element.textContent = message;
        element.style.display = 'block';
        element.style.color = '#dc3545';
        element.style.fontSize = '14px';
        element.style.marginTop = '5px';
        
        // Add error class to input if it exists
        const inputId = elementId.replace('Error', '');
        const input = document.getElementById(inputId);
        if (input) {
            input.classList.add('error-border');
            input.classList.remove('success-border');
        }
    }
}

function clearError(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.textContent = '';
        element.style.display = 'none';
        
        // Remove error class from input if it exists
        const inputId = elementId.replace('Error', '');
        const input = document.getElementById(inputId);
        if (input) {
            input.classList.remove('error-border');
        }
    }
}

// Format date
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Show loading state
function showLoading(button, text = 'Processing...') {
    if (button) {
        const originalText = button.innerHTML;
        button.innerHTML = `<i class="fas fa-spinner fa-spin"></i> ${text}`;
        button.disabled = true;
        return originalText;
    }
    return '';
}

function hideLoading(button, originalText) {
    if (button && originalText) {
        button.innerHTML = originalText;
        button.disabled = false;
    }
}

// Flash message auto-dismiss
document.addEventListener('DOMContentLoaded', function() {
    const flashMessages = document.querySelectorAll('.flash');
    flashMessages.forEach(message => {
        setTimeout(() => {
            message.style.opacity = '0';
            message.style.transform = 'translateY(-10px)';
            setTimeout(() => {
                if (message.parentNode) {
                    message.parentNode.removeChild(message);
                }
            }, 300);
        }, 5000);
    });
});

// Toggle password visibility
function togglePasswordVisibility(inputId) {
    const input = document.getElementById(inputId);
    const icon = document.querySelector(`[data-toggle="${inputId}"] i`);
    
    if (input.type === 'password') {
        input.type = 'text';
        icon.classList.remove('fa-eye');
        icon.classList.add('fa-eye-slash');
    } else {
        input.type = 'password';
        icon.classList.remove('fa-eye-slash');
        icon.classList.add('fa-eye');
    }
}

// Add toggle password functionality
document.addEventListener('DOMContentLoaded', function() {
    const toggleButtons = document.querySelectorAll('[data-toggle]');
    toggleButtons.forEach(button => {
        button.addEventListener('click', function() {
            const inputId = this.getAttribute('data-toggle');
            togglePasswordVisibility(inputId);
        });
    });
});

// Form data serialization
function serializeForm(formId) {
    const form = document.getElementById(formId);
    if (!form) return {};
    
    const formData = new FormData(form);
    const data = {};
    
    formData.forEach((value, key) => {
        if (data[key]) {
            if (!Array.isArray(data[key])) {
                data[key] = [data[key]];
            }
            data[key].push(value);
        } else {
            data[key] = value;
        }
    });
    
    return data;
}

// Validate Philippine phone number
function isValidPhilippinePhone(phone) {
    const cleaned = phone.replace(/\D/g, '');
    return /^(09|\+639)\d{9}$/.test(cleaned);
}

// Validate Philippine address (basic)
function isValidPhilippineAddress(address) {
    return address.length >= 10 && /[0-9]/.test(address) && /[a-zA-Z]/.test(address);
}