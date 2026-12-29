/**
 * EventKita.id — Interaksi Antarmuka JavaScript
 * Mencakup toggle navigasi responsif, penutupan flash messages,
 * dan konfirmasi tindakan penghapusan data.
 */

document.addEventListener('DOMContentLoaded', function () {
    // 1. Toggle menu navigasi pada layar mobile
    const navToggle = document.getElementById('navToggle');
    const navMenu = document.getElementById('navMenu');
    if (navToggle && navMenu) {
        navToggle.addEventListener('click', function () {
            const isOpen = navMenu.classList.toggle('open');
            navToggle.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
        });
    }

    // 2. Penutupan manual & otomatis pesan notifikasi (Django Messages)
    const closeButtons = document.querySelectorAll('.alert-close');
    closeButtons.forEach(function (btn) {
        btn.addEventListener('click', function () {
            const alertBox = btn.closest('.alert');
            if (alertBox) {
                alertBox.remove();
            }
        });
    });

    // 3. Konfirmasi penghapusan pada form dengan atribut data-confirm
    const confirmForms = document.querySelectorAll('form[data-confirm]');
    confirmForms.forEach(function (form) {
        form.addEventListener('submit', function (event) {
            const message = form.getAttribute('data-confirm') || 'Apakah Anda yakin ingin melanjutkan tindakan ini?';
            if (!window.confirm(message)) {
                event.preventDefault();
            }
        });
    });
});
