// ─── GLOBAL UTILITIES ──────────────────────────────────────────────────────────

let currentLang = localStorage.getItem('lang') || 'en';

// ─── THEME ────────────────────────────────────────────────────────────────────

function applyTheme(theme) {
    const icon = document.getElementById('themeIcon');
    const label = document.getElementById('themeLabel');
    if (theme === 'light') {
        document.body.classList.add('light');
        if (icon) { icon.className = 'fa-solid fa-sun'; }
        if (label) label.textContent = 'Light Mode';
    } else {
        document.body.classList.remove('light');
        if (icon) { icon.className = 'fa-solid fa-moon'; }
        if (label) label.textContent = 'Dark Mode';
    }
}

function toggleTheme() {
    const current = localStorage.getItem('theme') || 'dark';
    const next = current === 'dark' ? 'light' : 'dark';
    localStorage.setItem('theme', next);
    applyTheme(next);
}

// Apply saved theme immediately on load (before DOMContentLoaded to avoid flash)
(function() {
    const saved = localStorage.getItem('theme') || 'dark';
    if (saved === 'light') document.body.classList.add('light');
})();

//function setLang(lang) {
   // currentLang = lang;
    //localStorage.setItem('lang', lang);
    //document.querySelectorAll('.lang-btn').forEach(b => b.classList.remove('active'));
    //const btn = document.getElementById('btn-' + lang);
    //if (btn) btn.classList.add('active');
    // Update language labels
    //document.querySelectorAll('[data-en]').forEach(el => {
      //  el.textContent = lang === 'hi' ? (el.dataset.hi || el.dataset.en) : el.dataset.en;
    //});
    // Save to server
    //fetch('/api/update-profile', {
      //  method: 'POST', headers: { 'Content-Type': 'application/json' },
      //  body: JSON.stringify({ language: lang })
   // }).catch(() => {});
//}


function setLang(lang) {
    currentLang = lang;
    localStorage.setItem('lang', lang);
    
    document.querySelectorAll('.lang-btn').forEach(b => b.classList.remove('active'));
    const btn = document.getElementById('btn-' + lang);
    if (btn) btn.classList.add('active');
    
    // Update data-en / data-hi elements
    document.querySelectorAll('[data-en]').forEach(el => {
        el.textContent = lang === 'hi' ? (el.dataset.hi || el.dataset.en) : el.dataset.en;
    });

    // ✅ ADD THIS — re-render symptom tags in current language
    if (typeof renderTags === 'function') {
        renderTags(allSymptoms);
        updateSelected();   // also update selected tags
    }

    fetch('/api/update-profile', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ language: lang })
    }).catch(() => {});
}










function toggleSidebar() {
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('sidebarOverlay');
    if (sidebar) sidebar.classList.toggle('open');
    if (overlay) overlay.classList.toggle('open');
}

function showToast(message, type = 'info') {
    const existing = document.querySelector('.toast');
    if (existing) existing.remove();
    const toast = document.createElement('div');
    const icons = { success: 'fa-check-circle', error: 'fa-circle-xmark', info: 'fa-circle-info' };
    const colors = { success: '#22c55e', error: '#ef4444', info: '#3b82f6' };
    toast.className = `toast ${type}`;
    toast.innerHTML = `<i class="fa-solid ${icons[type]}" style="color:${colors[type]}"></i>${message}`;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 3500);
}

function showLoading(container) {
    container.innerHTML = '<div class="loading"><div class="spinner"></div></div>';
}

// Init language and theme
document.addEventListener('DOMContentLoaded', () => {
    const savedLang = localStorage.getItem('lang') || 'en';
    setLang(savedLang);
    const savedTheme = localStorage.getItem('theme') || 'dark';
    applyTheme(savedTheme);
});
