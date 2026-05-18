const cards = document.querySelectorAll(".feature-card");
let index = 0;

setInterval(() => {
    cards.forEach(c => c.classList.remove("active"));
    cards[index].classList.add("active");
    index = (index + 1) % cards.length;
}, 2500);

function closeFlashModal() {
    const modal = document.querySelector(".flash-modal-overlay");
    if (modal) modal.remove();
}


// Merchant onboarding animation
lottie.loadAnimation({
    container: document.getElementById("merchantAnimation"),
    renderer: "svg",
    loop: true,
    autoplay: true,
    path: "/static/lottie/merchant_animation.json"
    // Secure Payments animation
    // path: "/static/lottie/secure_payment.json"
    // Success / Setup Complete animation
    // path: "/static/lottie/success.json"
    

});
