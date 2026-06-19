document.addEventListener('DOMContentLoaded', () => {
    const statusDot  = document.getElementById('status-dot');
    const statusText = document.getElementById('status-text');
    const toast      = document.getElementById('toast');
    let toastTimer   = null;

    function showToast(message, duration = 2800) {
        toast.textContent = message;
        toast.classList.add('show');
        if (toastTimer) clearTimeout(toastTimer);
        toastTimer = setTimeout(() => toast.classList.remove('show'), duration);
    }

    async function toggleLed(button) {
        const color    = button.dataset.color;
        const newState = button.dataset.state === 'on' ? 'off' : 'on';

        button.disabled = true;

        try {
            const res = await fetch(`/api/led/${color}`, {
                method:  'POST',
                headers: { 'Content-Type': 'application/json' },
                body:    JSON.stringify({ state: newState }),
            });

            const data = await res.json();

            if (res.ok) {
                button.dataset.state = newState;
                button.setAttribute('aria-pressed', String(newState === 'on'));
                button.querySelector('.led-status').textContent = newState.toUpperCase();
                button.classList.toggle('active', newState === 'on');

                const label = color.charAt(0).toUpperCase() + color.slice(1);
                showToast(`${label} LED turned ${newState}`);
            } else {
                showToast(`Error: ${data.error || 'Unknown error'}`);
            }
        } catch {
            showToast('Connection error — is the Flask server running?');
        } finally {
            button.disabled = false;
        }
    }

    document.querySelectorAll('.led-btn').forEach(btn => {
        btn.addEventListener('click', () => toggleLed(btn));
    });

    async function pollStatus() {
        try {
            const res  = await fetch('/api/status');
            const data = await res.json();
            const ok   = data.arduino_connected;
            statusDot.classList.toggle('connected', ok);
            statusText.textContent = ok
                ? `Arduino connected on ${data.port}`
                : `Arduino not found on ${data.port}`;
        } catch {
            statusDot.classList.remove('connected');
            statusText.textContent = 'Server unreachable';
        }
    }

    pollStatus();
    setInterval(pollStatus, 5000);
});
