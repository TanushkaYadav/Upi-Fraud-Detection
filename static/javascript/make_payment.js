

// Update based on backend risk level
if (riskLevelFromBackend === "RISKY") {
    setRiskAnimation("RISKY");
}


function setRiskAnimation(riskLevel) {
    const animation = document.getElementById("riskAnimation");

    if (!animation) return;

    if (riskLevel === "RISKY") {
        animation.setAttribute(
            "src",
            "https://assets2.lottiefiles.com/packages/lf20_kuhijlvx.json"
        );
        animation.setAttribute("speed", "1.2");
    } else {
        animation.setAttribute(
            "src",
            "https://assets10.lottiefiles.com/packages/lf20_j1adxtyb.json"
        );
        animation.setAttribute("speed", "1");
    }
}

// default
setRiskAnimation("LOW");




let qrScanner;

function startScanner() {

    // ✅ ADD THIS LINE HERE (FIRST LINE)
    if (qrScanner) {
        stopScanner();
    }

    document.getElementById("qr-scanner").style.display = "block";

    qrScanner = new Html5Qrcode("reader");

    qrScanner.start(
        { facingMode: "environment" },
        {
            fps: 10,
            qrbox: 250
        },
        (decodedText) => {
            console.log("QR Data:", decodedText);

            let upiMatch = decodedText.match(/pa=([^&]+)/);

            if (upiMatch) {
                document.getElementById("receiver_upi").value = upiMatch[1];
            } else {
                document.getElementById("receiver_upi").value = decodedText;
            }

            stopScanner();
        }
    ).catch(err => {
        console.error("Scanner error:", err);
    });
}


function stopScanner() {
    const scannerDiv = document.getElementById("qr-scanner");

    if (qrScanner) {
        qrScanner.stop()
            .then(() => {
                return qrScanner.clear();
            })
            .then(() => {
                qrScanner = null;
                scannerDiv.style.display = "none";
            })
            .catch(err => {
                console.warn("Stop failed:", err);
                scannerDiv.style.display = "none";
                qrScanner = null;
            });
    } else {
        scannerDiv.style.display = "none";
    }
}



function scanFromImage(event) {
    const file = event.target.files[0];
    if (!file) return;

    const html5QrCode = new Html5Qrcode(/* temporary instance */ "temp-reader");

    html5QrCode.scanFile(file, true)
        .then(decodedText => {
            console.log("QR from image:", decodedText);

            let upiMatch = decodedText.match(/pa=([^&]+)/);

            if (upiMatch) {
                document.getElementById("receiver_upi").value = upiMatch[1];
            } else {
                document.getElementById("receiver_upi").value = decodedText;
            }

            // ✅ ADD THIS LINE (VERY IMPORTANT)
            event.target.value = "";
        })
        .catch(err => {
            alert("QR not detected. Try a clear image.");
            console.error("Image scan error:", err);

            // ✅ ALSO RESET HERE
            event.target.value = "";
        });
}