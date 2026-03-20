/**
 * Timer-Logik und Auto-Resize fuer Textareas.
 */

/**
 * Formatiert Sekunden als HH:MM:SS.
 */
function formatDuration(totalSeconds) {
    const s = Math.max(0, Math.floor(totalSeconds));
    const h = Math.floor(s / 3600);
    const m = Math.floor((s % 3600) / 60);
    const sec = s % 60;
    return String(h).padStart(2, '0') + ':' + String(m).padStart(2, '0') + ':' + String(sec).padStart(2, '0');
}

/**
 * Aktualisiert alle laufenden Timer.
 */
function updateTimers() {
    document.querySelectorAll('.timer-running[data-start]').forEach(function(el) {
        const startStr = el.getAttribute('data-start');
        const accumulated = parseInt(el.getAttribute('data-accumulated') || '0', 10);
        if (!startStr) {
            el.textContent = '--:--:--';
            return;
        }
        const startTime = new Date(startStr);
        if (isNaN(startTime.getTime())) {
            el.textContent = '--:--:--';
            return;
        }
        const now = new Date();
        const elapsed = Math.floor((now - startTime) / 1000) + accumulated;
        el.textContent = formatDuration(elapsed);
    });
}

/**
 * Passt die Hoehe einer Textarea automatisch an den Inhalt an.
 */
function autoResize(textarea) {
    textarea.style.height = 'auto';
    textarea.style.height = textarea.scrollHeight + 'px';
}

/**
 * Initialisierung bei Seitenladen.
 */
document.addEventListener('DOMContentLoaded', function() {
    // Timer starten
    updateTimers();
    setInterval(updateTimers, 1000);

    // Auto-resize fuer alle Textareas
    document.querySelectorAll('.auto-resize').forEach(function(ta) {
        autoResize(ta);
        ta.addEventListener('input', function() {
            autoResize(ta);
        });
    });
});
