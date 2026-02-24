document.addEventListener('DOMContentLoaded', function() {
            document.querySelectorAll('.mark-details-btn').forEach(btn => {
                        btn.addEventListener('click', function() {
                                    const id = this.dataset.id;
                                    const detailsRow = document.getElementById('mark-details-' + id);
                                    const container = detailsRow && detailsRow.querySelector('.mark-details-container');

                                    if (!detailsRow || !container) return;

                                    // Toggle visibility
                                    if (!detailsRow.classList.contains('d-none')) {
                                        detailsRow.classList.add('d-none');
                                        return;
                                    }

                                    // Show loading
                                    container.textContent = 'Loading details...';
                                    detailsRow.classList.remove('d-none');

                                    fetch(`/marks/api/mark/${id}/`, { credentials: 'same-origin' })
                                        .then(r => r.json())
                                        .then(json => {
                                                if (!json.success) {
                                                    container.textContent = json.error || 'Failed to load details';
                                                    return;
                                                }
                                                const m = json.mark;
                                                container.innerHTML = `
            <div class="small">
              <strong>Subject:</strong> ${m.exam.subject} <br>
              <strong>Exam:</strong> ${m.exam.exam_type} <br>
              <strong>Obtained:</strong> ${m.obtained_marks} / ${m.exam.total_marks} <br>
              ${m.percentage !== null ? `<strong>Percentage:</strong> ${m.percentage}%` : ''}
            </div>
          `;
        })
        .catch(err => {
          container.textContent = 'Error loading details';
          console.error(err);
        });
    });
  });
});