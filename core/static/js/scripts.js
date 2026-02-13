document.addEventListener('DOMContentLoaded', function() {
    // Drag-and-drop pour Kanban
    const taskCards = document.querySelectorAll('.task-card');
    taskCards.forEach(card => {
        card.draggable = true;
        card.addEventListener('dragstart', (e) => {
            e.dataTransfer.setData('text/plain', e.target.id);
        });
    });

    const columns = document.querySelectorAll('.kanban-column');
    columns.forEach(column => {
        column.addEventListener('dragover', (e) => {
            e.preventDefault();
        });
        column.addEventListener('drop', (e) => {
            e.preventDefault();
            const taskId = e.dataTransfer.getData('text/plain').split('-')[1];
            const task = document.getElementById(`task-${taskId}`);
            column.appendChild(task);
            const status = column.dataset.status;
            fetch(`/task/${taskId}/update_status/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken'),
                },
                body: JSON.stringify({ status: status }),
            })
            .then(response => response.json())
            .then(data => {
                if (data.status === 'success') {
                    console.log('Statut mis à jour');
                }
            });
        });
    });

    // Initialisation de FullCalendar
    const calendarEl = document.getElementById('calendar');
    if (calendarEl) {
        const calendar = new FullCalendar.Calendar(calendarEl, {
            initialView: 'dayGridMonth',
            locale: 'fr',
            events: window.taskEvents || [],
            eventClick: function(info) {
                if (info.event.url) {
                    window.location.href = info.event.url;
                }
            }
        });
        calendar.render();
    }

    // Initialisation de Chart.js
    const taskChartEl = document.getElementById('taskChart');
    if (taskChartEl) {
        const taskStats = window.taskStats || [];
        const data = {
            todo: 0,
            in_progress: 0,
            done: 0
        };
        taskStats.forEach(stat => {
            data[stat.status] = stat.count;
        });
        const ctx = taskChartEl.getContext('2d');
        new Chart(ctx, {
            type: 'pie',
            data: {
                labels: ['À faire', 'En cours', 'Terminé'],
                datasets: [{
                    label: 'Statut des tâches',
                    data: [data.todo, data.in_progress, data.done],
                    backgroundColor: ['#60a5fa', '#f97316', '#22c55e'],
                    borderColor: ['#3b82f6', '#ea580c', '#16a34a'],
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { position: 'top' },
                    title: { display: true, text: 'Répartition des tâches par statut' }
                }
            }
        });
    }

    // Récupérer le token CSRF
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
});