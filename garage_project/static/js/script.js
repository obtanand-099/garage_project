document.addEventListener('DOMContentLoaded', () => {
    // Navbar Mobile Toggle
    const menuToggle = document.querySelector('.menu-toggle');
    const navLinks = document.querySelector('.nav-links');

    if (menuToggle && navLinks) {
        menuToggle.addEventListener('click', () => {
            navLinks.classList.toggle('show');
        });
    }

    // Delete Confirmation
    const deleteForms = document.querySelectorAll('.delete-form');
    deleteForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!confirm('Are you sure you want to delete this record? This action cannot be undone.')) {
                e.preventDefault();
            }
        });
    });

    // Fade out flash messages after 5 seconds
    const flashMessages = document.querySelectorAll('.alert');
    if (flashMessages.length > 0) {
        setTimeout(() => {
            flashMessages.forEach(msg => {
                msg.style.transition = 'opacity 0.5s ease';
                msg.style.opacity = '0';
                setTimeout(() => msg.remove(), 500);
            });
        }, 5000);
    }

    // Calculation Automations for Forms
    
    // Invoice Total Calculation
    const labourInput = document.getElementById('labour_charge');
    const partsInput = document.getElementById('parts_charge');
    const totalInput = document.getElementById('total_amount_display');

    function calculateTotal() {
        if(labourInput && partsInput && totalInput) {
            const labour = parseFloat(labourInput.value) || 0;
            const parts = parseFloat(partsInput.value) || 0;
            totalInput.value = (labour + parts).toFixed(2);
        }
    }

    if(labourInput) labourInput.addEventListener('input', calculateTotal);
    if(partsInput) partsInput.addEventListener('input', calculateTotal);

    // Resale Car Profit Calculation
    const purchaseInput = document.getElementById('purchase_price');
    const repairInput = document.getElementById('repair_cost');
    const sellingInput = document.getElementById('selling_price');
    const profitInput = document.getElementById('profit_display');

    function calculateProfit() {
        if(purchaseInput && repairInput && sellingInput && profitInput) {
            const purchase = parseFloat(purchaseInput.value) || 0;
            const repair = parseFloat(repairInput.value) || 0;
            const selling = parseFloat(sellingInput.value) || 0;
            profitInput.value = (selling - (purchase + repair)).toFixed(2);
        }
    }

    if(purchaseInput) purchaseInput.addEventListener('input', calculateProfit);
    if(repairInput) repairInput.addEventListener('input', calculateProfit);
    if(sellingInput) sellingInput.addEventListener('input', calculateProfit);
});
