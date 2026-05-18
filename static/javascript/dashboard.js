// Animated counters
document.querySelectorAll('.stat-count').forEach(counter => {
    const target = +counter.dataset.target;
    let current = 0;

    const increment = Math.max(1, Math.ceil(target / 30));

    const update = () => {
        current += increment;
        if (current >= target) {
            counter.textContent = target;
        } else {
            counter.textContent = current;
            requestAnimationFrame(update);
        }
    };

    update();
});

const counter = document.getElementById("txnCount");

if (counter && !counter.dataset.done) {
    counter.dataset.done = "true";

    const target = parseInt(counter.textContent);
    let current = 0;

    const step = Math.ceil(target / 40);

    const timer = setInterval(() => {
        current += step;
        if (current >= target) {
            counter.textContent = target;
            clearInterval(timer);
        } else {
            counter.textContent = current;
        }
    }, 30);
}



function closeFlashModal() {
    const modal = document.getElementById("flashModal");
    modal.style.animation = "fadeOut 0.3s ease forwards";
    setTimeout(() => modal.remove(), 300);
}

document.addEventListener("DOMContentLoaded", () => {
    const modal = document.getElementById("safeModal");
    const closeBtn = document.getElementById("closeSafeModal");

    if (modal && closeBtn) {
        closeBtn.addEventListener("click", () => {
            modal.style.display = "none";
        });
    }
});



