// Checkout page specific JavaScript

document.addEventListener('DOMContentLoaded', function() {
    const checkoutForm = document.querySelector('.checkout-form');
    
    if (checkoutForm) {
        // Format card number input
        const cardNumberInput = document.getElementById('card_number');
        if (cardNumberInput) {
            cardNumberInput.addEventListener('input', function(e) {
                let value = e.target.value.replace(/\s/g, '');
                let formattedValue = value.match(/.{1,4}/g)?.join(' ') || value;
                e.target.value = formattedValue;
            });
        }
        
        // Format expiration date input
        const expDateInput = document.getElementById('exp_date');
        if (expDateInput) {
            expDateInput.addEventListener('input', function(e) {
                let value = e.target.value.replace(/\D/g, '');
                if (value.length >= 2) {
                    value = value.substring(0, 2) + '/' + value.substring(2, 4);
                }
                e.target.value = value;
            });
        }
        
        // CVV input - only allow numbers
        const cvvInput = document.getElementById('cvv');
        if (cvvInput) {
            cvvInput.addEventListener('input', function(e) {
                e.target.value = e.target.value.replace(/\D/g, '');
            });
        }
        
        // Form submission validation
        checkoutForm.addEventListener('submit', function(e) {
            const fullName = document.getElementById('full_name').value.trim();
            const address = document.getElementById('address').value.trim();
            const city = document.getElementById('city').value.trim();
            const state = document.getElementById('state').value.trim();
            const zip = document.getElementById('zip').value.trim();
            
            if (!fullName || !address || !city || !state || !zip) {
                e.preventDefault();
                alert('Please fill in all shipping information fields.');
                return false;
            }
            
            // Show processing message
            const submitButton = checkoutForm.querySelector('button[type="submit"]');
            submitButton.textContent = 'Processing...';
            submitButton.disabled = true;
        });
    }
});

// Calculate and update totals dynamically (if needed)
function updateOrderSummary() {
    const subtotalElements = document.querySelectorAll('.summary-row');
    // Add any dynamic calculation logic here if needed
}
