// Auto-dismiss des toasts
document.querySelectorAll('.toast').forEach(function (el) {
    const t = new bootstrap.Toast(el, { delay: 5000 });
    t.show();
});

// Toggle sidebar mobile
document.addEventListener('DOMContentLoaded', function () {
    const toggle = document.getElementById('sidebarToggle');
    const sidebar = document.querySelector('.app-sidebar');
    if (toggle && sidebar) {
        toggle.addEventListener('click', function () {
            sidebar.classList.toggle('show');
        });
    }

    // Drag & drop upload
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('fileInput');
    if (dropZone && fileInput) {
        ['dragover', 'dragenter'].forEach(evt =>
            dropZone.addEventListener(evt, e => { e.preventDefault(); dropZone.classList.add('bg-light'); })
        );
        ['dragleave', 'drop'].forEach(evt =>
            dropZone.addEventListener(evt, e => { e.preventDefault(); dropZone.classList.remove('bg-light'); })
        );
        dropZone.addEventListener('drop', e => {
            fileInput.files = e.dataTransfer.files;
        });
    }
});