document.addEventListener('DOMContentLoaded', function() {
    const canvas = document.getElementById('attendanceChart');
    if (!canvas) return;
    const endpoint = canvas.dataset.endpoint;
    fetch(endpoint, { credentials: 'same-origin' })
        .then(r => r.json())
        .then(json => {
            const ctx = canvas.getContext('2d');
            const labels = json.labels || [];
            const datasets = json.courses.map((c, idx) => {
                const color = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd"][idx % 5];
                return {
                    label: c.course,
                    data: c.data,
                    borderColor: color,
                    backgroundColor: color,
                    fill: false,
                    tension: 0.2,
                    pointRadius: 4
                };
            });

            // Render a line chart 0/1 with y-axis ticks mapped to Absent/Present
            new Chart(ctx, {
                type: 'line',
                data: {
                    labels: labels,
                    datasets: datasets
                },
                options: {
                    interaction: { mode: 'index', intersect: false },
                    scales: {
                        y: {
                            min: 0,
                            max: 1,
                            ticks: {
                                callback: function(v) { return v === 1 ? 'Present' : 'Absent'; }
                            }
                        }
                    },
                    plugins: {
                        legend: { position: 'bottom' }
                    }
                }
            });
        })
        .catch(err => {
            console.error('Attendance chart load error', err);
        });
});