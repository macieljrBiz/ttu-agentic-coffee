// Service/Pre-order page specific JavaScript

document.addEventListener('DOMContentLoaded', function() {
    const serviceForm = document.querySelector('.service-form');
    
    if (serviceForm) {
        // Set minimum pickup time to current time + 30 minutes
        const pickupTimeInput = document.getElementById('pickup_time');
        if (pickupTimeInput) {
            const now = new Date();
            now.setMinutes(now.getMinutes() + 30);
            const hours = String(now.getHours()).padStart(2, '0');
            const minutes = String(now.getMinutes()).padStart(2, '0');
            pickupTimeInput.min = `${hours}:${minutes}`;
        }
        
        // Update price display based on size selection
        const sizeInputs = document.querySelectorAll('input[name="size"]');
        const priceDisplay = document.createElement('div');
        priceDisplay.className = 'selected-price';
        priceDisplay.style.cssText = 'margin-top: 1rem; font-size: 1.2rem; font-weight: bold; color: var(--primary-color);';
        
        const sizeOptionsContainer = document.querySelector('.size-options');
        if (sizeOptionsContainer) {
            sizeOptionsContainer.parentNode.insertBefore(priceDisplay, sizeOptionsContainer.nextSibling);
        }
        
        function updatePriceDisplay() {
            const selectedSize = document.querySelector('input[name="size"]:checked');
            if (selectedSize) {
                const sizeLabel = selectedSize.nextElementSibling.textContent;
                const price = sizeLabel.match(/\$[\d.]+/)[0];
                priceDisplay.textContent = `Selected: ${price}`;
            }
        }
        
        sizeInputs.forEach(input => {
            input.addEventListener('change', updatePriceDisplay);
        });
        
        // Initial price display
        updatePriceDisplay();
        
        // Form validation
        serviceForm.addEventListener('submit', function(e) {
            const beverage = document.getElementById('beverage').value;
            const size = document.querySelector('input[name="size"]:checked');
            const pickupTime = document.getElementById('pickup_time').value;
            
            if (!beverage) {
                e.preventDefault();
                alert('Please select a beverage.');
                return false;
            }
            
            if (!size) {
                e.preventDefault();
                alert('Please select a size.');
                return false;
            }
            
            if (!pickupTime) {
                e.preventDefault();
                alert('Please select a pickup time.');
                return false;
            }
            
            // Validate pickup time is within store hours (8:00 - 20:00)
            const [hours, minutes] = pickupTime.split(':').map(Number);
            if (hours < 8 || hours >= 20) {
                e.preventDefault();
                alert('Please select a pickup time during store hours (8:00 AM - 8:00 PM).');
                return false;
            }
            
            // Show confirmation
            const submitButton = serviceForm.querySelector('button[type="submit"]');
            submitButton.textContent = 'Placing Order...';
            submitButton.disabled = true;
        });
    }
});

// Beverage customization options (could be expanded)
function showCustomizationOptions() {
    const beverageSelect = document.getElementById('beverage');
    if (beverageSelect) {
        beverageSelect.addEventListener('change', function() {
            const selectedBeverage = this.value;
            // Could add dynamic customization options based on beverage type
            console.log('Selected beverage:', selectedBeverage);
        });
    }
}

// Initialize
showCustomizationOptions();
