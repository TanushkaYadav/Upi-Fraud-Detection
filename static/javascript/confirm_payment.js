// Example: switch animation dynamically (future-ready)
// const animation = document.getElementById("riskAnimation");

// // If later you pass status via backend, you can do:
// // animation.setAttribute("src", "/static/lottie/safe.json");


// // Example: switch text dynamically (future-ready)
// const statusText = document.getElementById("statusText");

// document.addEventListener("DOMContentLoaded", function () {
//     const animation = document.getElementById("riskAnimation");
//     const status = animation.dataset.status;  // RISKY / SAFE

//     if (status === "SAFE") {
//         animation.setAttribute(
//             "src",
//             "/static/lottie/safe.json"
//         );
//     } 
//     else if (status === "RISKY") {
//         animation.setAttribute(
//             "src",
//             "/static/lottie/risky.json"
//         );
//     }
// });

// const riskText = document.getElementById("riskText");

// if (status === "SAFE") {
//     riskText.innerText = "This transaction is safe to proceed.";
//     riskText.style.color = "green";
// } else {
//     riskText.innerText = "This merchant is flagged for suspicious activity.";
//     riskText.style.color = "#d32f2f";
// }




document.addEventListener("DOMContentLoaded", function () {
    const animation = document.getElementById("riskAnimation");
    const riskText = document.getElementById("riskText");

    const status = animation.dataset.status; // SAFE / RISKY

    if (status === "SAFE") {
        animation.setAttribute("src", "/static/lottie/safe1.json");
        riskText.innerText = "This transaction is safe to proceed.";
        riskText.style.color = "green";
    } 
    else {
        animation.setAttribute("src", "/static/lottie/risky1.json");
        riskText.innerText = "This merchant is flagged for suspicious activity.";
        riskText.style.color = "#d32f2f";
    }
});


