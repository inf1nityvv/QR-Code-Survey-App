// Initializing event listeners when the page loads
document.addEventListener('DOMContentLoaded', () => {
    // Validating vote form to ensure a choice is selected
    const voteForm = document.getElementById('vote-form');
    if (voteForm) {
        voteForm.addEventListener('submit', (e) => {
            const vote = voteForm.querySelector('input[name="vote"]:checked');
            if (!vote) {
                e.preventDefault();
                alert('Please select Yes or No before submitting.');
            }
        });
    }

    // Updating results chart dynamically
    const barChart = document.getElementById('bar-chart');
    if (barChart) {
        const surveyId = window.location.pathname.split('/').pop();
        const refreshChart = async () => {
            try {
                const response = await fetch(`/results/${surveyId}`);
                const html = await response.text();
                const parser = new DOMParser();
                const doc = parser.parseFromString(html, 'text/html');
                const newYes = doc.querySelector('.yes-bar').textContent.replace('Yes: ', '');
                const newNo = doc.querySelector('.no-bar').textContent.replace('No: ', '');
                barChart.querySelector('.yes-bar').style.width = `${newYes * 10}px`;
                barChart.querySelector('.yes-bar').textContent = `Yes: ${newYes}`;
                barChart.querySelector('.no-bar').style.width = `${newNo * 10}px`;
                barChart.querySelector('.no-bar').textContent = `No: ${newNo}`;
            } catch (error) {
                console.error('Error refreshing chart:', error);
            }
        };
        setInterval(refreshChart, 5000); // Updating every 5 seconds
    }
});