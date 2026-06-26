document.addEventListener('DOMContentLoaded', () => {
    const leadForm = document.getElementById('leadCaptureForm');
    const alertBox = document.getElementById('alertBox');
    const submitBtn = document.getElementById('submitBtn');
    const formContent = document.getElementById('formContent');
    const successContent = document.getElementById('successContent');
    const originalBtnText = submitBtn.innerHTML;

    leadForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        // Clear previous alerts
        alertBox.style.display = 'none';
        alertBox.className = 'form-alert';

        // Retrieve and sanitize values
        const name = document.getElementById('name').value.trim();
        const email = document.getElementById('email').value.trim();
        const phone = document.getElementById('phone').value.trim();
        const company = document.getElementById('company').value.trim();
        const requirement = document.getElementById('requirement').value.trim();

        // Basic Frontend Validation
        if (!name || !email || !phone || !requirement) {
            showAlert('Please fill in all required fields.', 'error');
            return;
        }

        // Email regex validation
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        if (!emailRegex.test(email)) {
            showAlert('Please enter a valid email address.', 'error');
            return;
        }

        // Phone validation (simple check for numbers and length)
        const phoneRegex = /^[+]?[0-9\s\-()]{7,18}$/;
        if (!phoneRegex.test(phone)) {
            showAlert('Please enter a valid phone number.', 'error');
            return;
        }

        // Disable button and show loading state
        submitBtn.disabled = true;
        submitBtn.innerHTML = `
            <svg class="animate-spin" style="animation: spin 1s linear infinite; display: inline-block; width: 1.2rem; height: 1.2rem; margin-right: 8px; vertical-align: middle;" viewBox="0 0 24 24" fill="none">
                <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" style="opacity: 0.25;"></circle>
                <path fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" style="opacity: 0.75;"></path>
            </svg>
            Submitting Inquiry...
        `;

        // Prepare data
        const formData = new FormData();
        formData.append('name', name);
        formData.append('email', email);
        formData.append('phone', phone);
        formData.append('company', company);
        formData.append('requirement', requirement);

        try {
            const response = await fetch('/submit', {
                method: 'POST',
                body: formData
            });

            const result = await response.json();

            if (response.ok && result.success) {
                // Morph to Success View for excellent User Experience
                formContent.style.display = 'none';
                
                successContent.innerHTML = `
                    <div style="text-align: center; padding: 20px 10px;" class="fade-in">
                        <div style="width: 64px; height: 64px; background: #ecfdf5; color: #34c759; border-radius: 50%; display: flex; align-items: center; justify-content: center; margin: 0 auto 20px auto; border: 1px solid #a7f3d0;">
                            <svg width="32" height="32" fill="none" stroke="currentColor" stroke-width="2.5" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7"></path>
                            </svg>
                        </div>
                        <h2 style="font-size: 1.6rem; font-weight: 700; margin-bottom: 10px; color: var(--text-primary);">Thank you, ${escapeHtml(name)}!</h2>
                        <p style="color: var(--text-secondary); margin-bottom: 24px; font-size: 0.95rem; line-height: 1.6; max-width: 420px; margin-left: auto; margin-right: auto;">
                            Your inquiry has been successfully received and classified. A personalized confirmation and tracking email has been generated.
                        </p>
                        
                        <div style="background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 15px; margin-bottom: 25px; text-align: left; font-size: 0.88rem;">
                            <div style="margin-bottom: 6px;"><strong style="color: #475569;">Destination Email:</strong> ${escapeHtml(email)}</div>
                            <div style="color: #64748b;">If testing locally, please check the <strong>debug_emails/</strong> directory in your workspace to trigger open/click trackers!</div>
                        </div>

                        <div style="display: flex; flex-direction: column; gap: 12px;">
                            <button id="resetFormBtn" class="btn-submit" style="background: var(--text-primary); color: #ffffff;">Submit Another Inquiry</button>
                            <a href="/dashboard" class="btn-accent" style="justify-content: center; padding: 12px; font-size: 0.95rem;">Go to Admin Dashboard &rarr;</a>
                        </div>
                    </div>
                `;
                successContent.style.display = 'block';

                // Add event listener to reset button
                document.getElementById('resetFormBtn').addEventListener('click', () => {
                    successContent.style.display = 'none';
                    formContent.style.display = 'block';
                    leadForm.reset();
                });
            } else {
                showAlert(result.message || 'An error occurred while submitting. Please try again.', 'error');
            }
        } catch (error) {
            console.error('Submission error:', error);
            showAlert('Unable to connect to the server. Please check your internet connection and try again.', 'error');
        } finally {
            // Restore button state
            submitBtn.disabled = false;
            submitBtn.innerHTML = originalBtnText;
        }
    });

    function showAlert(message, type) {
        alertBox.textContent = message;
        alertBox.classList.add(type);
        alertBox.style.display = 'flex';
        alertBox.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }

    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
});

// Add rotational animation styles to the head
const style = document.createElement('style');
style.textContent = `
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
`;
document.head.appendChild(style);
