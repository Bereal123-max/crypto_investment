
// CryptoInvest Main JS — Modular Interactivity for All Pages
console.log("CryptoInvest site JS loaded");

// --- Responsive Navigation ---
document.addEventListener('DOMContentLoaded', function() {
    var navToggle = document.getElementById('nav-toggle');
    var navMenu = document.getElementById('nav-menu');
    if (navToggle && navMenu) {
        navToggle.addEventListener('click', function() {
            var expanded = navToggle.getAttribute('aria-expanded') === 'true';
            navToggle.setAttribute('aria-expanded', !expanded);
            navMenu.classList.toggle('open');
        });
    }

    // --- Modal Logic (Plans, Dashboard, etc.) ---
    document.querySelectorAll('[data-modal-target]').forEach(function(btn) {
        btn.addEventListener('click', function() {
            var target = btn.getAttribute('data-modal-target');
            var modal = document.getElementById(target);
            if (modal) {
                modal.style.display = 'flex';
                var closeBtn = modal.querySelector('.modal-close');
                if (closeBtn) closeBtn.focus();
            }
        });
    });
    document.querySelectorAll('.modal').forEach(function(modal) {
        var closeBtn = modal.querySelector('.modal-close');
        if (closeBtn) {
            closeBtn.addEventListener('click', function() {
                modal.style.display = 'none';
            });
        }
        modal.addEventListener('click', function(e) {
            if (e.target === modal) modal.style.display = 'none';
        });
        document.addEventListener('keydown', function(e) {
            if (e.key === 'Escape') modal.style.display = 'none';
        });
    });

    // --- FAQ Accordion ---
    document.querySelectorAll('.faq-question').forEach(function(btn) {
        btn.addEventListener('click', function() {
            var expanded = btn.getAttribute('aria-expanded') === 'true';
            btn.setAttribute('aria-expanded', !expanded);
            var ans = document.getElementById(btn.getAttribute('aria-controls'));
            if (ans) ans.style.display = expanded ? 'none' : 'block';
        });
        btn.addEventListener('keydown', function(e) {
            if (e.key === 'Enter' || e.key === ' ') btn.click();
        });
    });

    // --- Plan Sorting (Client-side) ---
    var sortSelect = document.getElementById('plans-sort');
    var plansContainer = document.querySelector('.plans');
    if (sortSelect && plansContainer) {
        sortSelect.addEventListener('change', function() {
            var cards = Array.from(plansContainer.children);
            if (sortSelect.value === 'min') {
                cards.sort(function(a, b) {
                    return parseFloat(a.querySelector('.price').textContent.replace(/[^\d.]/g, '')) - parseFloat(b.querySelector('.price').textContent.replace(/[^\d.]/g, ''));
                });
            } else if (sortSelect.value === 'roi') {
                cards.sort(function(a, b) {
                    return parseFloat(b.querySelector('.roi').textContent.replace(/[^\d.]/g, '')) - parseFloat(a.querySelector('.roi').textContent.replace(/[^\d.]/g, ''));
                });
            } else if (sortSelect.value === 'duration') {
                cards.sort(function(a, b) {
                    return (a.textContent.match(/\d+\s*days?/)||['9999'])[0].replace(/\D/g,'') - (b.textContent.match(/\d+\s*days?/)||['9999'])[0].replace(/\D/g,'');
                });
            }
            cards.forEach(function(card) { plansContainer.appendChild(card); });
        });
    }

    // --- Testimonials Carousel (Simple) ---
    var testimonials = document.querySelectorAll('.testimonial');
    var tIndex = 0;
    if (testimonials.length > 1) {
        function showTestimonial(idx) {
            testimonials.forEach(function(t, i) { t.style.display = i === idx ? 'block' : 'none'; });
        }
        showTestimonial(tIndex);
        var nextBtn = document.getElementById('testimonial-next');
        var prevBtn = document.getElementById('testimonial-prev');
        if (nextBtn) nextBtn.addEventListener('click', function() { tIndex = (tIndex+1)%testimonials.length; showTestimonial(tIndex); });
        if (prevBtn) prevBtn.addEventListener('click', function() { tIndex = (tIndex-1+testimonials.length)%testimonials.length; showTestimonial(tIndex); });
    }

    // --- Back to Top Button ---
    var backToTop = document.getElementById('back-to-top') || document.getElementById('plans-back-to-top');
    if (backToTop) {
        window.addEventListener('scroll', function() {
            backToTop.style.display = window.scrollY > 300 ? 'block' : 'none';
        });
        backToTop.addEventListener('click', function() {
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }

    // --- Dashboard Quick Actions ---
    document.querySelectorAll('.quick-action').forEach(function(btn) {
        btn.addEventListener('click', function() {
            alert('Action: ' + btn.textContent.trim());
        });
    });

    // --- Dashboard Export (AJAX Demo) ---
    var exportBtn = document.getElementById('dashboard-export');
    if (exportBtn) {
        exportBtn.addEventListener('click', function() {
            fetch('/api/dashboard/export').then(r=>r.json()).then(data=>{
                alert('Exported! (Demo)\nPortfolio: '+JSON.stringify(data.portfolio));
            });
        });
    }

    // --- Form Enhancements (Contact, Newsletter, FAQ) ---
    document.querySelectorAll('form').forEach(function(form) {
        form.addEventListener('submit', function(e) {
            var antispam = form.querySelector('[name=antispam]');
            if (antispam && antispam.value.trim()) {
                e.preventDefault();
                alert('Spam detected. Please try again.');
            }
        });
    });

    // --- Polite Demo Helper ---
    window.fixTheProblem = function(){
        alert("This demo does not auto-fix code. In your VS Code, enable ESLint + Format on Save.");
    };
});
