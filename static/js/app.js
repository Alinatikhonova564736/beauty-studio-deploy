document.addEventListener('DOMContentLoaded', function() {
    const searchInput = document.getElementById('tableSearch');

    if (searchInput) {
        searchInput.addEventListener('input', function() {
            const filter = this.value.toLowerCase();
            const rows = document.querySelectorAll('tr[data-table-search]');

            rows.forEach(row => {
                const rowText = row.textContent.toLowerCase();
                row.style.display = rowText.includes(filter) ? '' : 'none';
            });
        });
    }

    const sidebarMenu = document.getElementById('sidebar-menu');

    document.addEventListener('keydown', function(event) {
        if (event.key === 'Escape' && sidebarMenu && sidebarMenu.classList.contains('show')) {
            const bsCollapse = bootstrap.Collapse.getInstance(sidebarMenu);
            if (bsCollapse) bsCollapse.hide();
        }
    });

    document.addEventListener('click', function(event) {
        if (sidebarMenu && sidebarMenu.classList.contains('show')) {
            if (!sidebarMenu.contains(event.target) && !event.target.closest('.navbar-toggler')) {
                const bsCollapse = bootstrap.Collapse.getInstance(sidebarMenu);
                if (bsCollapse) bsCollapse.hide();
            }
        }
    });
});