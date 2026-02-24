// Minimal theme JS: intersection observer for entrance animations and optional parallax
(function() {
    'use strict';

    // Entrance animations
    function initObservers() {
        if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
        const io = new IntersectionObserver((entries) => {
            entries.forEach(e => {
                if (e.isIntersecting) {
                    e.target.classList.add('in-view');
                    io.unobserve(e.target);
                }
            });
        }, { threshold: 0.12 });

        document.querySelectorAll('[data-animate]').forEach(el => io.observe(el));
    }

    // Subtle mouse parallax for background (only desktop)
    function initParallax() {
        const bg = document.querySelector('.ai-background');
        if (!bg || window.matchMedia('(pointer:coarse)').matches) return;
        let lw = window.innerWidth,
            lh = window.innerHeight;
        window.addEventListener('mousemove', (e) => {
            const x = (e.clientX / lw - 0.5) * 20;
            const y = (e.clientY / lh - 0.5) * 20;
            bg.style.transform = `translate(${x}px, ${y}px) scale(1.01)`;
        });
    }

    // Helper for CSRF cookie
    function getCookie(name) {
        const v = document.cookie.match('(^|;)\\s*' + name + '\\s*=\\s*([^;]+)');
        return v ? v.pop() : '';
    }

    function showToast(message, type = 'success', timeout = 3500) {
        if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) timeout = Math.max(timeout, 1500);
        let wrap = document.querySelector('.toast-wrap');
        if (!wrap) {
            wrap = document.createElement('div');
            wrap.className = 'toast-wrap';
            document.body.appendChild(wrap);
        }

        const t = document.createElement('div');
        t.className = `toast ${type} ripple`;

        const icon = document.createElement('span');
        icon.className = 'icon';
        icon.innerHTML = type === 'error' ? '⚠️' : '✅';

        const txt = document.createElement('div');
        txt.className = 'text';
        txt.textContent = message;

        const close = document.createElement('button');
        close.className = 'close';
        close.setAttribute('aria-label', 'Dismiss');
        close.innerHTML = '&times;';
        close.addEventListener('click', () => {
            t.classList.remove('show');
            setTimeout(() => t.remove(), 200);
        });

        t.appendChild(icon);
        t.appendChild(txt);
        t.appendChild(close);
        wrap.appendChild(t);

        // show
        requestAnimationFrame(() => t.classList.add('show'));

        const removeFn = () => {
            t.classList.remove('show');
            setTimeout(() => t.remove(), 300);
        };
        const to = setTimeout(removeFn, timeout);

        // Pause on hover
        t.addEventListener('mouseenter', () => clearTimeout(to));
        t.addEventListener('mouseleave', () => setTimeout(removeFn, 1000));
    }

    function initAjaxForms() {
        document.querySelectorAll('form[data-ajax="true"], form.ajax-form').forEach(form => {
            form.addEventListener('submit', async(ev) => {
                ev.preventDefault();
                const formData = new FormData(form);
                const url = form.getAttribute('action') || window.location.href;
                const method = (form.getAttribute('method') || 'POST').toUpperCase();
                const headers = { 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': getCookie('csrftoken') };
                const container = form.querySelector('.ajax-messages') || null;

                // show spinner on submit buttons
                const submitButtons = Array.from(form.querySelectorAll('button[type="submit"]'));
                submitButtons.forEach(b => {
                    b.disabled = true;
                    if (!b.dataset._origHtml) b.dataset._origHtml = b.innerHTML;
                    b.innerHTML = `<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>${b.dataset._origHtml}`;
                });

                // helper to restore buttons
                const _restoreButtons = () => {
                    submitButtons.forEach(b => {
                        if (b.dataset._origHtml) {
                            b.innerHTML = b.dataset._origHtml;
                            b.disabled = false;
                        }
                    });
                };

                // If form contains files, use XHR to track upload progress
                const fileInput = form.querySelector('input[type="file"]');
                const hasFiles = fileInput && fileInput.files && fileInput.files.length > 0;

                if (hasFiles) {
                    const uploadEl = form.querySelector('.upload-progress');
                    const progressBar = uploadEl ? uploadEl.querySelector('.progress-bar') : null;
                    if (uploadEl) {
                        uploadEl.style.display = 'block';
                        uploadEl.setAttribute('aria-hidden', 'false');
                    }

                    try {
                        await new Promise((resolve, reject) => {
                            const xhr = new XMLHttpRequest();
                            xhr.open(method, url);
                            xhr.withCredentials = true;
                            xhr.setRequestHeader('X-Requested-With', 'XMLHttpRequest');
                            xhr.setRequestHeader('X-CSRFToken', getCookie('csrftoken'));

                            xhr.upload.onprogress = (e) => {
                                if (e.lengthComputable && progressBar) {
                                    const pct = Math.round((e.loaded / e.total) * 100);
                                    progressBar.style.width = pct + '%';
                                    progressBar.textContent = pct + '%';
                                } else if (progressBar) {
                                    progressBar.classList.add('progress-bar-striped', 'progress-bar-animated');
                                }
                            };

                            xhr.onload = () => {
                                if (xhr.status >= 200 && xhr.status < 300) {
                                    let data = null;
                                    try { data = JSON.parse(xhr.responseText); } catch (e) { data = null; }
                                    if (data && data.success) {
                                        if (container) {
                                            // inline banner
                                            container.innerHTML = '';
                                            const b = document.createElement('div');
                                            b.className = 'inline-banner success';
                                            b.textContent = data.message || 'Success';
                                            container.appendChild(b);
                                            setTimeout(() => b.remove(), 2800);
                                        }
                                        showToast(data.message || 'Success', 'success');
                                        if (data.redirect) window.location = data.redirect;
                                    } else if (data && data.errors) {
                                        if (container) container.innerHTML = data.errors.map(e => `<div class="text-danger">${e}</div>`).join('');
                                        showToast((data.errors || []).join(' '), 'error');
                                    } else {
                                        if (container) container.innerHTML = '<div class="text-success">Upload complete</div>';
                                        showToast('Upload complete', 'success');
                                    }
                                    resolve();
                                } else {
                                    try {
                                        const err = JSON.parse(xhr.responseText);
                                        if (container) container.innerHTML = (err.errors || []).map(e => `<div class="text-danger">${e}</div>`).join('');
                                        showToast((err.errors || []).join(' '), 'error');
                                    } catch (e) {
                                        if (container) container.innerHTML = '<div class="text-danger">An error occurred</div>';
                                        showToast('An error occurred', 'error');
                                    }
                                    reject();
                                }
                            };

                            xhr.onerror = () => {
                                if (container) container.innerHTML = '<div class="text-danger">Network error</div>';
                                showToast('Network error', 'error');
                                reject();
                            };

                            xhr.send(formData);
                        });
                    } finally {
                        if (uploadEl) {
                            setTimeout(() => {
                                uploadEl.style.display = 'none';
                                uploadEl.setAttribute('aria-hidden', 'true');
                                if (progressBar) {
                                    progressBar.style.width = '0%';
                                    progressBar.textContent = '0%';
                                    progressBar.classList.remove('progress-bar-striped', 'progress-bar-animated');
                                }
                            }, 800);
                        }
                        _restoreButtons();
                    }

                    return;
                }

                // No files - use fetch as before
                let resp;
                try {
                    resp = await fetch(url, {
                        method: method,
                        headers: headers,
                        body: formData,
                        credentials: 'same-origin'
                    });
                } catch (e) {
                    if (container) container.innerHTML = '<div class="text-danger">Network error</div>';
                    showToast('Network error', 'error');
                    _restoreButtons();
                    return;
                }

                try {
                    if (resp.ok) {
                        const data = await resp.json();
                        if (data.success) {
                            if (container) {
                                container.innerHTML = '';
                                const b = document.createElement('div');
                                b.className = 'inline-banner success';
                                b.textContent = data.message || 'Success';
                                container.appendChild(b);
                                setTimeout(() => b.remove(), 2800);
                            }
                            showToast(data.message || 'Success', 'success');
                            if (data.redirect) window.location = data.redirect;
                        } else {
                            if (container) container.innerHTML = '<div class="text-danger">Unexpected response</div>';
                        }
                    } else {
                        let text = '';
                        try { const err = await resp.json(); if (err.errors) text = err.errors.map(e => `<div class="text-danger">${e}</div>`).join(''); } catch (e) { text = '<div class="text-danger">An error occurred</div>'; }
                        if (container) container.innerHTML = text;
                        showToast('Error: ' + (text.replace(/<[^>]*>/g, '') || 'An error occurred'), 'error');
                    }
                } finally {
                    _restoreButtons();
                }
            });
        });
    }

    function initAjaxActions() {
        // enroll button click
        document.querySelectorAll('[data-action="ajax-enroll"]').forEach(btn => {
            btn.addEventListener('click', async(ev) => {
                ev.preventDefault();
                const url = btn.getAttribute('data-url');
                const courseId = btn.getAttribute('data-course-id');
                const headers = { 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': getCookie('csrftoken') };
                try {
                    const resp = await fetch(url, { method: 'POST', headers, credentials: 'same-origin' });
                    const container = btn.parentElement.querySelector('.ajax-messages');
                    if (resp.ok) {
                        const data = await resp.json();
                        if (data.success) {
                            if (container) container.innerHTML = `<div class="text-success">${data.message}</div>`;
                            showToast(data.message || 'Enrolled', 'success');
                            const row = document.querySelector(`[data-course-row="${courseId}"]`);
                            if (row) {
                                row.querySelector('.seats-left').textContent = data.seats_left;
                                btn.replaceWith(document.createElement('span'));
                            }
                        }
                    } else {
                        const err = await resp.json();
                        if (container) container.innerHTML = err.errors.map(e => `<div class="text-danger">${e}</div>`).join('');
                        showToast((err.errors || []).join(' '), 'error');
                    }
                } catch (e) { showToast('Network error', 'error'); }
            });
        });
    }

    document.addEventListener('DOMContentLoaded', () => {
        initObservers();
        initParallax();
        initAjaxForms();
        initAjaxActions();

        // Optional: attach subtle reveal to buttons
        document.querySelectorAll('button, a.btn').forEach(btn => {
            btn.addEventListener('mouseenter', () => btn.classList.add('hovered'));
            btn.addEventListener('mouseleave', () => btn.classList.remove('hovered'));
        });
    });
})();