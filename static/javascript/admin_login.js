window.onload = function () {
    const otpDiv = document.getElementById("otpData");

    if (otpDiv) {
        const otp = otpDiv.getAttribute("data-otp");

        if (otp) {
            document.getElementById("otpText").innerText = otp;
            document.getElementById("otpModal").style.display = "block";
            // restart timers for new OTP
            otpTime = 60;
            resendTime = 30;
            startOtpTimer();
        }
    }
};




function closeOtpModal() {
    document.getElementById("otpModal").style.display = "none";
    const otpInput = document.querySelector("input[name='otp']");
    if (otpInput) {
        otpInput.focus();
    }
}



let resendTime = 30;

let resendInterval;



// New

let otpTime = 60;
let otpInterval;

function startOtpTimer() {
    const timerBox = document.getElementById("otpTimerBox");
    const secondsText = document.getElementById("otpSeconds");
    const resendBtn = document.getElementById("resendBtn");

    if (!timerBox) return;

    timerBox.classList.remove("hidden");
    resendBtn.disabled = true;
    otpTime = 60;
    secondsText.innerText = otpTime;

    clearInterval(otpInterval);

    otpInterval = setInterval(() => {
        otpTime--;
        secondsText.innerText = otpTime;

        if (otpTime === 30) {
            resendBtn.disabled = false;
        }

        if (otpTime <= 0) {
            clearInterval(otpInterval);
        }
    }, 1000);
}




function startResendTimer() {
    const resendBtn = document.getElementById("resendBtn");

    resendInterval = setInterval(() => {
        resendTime--;
        resendBtn.innerText = `Resend OTP (${resendTime}s)`;

        if (resendTime <= 0) {
            clearInterval(resendInterval);
            resendBtn.innerText = "Resend OTP";
            resendBtn.disabled = false;
            resendBtn.classList.add("enabled");
        }
    }, 1000);
}


function resetOtpTimers() {
    clearInterval(otpInterval);
    clearInterval(resendInterval);

    otpTime = 60;
    resendTime = 30;

    const loginBtn = document.querySelector("button[value='login']");
    // const otpInput = document.querySelector("input[name='otp']");
    const resendBtn = document.getElementById("resendBtn");

    document.getElementById("otpCountdown").innerText =
        `OTP expires in ${otpTime}s`;

    // const resendBtn = document.getElementById("resendBtn");
    resendBtn.innerText = `Resend OTP (${resendTime}s)`;
    resendBtn.disabled = true;

    // Enable login again
    loginBtn.disabled = false;


    // Clear old OTP
    if (otpInput) {
        otpInput.value = "";
        otpInput.focus();
    }

    const otpInput = document.querySelector("input[name='otp']");
    if (otpInput) {
    otpInput.disabled = false;
    
    }

    document.querySelector("button[value='login']").disabled = false;


    startOtpTimer();
}


function shakeOtpInput() {
    const otpInput = document.querySelector("input[name='otp']");
    if (!otpInput) return;

    otpInput.classList.add("shake");
    otpInput.value = "";
    otpInput.focus();

    // Remove class after animation ends
    setTimeout(() => {
        otpInput.classList.remove("shake");
    }, 400);
}


// New
function showOtpResentToast() {
    const toast = document.getElementById("toast");
    if (!toast) return;

    toast.classList.remove("hidden");

    setTimeout(() => {
        toast.classList.add("hidden");
    }, 2500);
}

const cards = document.querySelectorAll(".feature-card");
let index = 0;

setInterval(() => {
    cards.forEach(c => c.classList.remove("active"));
    cards[index].classList.add("active");
    index = (index + 1) % cards.length;
}, 2500);