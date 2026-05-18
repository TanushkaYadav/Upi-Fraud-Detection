document.addEventListener("DOMContentLoaded", function () {


    // ✅ LOTTIE SHOW/HIDE LOGIC (ADD HERE)
    const lottieSection = document.getElementById("lottieSection");
    const tableCard = document.querySelector(".table-card");




    // ✅ TYPING EFFECT
    const typingElement = document.querySelector(".typing-text");

    if (typingElement) {

        const messages = [
            "⚡ Real-time Fraud Detection",
            "🛡️ Secure Banking Transactions",
            "📊 Smart Risk Analysis Engine",
            "🔍 Monitor SAFE, RISKY & CANCELLED Transactions"
        ];

        let msgIndex = 0;
        let charIndex = 0;

        function typeEffect() {

            const currentMsg = messages[msgIndex];

            if (charIndex < currentMsg.length) {

                typingElement.innerHTML += currentMsg.charAt(charIndex);
                charIndex++;

                setTimeout(typeEffect, 50);

            } else {

                typingElement.innerHTML += "<br>";
                msgIndex++;
                charIndex = 0;

                // 🔁 If all messages done → restart
                if (msgIndex >= messages.length) {
                    setTimeout(() => {
                        typingElement.innerHTML = "";   // clear
                        msgIndex = 0;
                        typeEffect();                  // restart
                    }, 2000);
                } else {
                    setTimeout(typeEffect, 500);
                }
            }
        }

        typeEffect();
    }




    let currentPage = 1;
    const rowsPerPage = 8;

    const table = document.getElementById("historyTable");
    if (!table) return;

    const allRows = Array.from(table.querySelectorAll("tr")).slice(1);

    // ================= INIT =================
    allRows.forEach(row => row.dataset.visible = "true");

    function getFilteredRows() {
        return allRows.filter(r => r.dataset.visible !== "false");
    }

    // ================= FILTER =================
    document.querySelectorAll(".filter-btn").forEach(btn => {
        btn.addEventListener("click", () => {

            if (!btn.dataset.filter) return;

            document.querySelectorAll(".filter-btn")
                .forEach(b => b.classList.remove("active"));

            btn.classList.add("active");

            const filter = btn.dataset.filter;

            allRows.forEach(row => {
                const status = row.children[4].innerText.trim();
                row.dataset.visible =
                    (filter === "ALL" || status === filter) ? "true" : "false";
            });

            currentPage = 1;
            renderPage();
        });
    });



    // ================= DATE FILTER =================
    document.getElementById("applyDate").onclick = () => {
        const from = document.getElementById("fromDate").value;
        const to = document.getElementById("toDate").value;

        allRows.forEach(row => {
            const date = row.children[5].innerText.trim();

            let show = true;
            if (from) show = show && date >= from;
            if (to) show = show && date <= to;

            row.dataset.visible = show ? "true" : "false";
        });

        currentPage = 1;
        renderPage();
    };



    // ================= CSV EXPORT =================
    document.getElementById("exportCSV").onclick = () => {

        const rows = getFilteredRows();

        let csv = "ID,Sender,Merchant,Amount,Status,Date\n";

        rows.forEach(row => {
            const cols = Array.from(row.children).map(td =>
                td.innerText.replace("₹", "").replace("#", "")
            );
            csv += cols.join(",") + "\n";
        });

        const sender = rows.length ? rows[0].children[1].innerText : "user";

        downloadFile(csv, sender + ".csv", "text/csv");
    };



    // ================= PDF EXPORT =================
    document.getElementById("exportPDF").onclick = async () => {

        const { jsPDF } = window.jspdf;
        const doc = new jsPDF();

        const rows = getFilteredRows();
        const sender = rows.length ? rows[0].children[1].innerText : "user";

        // LOAD IMAGES
        const logo = await loadImage("/static/images/logo.png");
        const stamp = await loadImage("/static/images/stamp.png");
        const documentStamp = await loadImage("/static/images/document.png");

        // HEADER
        doc.addImage(logo, "PNG", 10, 10, 25, 25);
        doc.setFontSize(16);
        doc.text("BANK TRANSACTION REPORT", 50, 18);

        doc.setFontSize(10);
        doc.text("Generated Date: " + new Date().toISOString().split("T")[0], 50, 25);

        let startY = 40;

        // USER DETAILS
        const userCard = document.querySelector(".user-card");
        if (userCard) {
            doc.setFontSize(12);
            doc.text("USER DETAILS:", 10, startY);
            startY += 6;

            userCard.querySelectorAll("p").forEach(p => {
                doc.text(p.innerText, 10, startY);
                startY += 6;
            });
        }

        startY += 5;

        // TABLE DATA
        const tableColumn = ["ID", "Sender", "Merchant", "Amount", "Status", "Date"];
        const tableRows = [];

        rows.forEach(row => {
            const cols = row.children;

            tableRows.push([
                cols[0].innerText.replace("#",""),
                cols[1].innerText,
                cols[2].innerText,
                cols[3].innerText.replace("₹", "").trim(), // ✅ FIXED AMOUNT
                cols[4].innerText,
                cols[5].innerText
            ]);
        });

        // AUTO TABLE (MAIN FIX 🔥)
        doc.autoTable({
            head: [tableColumn],
            body: tableRows,
            startY: startY,
            theme: "grid",

            styles: {
                fontSize: 9,       // record font size
                cellPadding: 4,
                textColor: [0, 0, 0],
                halign: "center"   // center align text
            },

            headStyles: {
                fillColor: [0, 0, 0],
                textColor: 255,
                fontSize: 10,
                halign: "center"
            },

            alternateRowStyles: {
                fillColor: [230, 230, 230]   // light grey rows
            }
        });



        

        // GET FINAL Y POSITION
        let finalY = doc.lastAutoTable.finalY + 10;

        // STAMP
        doc.addImage(stamp, "PNG", 140, finalY, 40, 40);

        // SIGNATURE
        doc.text("Authorized Signature", 140, finalY + 45);
        doc.line(140, finalY + 47, 190, finalY + 47);

        // doc.addImage(documentStamp, "PNG", 80, finalY, 60, 70);

        doc.save(sender + ".pdf");
    };

    

    function loadImage(url) {
        return new Promise(resolve => {
            const img = new Image();
            img.crossOrigin = "Anonymous";
            img.onload = () => {
                const canvas = document.createElement("canvas");
                canvas.width = img.width;
                canvas.height = img.height;
                const ctx = canvas.getContext("2d");
                ctx.drawImage(img, 0, 0);
                resolve(canvas.toDataURL("image/png"));
            };
            img.src = url;
        });
    }

    function downloadFile(data, filename, type) {
        const blob = new Blob([data], { type: type });
        const link = document.createElement("a");
        link.href = URL.createObjectURL(blob);
        link.download = filename;
        link.click();
    }













    // ================= PAGINATION =================
    function renderPage() {
        const rows = getFilteredRows();

        const start = (currentPage - 1) * rowsPerPage;
        const end = start + rowsPerPage;

        allRows.forEach(row => row.style.display = "none");

        rows.slice(start, end).forEach(row => {
            row.style.display = "";
        });

        document.getElementById("pageInfo").innerText =
            `Page ${currentPage} / ${Math.ceil(rows.length / rowsPerPage) || 1}`;

        // ✅ ADD THIS BLOCK HERE (LOTTIE CONTROL)
        if (lottieSection) {
            lottieSection.style.display = rows.length > 0 ? "none" : "flex";
        }
  
    }

    document.getElementById("prevPage").onclick = () => {
        if (currentPage > 1) {
            currentPage--;
            renderPage();
        }
    };

    document.getElementById("nextPage").onclick = () => {
        if (currentPage < Math.ceil(getFilteredRows().length / rowsPerPage)) {
            currentPage++;
            renderPage();
        }
    };

    // ================= MODAL =================
    const modal = document.getElementById("txnModal");
    const closeBtn = document.querySelector(".modal-close");

    allRows.forEach(row => {
        row.addEventListener("click", () => {
            const cols = row.children;

            document.getElementById("m-id").innerText = cols[0].innerText;
            document.getElementById("m-sender").innerText = cols[1].innerText;
            document.getElementById("m-merchant").innerText = cols[2].innerText;
            document.getElementById("m-amount").innerText =
                cols[3].innerText.replace("₹", "");
            document.getElementById("m-status").innerText = cols[4].innerText;
            document.getElementById("m-date").innerText = cols[5].innerText;

            modal.classList.add("active");
            
        });
    });

    closeBtn.onclick = () => modal.classList.remove("active");

    modal.onclick = (e) => {
        if (e.target === modal) modal.classList.remove("active");
    };

    renderPage();
});


