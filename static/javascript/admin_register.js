document.addEventListener("DOMContentLoaded", function () {
    const form = document.getElementById("registerForm");

    form.addEventListener("submit", function (e) {
        const name = form.name.value.trim();
        const email = form.email.value.trim();
        const mobile = form.mobile.value.trim();
        const zipcode = form.zipcode.value.trim();

        const nameRegex = /^[A-Za-z ]{2,}$/;
        const emailRegex = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
        const mobileRegex = /^[0-9]{8}$/;
        const zipRegex = /^[0-9]{5}$/;

        if (!nameRegex.test(name)) {
            alert("Name must contain only letters and spaces");
            e.preventDefault();
            form.classList.add("shake");
            return;
        }

        if (!emailRegex.test(email)) {
            alert("Enter valid email like yourname12@gmail.com");
            e.preventDefault();
            form.classList.add("shake");
            return;
        }

        if (!mobileRegex.test(mobile)) {
            alert("Enter mobile number");
            e.preventDefault();
            form.classList.add("shake");
            return;
        }

        if (zipcode && !zipRegex.test(zipcode)) {
            alert("Zipcode must be 5 digits");
            e.preventDefault();
            form.classList.add("shake");
            return;
        }

        // Prevent double submit
        const btn = form.querySelector("button[type='submit']");
        btn.disabled = true;
        btn.innerText = "Creating account...";
    });
});

window.onload = function () {
    const successAlert = document.querySelector(".alert.success");
    const modal = document.getElementById("successModal");

    if (successAlert && modal) {
        modal.classList.remove("hidden");
    }
};

function closeSuccessModal() {
    document.getElementById("successModal").classList.add("hidden");
}



document.addEventListener("DOMContentLoaded", function () {

    const cards = document.querySelectorAll(".feature-card");

    cards.forEach((card, index) => {

        card.classList.remove("active");

        setTimeout(() => {
            card.classList.add("active");
        }, index * 400);

    });

});
