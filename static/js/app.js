// Mock Driver's License Generator - Frontend JavaScript

let currentFormData = null;

// Random name generator
const randomNames = [
    'John Smith', 'Jane Doe', 'Michael Johnson', 'Sarah Williams',
    'David Brown', 'Emily Davis', 'Robert Miller', 'Lisa Wilson',
    'James Moore', 'Jennifer Taylor', 'William Anderson', 'Mary Thomas'
];

const randomCities = [
    'Los Angeles', 'New York', 'Houston', 'Miami', 'Chicago',
    'San Francisco', 'Austin', 'Seattle', 'Boston', 'Denver'
];

// Generate random date between min and max years ago
function randomDate(minYears, maxYears) {
    const now = new Date();
    const minDate = new Date(now.getFullYear() - maxYears, 0, 1);
    const maxDate = new Date(now.getFullYear() - minYears, 11, 31);
    const randomTime = minDate.getTime() + Math.random() * (maxDate.getTime() - minDate.getTime());
    return new Date(randomTime);
}

// Format date for input field
function formatDateForInput(date) {
    return date.toISOString().split('T')[0];
}

// Fill form with random data
function fillRandomData() {
    const randomName = randomNames[Math.floor(Math.random() * randomNames.length)];
    const randomCity = randomCities[Math.floor(Math.random() * randomCities.length)];
    const state = document.getElementById('state').value;
    const dob = randomDate(21, 65);
    const issueDate = randomDate(0, 3);
    const expDate = new Date(issueDate);
    expDate.setFullYear(expDate.getFullYear() + 5);

    document.getElementById('full_name').value = randomName;
    document.getElementById('dob').value = formatDateForInput(dob);
    document.getElementById('address').value = `${Math.floor(Math.random() * 9999) + 1} ${randomCity} St, ${randomCity}, ${state} ${Math.floor(Math.random() * 90000) + 10000}`;
    document.getElementById('issue_date').value = formatDateForInput(issueDate);
    document.getElementById('exp_date').value = formatDateForInput(expDate);
    document.getElementById('signature').value = randomName.split(' ')[0];
    document.getElementById('dl_number').value = ''; // Let it auto-generate
}

// Show error message
function showError(message) {
    const errorDiv = document.getElementById('errorMessage');
    const successDiv = document.getElementById('successMessage');
    
    errorDiv.textContent = message;
    errorDiv.style.display = 'block';
    successDiv.style.display = 'none';
    
    // Scroll to error
    errorDiv.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    
    // Auto-hide after 5 seconds
    setTimeout(() => {
        errorDiv.style.display = 'none';
    }, 5000);
}

// Show success message
function showSuccess(message) {
    const successDiv = document.getElementById('successMessage');
    const errorDiv = document.getElementById('errorMessage');
    
    successDiv.textContent = message;
    successDiv.style.display = 'block';
    errorDiv.style.display = 'none';
    
    // Auto-hide after 3 seconds
    setTimeout(() => {
        successDiv.style.display = 'none';
    }, 3000);
}

// Generate license
async function generateLicense(event) {
    event.preventDefault();
    
    const form = document.getElementById('dlForm');
    const formData = new FormData(form);
    const generateBtn = document.getElementById('generateBtn');
    const previewContainer = document.getElementById('previewContainer');
    
    // Disable button and show loading
    generateBtn.disabled = true;
    generateBtn.textContent = 'Generating...';
    previewContainer.classList.add('loading');
    
    try {
        const response = await fetch('/generate', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok && data.success) {
            // Store form data for download
            currentFormData = Object.fromEntries(formData.entries());
            currentFormData.watermark = document.getElementById('watermark').checked;
            
            // Display preview
            previewContainer.innerHTML = `<img src="${data.image}" alt="Generated Driver License">`;
            
            // Show download button
            document.getElementById('downloadSection').style.display = 'block';
            
            // Show success message
            showSuccess(data.message || 'License generated successfully!');
            
            // Scroll to preview
            previewContainer.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        } else {
            showError(data.error || 'Failed to generate license');
        }
    } catch (error) {
        console.error('Error:', error);
        showError('Network error. Please check your connection and try again.');
    } finally {
        // Re-enable button
        generateBtn.disabled = false;
        generateBtn.textContent = 'Generate License';
        previewContainer.classList.remove('loading');
    }
}

// Download license
async function downloadLicense() {
    if (!currentFormData) {
        showError('Please generate a license first');
        return;
    }
    
    const downloadBtn = document.getElementById('downloadBtn');
    downloadBtn.disabled = true;
    downloadBtn.textContent = 'Downloading...';
    
    try {
        const response = await fetch('/download', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(currentFormData)
        });
        
        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `mock_dl_${Date.now()}.png`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
            
            showSuccess('Download started!');
        } else {
            const data = await response.json();
            showError(data.error || 'Failed to download license');
        }
    } catch (error) {
        console.error('Error:', error);
        showError('Network error. Please try again.');
    } finally {
        downloadBtn.disabled = false;
        downloadBtn.textContent = '📥 Download License';
    }
}

// Validate dates
function validateDates() {
    const dob = document.getElementById('dob').value;
    const issueDate = document.getElementById('issue_date').value;
    const expDate = document.getElementById('exp_date').value;
    
    if (dob) {
        const dobDate = new Date(dob);
        const age = (new Date() - dobDate) / (365.25 * 24 * 60 * 60 * 1000);
        
        if (age < 16) {
            showError('Date of birth must indicate an age of at least 16 years');
            return false;
        }
        if (age > 120) {
            showError('Invalid date of birth');
            return false;
        }
    }
    
    if (issueDate && expDate) {
        if (new Date(expDate) <= new Date(issueDate)) {
            showError('Expiration date must be after issue date');
            return false;
        }
    }
    
    return true;
}

// Initialize event listeners
document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('dlForm');
    const randomBtn = document.getElementById('randomBtn');
    const downloadBtn = document.getElementById('downloadBtn');
    
    // Form submission
    form.addEventListener('submit', generateLicense);
    
    // Random data button
    randomBtn.addEventListener('click', () => {
        fillRandomData();
        showSuccess('Random data filled! Click "Generate License" to create.');
    });
    
    // Download button
    downloadBtn.addEventListener('click', downloadLicense);
    
    // Date validation on change
    document.getElementById('dob').addEventListener('change', validateDates);
    document.getElementById('issue_date').addEventListener('change', validateDates);
    document.getElementById('exp_date').addEventListener('change', validateDates);
    
    // Photo upload preview (optional enhancement)
    document.getElementById('photo').addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (file) {
            if (file.size > 5 * 1024 * 1024) {
                showError('Photo size must be less than 5MB');
                e.target.value = '';
                return;
            }
            
            const validTypes = ['image/jpeg', 'image/png', 'image/gif'];
            if (!validTypes.includes(file.type)) {
                showError('Photo must be JPG, PNG, or GIF');
                e.target.value = '';
                return;
            }
        }
    });
    
    // Auto-generate dates if not provided
    const today = new Date();
    const fiveYearsLater = new Date(today);
    fiveYearsLater.setFullYear(fiveYearsLater.getFullYear() + 5);
    
    if (!document.getElementById('issue_date').value) {
        document.getElementById('issue_date').value = formatDateForInput(today);
    }
    if (!document.getElementById('exp_date').value) {
        document.getElementById('exp_date').value = formatDateForInput(fiveYearsLater);
    }
});

// Handle form reset
document.getElementById('dlForm').addEventListener('reset', () => {
    currentFormData = null;
    document.getElementById('previewContainer').innerHTML = `
        <div class="preview-placeholder">
            <p>👆 Fill out the form and click "Generate License" to see preview</p>
        </div>
    `;
    document.getElementById('downloadSection').style.display = 'none';
    document.getElementById('errorMessage').style.display = 'none';
    document.getElementById('successMessage').style.display = 'none';
});
