document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('scholarshipForm');
    if (!form) return;

    const alertEl = document.getElementById('scholarshipAlert');
    const submitBtn = document.getElementById('scholarshipSubmit');

    function showAlert(message, type = 'danger') {
        alertEl.innerHTML = `<div class="alert alert-${type}" role="alert">${message}</div>`;
    }

    form.addEventListener('submit', function(e) {
        e.preventDefault();

        // client-side validation
        const reason = form.querySelector('[name="reason"]').value.trim();
        const discount = parseInt(form.querySelector('[name="discount_percentage"]').value, 10);

        const errors = [];
        if (!reason) errors.push('Please provide a reason for scholarship.');
        if (!(Number.isInteger(discount) && discount >= 1 && discount <= 100)) errors.push('Please enter a valid discount percentage (1-100).');

        if (errors.length) {
            showAlert(errors.join('<br>'), 'danger');
            return;
        }

        // disable submit
        submitBtn.disabled = true;
        submitBtn.textContent = 'Submitting...';

        const data = new FormData(form);

        fetch(window.location.href, {
                method: 'POST',
                body: data,
                headers: {
                    'X-Requested-With': 'XMLHttpRequest'
                },
                credentials: 'same-origin'
            }).then(r => r.json())
            .then(payload => {
                if (payload.success) {
                    showAlert(payload.message || 'Application submitted', 'success');
                    form.reset();
                } else {
                    const errs = payload.errors ? payload.errors.join('<br>') : 'An error occurred';
                    showAlert(errs, 'danger');
                }
            }).catch(err => {
                showAlert('An unexpected error occurred. Please try again.', 'danger');
            }).finally(() => {
                submitBtn.disabled = false;
                submitBtn.textContent = 'Submit Application';
            });
    });
});