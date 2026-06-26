document.addEventListener('DOMContentLoaded', () => {
    // Initialize elements
    initCharts();
    initTableFilters();
    initCopyButtons();
});

async function initCharts() {
    const ctx = document.getElementById('analyticsChart');
    if (!ctx) return;

    try {
        const response = await fetch('/api/metrics');
        if (!response.ok) throw new Error('Failed to fetch metrics data');
        
        const data = await response.json();

        // If no data is returned, display a placeholder message
        if (!data.dates || data.dates.length === 0) {
            ctx.parentNode.innerHTML = `
                <div style="display: flex; height: 100%; align-items: center; justify-content: center; color: var(--text-secondary); font-size: 0.9rem;">
                    No tracking data available yet. Submit some leads and open the emails to see live charts.
                </div>
            `;
            return;
        }

        // Custom styling for Chart.js (Professional Light Theme)
        Chart.defaults.color = '#4b5563';
        Chart.defaults.font.family = '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif';

        new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.dates,
                datasets: [
                    {
                        label: 'Email Opens',
                        data: data.opens,
                        borderColor: '#34c759',        // Apple Green
                        backgroundColor: 'rgba(52, 199, 89, 0.05)',
                        borderWidth: 2.5,
                        tension: 0.35,
                        fill: true,
                        pointBackgroundColor: '#34c759',
                        pointBorderColor: '#ffffff',
                        pointBorderWidth: 2,
                        pointHoverRadius: 6,
                    },
                    {
                        label: 'Link Clicks',
                        data: data.clicks,
                        borderColor: '#0071e3',        // Apple Blue
                        backgroundColor: 'rgba(0, 113, 227, 0.05)',
                        borderWidth: 2.5,
                        tension: 0.35,
                        fill: true,
                        pointBackgroundColor: '#0071e3',
                        pointBorderColor: '#ffffff',
                        pointBorderWidth: 2,
                        pointHoverRadius: 6,
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'top',
                        labels: {
                            padding: 18,
                            usePointStyle: true,
                            font: {
                                size: 12,
                                weight: '500'
                            }
                        }
                    },
                    tooltip: {
                        padding: 10,
                        backgroundColor: '#ffffff',
                        titleColor: '#1d1d1f',
                        bodyColor: '#4b5563',
                        borderColor: '#e5e7eb',
                        borderWidth: 1,
                        usePointStyle: true,
                        callbacks: {
                            labelColor: function(context) {
                                return {
                                    borderColor: context.dataset.borderColor,
                                    backgroundColor: context.dataset.borderColor,
                                    borderWidth: 1,
                                    borderRadius: 3,
                                };
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        grid: {
                            color: 'rgba(0, 0, 0, 0.04)',
                            drawBorder: false
                        },
                        ticks: {
                            padding: 6
                        }
                    },
                    y: {
                        grid: {
                            color: 'rgba(0, 0, 0, 0.04)',
                            drawBorder: false
                        },
                        ticks: {
                            precision: 0,
                            padding: 6
                        },
                        beginAtZero: true
                    }
                }
            }
        });

    } catch (error) {
        console.error('Chart error:', error);
        ctx.parentNode.innerHTML = `
            <div style="display: flex; height: 100%; align-items: center; justify-content: center; color: var(--danger); font-size: 0.9rem;">
                Error loading analytics chart.
            </div>
        `;
    }
}

function initTableFilters() {
    const searchInput = document.getElementById('tableSearch');
    const filterTabs = document.querySelectorAll('.filter-tab');
    const tableRows = document.querySelectorAll('.lead-row');
    const tableBody = document.querySelector('#leadsTable tbody');
    
    if (!tableBody || tableRows.length === 0) return;

    let activeFilter = 'all';
    let searchQuery = '';

    // Create a fallback row for "No matching leads"
    const noMatchRow = document.createElement('tr');
    noMatchRow.id = 'noMatchRow';
    noMatchRow.style.display = 'none';
    noMatchRow.innerHTML = `
        <td colspan="11" style="text-align: center; color: var(--text-secondary); padding: 32px 0;">
            No matching leads found.
        </td>
    `;
    tableBody.appendChild(noMatchRow);

    function filterTable() {
        let visibleCount = 0;

        tableRows.forEach(row => {
            const category = row.getAttribute('data-category') || '';
            const priority = row.getAttribute('data-priority') || '';
            const textContent = row.textContent.toLowerCase();

            // Match tab filter
            let matchesTab = false;
            if (activeFilter === 'all') {
                matchesTab = true;
            } else if (activeFilter === 'HIGH') {
                matchesTab = (priority === 'High');
            } else {
                matchesTab = (category === activeFilter);
            }

            // Match search query
            const matchesSearch = textContent.includes(searchQuery);

            if (matchesTab && matchesSearch) {
                row.style.display = '';
                visibleCount++;
            } else {
                row.style.display = 'none';
            }
        });

        // Toggle no match message
        if (visibleCount === 0) {
            noMatchRow.style.display = '';
        } else {
            noMatchRow.style.display = 'none';
        }
    }

    // Search input listener
    if (searchInput) {
        searchInput.addEventListener('input', (e) => {
            searchQuery = e.target.value.toLowerCase().trim();
            filterTable();
        });
    }

    // Tabs listener
    filterTabs.forEach(tab => {
        tab.addEventListener('click', () => {
            filterTabs.forEach(t => t.classList.remove('active'));
            tab.classList.add('active');
            activeFilter = tab.getAttribute('data-filter');
            filterTable();
        });
    });
}

function initCopyButtons() {
    const copyButtons = document.querySelectorAll('.btn-copy');
    
    copyButtons.forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.stopPropagation();
            const textToCopy = btn.getAttribute('data-copy');
            if (!textToCopy) return;

            navigator.clipboard.writeText(textToCopy).then(() => {
                // Show brief visual feedback
                const originalTitle = btn.getAttribute('title') || 'Copy';
                btn.setAttribute('title', 'Copied!');
                btn.style.color = '#34c759'; // Success green

                // Revert style after 1 second
                setTimeout(() => {
                    btn.setAttribute('title', originalTitle);
                    btn.style.color = '';
                }, 1000);
            }).catch(err => {
                console.error('Clipboard copy failed:', err);
            });
        });
    });
}
