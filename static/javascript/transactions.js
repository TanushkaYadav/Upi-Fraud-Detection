

// Export CSV
document.getElementById("exportCSV").addEventListener("click", () => {
    let csv = "ID,Merchant,Amount,Status,Date\n";
    const rows = document.querySelectorAll("table tr");

    rows.forEach((row, index) => {
        if (index === 0 || row.style.display === "none") return;

        const cols = row.querySelectorAll("td");
        const data = Array.from(cols).map(td =>
            td.innerText.replace("₹", "").replace("#", "")
        );
        csv += data.join(",") + "\n";
    });

    const blob = new Blob([csv], { type: "text/csv" });
    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = "yourtransactions.csv";
    link.click();
});





console.log("✅ transactions.js loaded");

document.addEventListener("DOMContentLoaded", function () {

    /* ================= LOTTIE ================= */
    const container = document.getElementById("transactionLottie");
    if (container) {
        lottie.loadAnimation({
            container: container,
            renderer: "svg",
            loop: true,
            autoplay: true,
            path: "/static/lottie/transactions.json"
        });
    }

    /* ================= FILTER ================= */
    const filterButtons = document.querySelectorAll(".filter-btn");
    const rows = document.querySelectorAll(".table-card table tr");

    filterButtons.forEach(btn => {
        btn.addEventListener("click", () => {
            filterButtons.forEach(b => b.classList.remove("active"));
            btn.classList.add("active");

            const filter = btn.dataset.filter;

            rows.forEach((row, index) => {
                if (index === 0) return;

                const statusCell = row.querySelector("td:nth-child(4)");
                if (!statusCell) return;

                const statusText = statusCell.textContent.trim();
                row.style.display =
                    filter === "ALL" || statusText.includes(filter)
                        ? ""
                        : "none";
            });

            currentPage = 1;
            renderPage();

        });
    });


     /*================= DATE FILTER ================= */

    document.getElementById("applyDate").addEventListener("click", () => {
        const from = document.getElementById("fromDate").value;
        const to = document.getElementById("toDate").value;

        const rows = document.querySelectorAll(".table-card table tr");

        rows.forEach((row, index) => {
            if (index === 0) return;

            const dateCell = row.querySelector("td:nth-child(5)");
            if (!dateCell) return;

            // 🔥 FIX: Convert "2026-02-01 17:56:16" → "2026-02-01T17:56:16"
            const rawDate = dateCell.innerText.trim();
            const formattedDate = rawDate.replace(" ", "T");
            const rowDate = new Date(formattedDate);

            let show = true;

            if (from) {
                show = show && rowDate >= new Date(from + "T00:00:00");
            }

            if (to) {
                show = show && rowDate <= new Date(to + "T23:59:59");
            }

            row.style.display = show ? "" : "none";
        });

        currentPage = 1;
        renderPage();
    });















    /* ================= MODAL ================= */
    const modal = document.getElementById("txnModal");
    const closeBtn = document.querySelector(".modal-close");

    document.querySelectorAll(".table-card table tr").forEach((row, index) => {
        if (index === 0) return;

        row.addEventListener("click", () => {
            const cols = row.querySelectorAll("td");

            document.getElementById("m-id").innerText = cols[0].innerText;
            document.getElementById("m-merchant").innerText = cols[1].innerText;
            document.getElementById("m-amount").innerText =
                cols[2].innerText.replace("₹", "");
            const statusEl = document.getElementById("m-status");
            const statusText = cols[3].innerText.replace("⚠️","").replace("✅","").replace("❌","").trim();

            statusEl.innerText = statusText;
            statusEl.className = `status-badge ${statusText}`;

            document.getElementById("m-date").innerText = cols[4].innerText;

            modal.classList.add("active");
        });
    });


    closeBtn.addEventListener("click", () => {
        modal.classList.remove("active");
    });

    modal.addEventListener("click", (e) => {
        if (e.target === modal) modal.classList.remove("active");
    });

    document.addEventListener("keydown", (e) => {
        if (e.key === "Escape") modal.classList.remove("active");
    });



    /* ================= MERCHANT GROUPING ================= */
    const table = document.querySelector(".table-card table");
    let lastMerchant = "";

    document.querySelectorAll(".table-card table tr").forEach((row, index) => {
        if (index === 0) return;

        const merchant = row.children[1].innerText;

        if (merchant !== lastMerchant) {
            const groupRow = document.createElement("tr");
            groupRow.classList.add("group-row");
            groupRow.innerHTML = `
                <td colspan="5" style="
                    background:#f1f5f9;
                    font-weight:bold;
                    padding:10px;
                ">
                    🏪 ${merchant}
                </td>
            `;
            table.insertBefore(groupRow, row);
            lastMerchant = merchant;
        }
    });



    /* ================= PAGINATION ================= */
    const rowsPerPage = 10;   // ✅ 10 records per page
    let currentPage = 1;

    function getVisibleRows() {
        return Array.from(
            document.querySelectorAll(".table-card table tr")
        ).slice(1).filter(row => {
            return row.style.display !== "none" && !row.classList.contains("group-row");
        });
    }

    const pageInfo = document.getElementById("pageInfo");

    function renderPage() {
        const rows = getVisibleRows();

        const start = (currentPage - 1) * rowsPerPage;
        const end = start + rowsPerPage;

        rows.forEach((row, i) => {
            row.style.display = (i >= start && i < end) ? "" : "none";
        });

        pageInfo.innerText = `Page ${currentPage} / ${Math.ceil(rows.length / rowsPerPage)}`;

    }

    document.getElementById("prevPage").onclick = () => {
        if (currentPage > 1) {
            currentPage--;
            renderPage();
        }
    };

    document.getElementById("nextPage").onclick = () => {
        if (currentPage < Math.ceil(getVisibleRows().length / rowsPerPage)) {
            currentPage++;
            renderPage();
        }
    };

    renderPage();

});










































// console.log("✅ transactions.js loaded");

// document.addEventListener("DOMContentLoaded", function () {

//     /* ================= LOTTIE ================= */
//     const container = document.getElementById("transactionLottie");
//     if (container) {
//         lottie.loadAnimation({
//             container,
//             renderer: "svg",
//             loop: true,
//             autoplay: true,
//             path: "/static/lottie/transactions.json"
//         });
//     }

//     /* ================= FILTER ================= */
//     const filterButtons = document.querySelectorAll(".filter-btn");
//     const table = document.querySelector(".table-card table");

//     filterButtons.forEach(btn => {
//         btn.addEventListener("click", () => {
//             filterButtons.forEach(b => b.classList.remove("active"));
//             btn.classList.add("active");

//             const filter = btn.dataset.filter;

//             document.querySelectorAll(".data-row").forEach(row => {
//                 const statusText = row.children[3].innerText;
//                 row.style.display =
//                     filter === "ALL" || statusText.includes(filter)
//                         ? ""
//                         : "none";
//             });

//             currentPage = 1;
//             renderPage();
//         });
//     });

//     /* ================= MODAL ================= */
//     const modal = document.getElementById("txnModal");
//     const closeBtn = document.querySelector(".modal-close");

//     document.querySelectorAll(".data-row").forEach(row => {
//         row.addEventListener("click", () => {
//             const cols = row.children;

//             document.getElementById("m-id").innerText = cols[0].innerText;
//             document.getElementById("m-merchant").innerText = cols[1].innerText;
//             document.getElementById("m-amount").innerText =
//                 cols[2].innerText.replace("₹", "");

//             const statusText = cols[3].innerText.replace(/[⚠️✅❌]/g, "").trim();
//             const statusEl = document.getElementById("m-status");
//             statusEl.innerText = statusText;
//             statusEl.className = `status-badge ${statusText.toLowerCase()}`;

//             document.getElementById("m-date").innerText = cols[4].innerText;

//             modal.classList.add("active");
//         });
//     });

//     closeBtn.onclick = () => modal.classList.remove("active");
//     modal.onclick = e => e.target === modal && modal.classList.remove("active");

//     document.addEventListener("keydown", e => {
//         if (e.key === "Escape") modal.classList.remove("active");
//     });

//     /* ================= MERCHANT GROUPING ================= */
//     let lastMerchant = "";
//     document.querySelectorAll(".data-row").forEach(row => {
//         const merchant = row.children[1].innerText;

//         if (merchant !== lastMerchant) {
//             const groupRow = document.createElement("tr");
//             groupRow.className = "group-row";
//             groupRow.innerHTML = `
//                 <td colspan="5">🏪 ${merchant}</td>
//             `;
//             table.insertBefore(groupRow, row);
//             lastMerchant = merchant;
//         }
//     });

//     /* ================= PAGINATION ================= */
//     const rowsPerPage = 10;
//     let currentPage = 1;

//     const dataRows = Array.from(
//         document.querySelectorAll(".data-row")
//     );

//     const pageInfo = document.getElementById("pageInfo");

//     function renderPage() {
//         const start = (currentPage - 1) * rowsPerPage;
//         const end = start + rowsPerPage;

//         dataRows.forEach((row, index) => {
//             row.style.display =
//                 index >= start && index < end ? "" : "none";
//         });

//         pageInfo.innerText =
//             `Page ${currentPage} of ${Math.ceil(dataRows.length / rowsPerPage)}`;
//     }

//     document.getElementById("prevPage").onclick = () => {
//         if (currentPage > 1) {
//             currentPage--;
//             renderPage();
//         }
//     };

//     document.getElementById("nextPage").onclick = () => {
//         if (currentPage < Math.ceil(dataRows.length / rowsPerPage)) {
//             currentPage++;
//             renderPage();
//         }
//     };

//     renderPage();
// });






