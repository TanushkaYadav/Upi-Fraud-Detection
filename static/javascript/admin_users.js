document.addEventListener("DOMContentLoaded", function () {

    let chartType = 'bar';
    let chart;

    const ctx = document.getElementById('fraudChart');

    function renderChart(type) {

        if (chart) chart.destroy();

        chart = new Chart(ctx, {
            type: type,
            data: {
                labels: ['SAFE', 'RISKY', 'CANCELLED'],
                datasets: [{
                    data: [SAFE_COUNT, RISKY_COUNT, CANCEL_COUNT],
                    backgroundColor: [
                        '#28a745',
                        '#fd7e14',
                        '#dc3545'
                    ],
                    borderRadius: 6
                }]
            },
           options: {
                responsive: true,
                maintainAspectRatio: false,   // allows custom height
                animation: { duration: 1000 },

                plugins: {
                    legend: {
                        display: type === 'doughnut',
                        labels: {
                            color: '#ffffff',
                            font: {
                                size: 18
                            }
                        }
                    },

                    tooltip: {
                        enabled: true,
                        titleFont: {
                            size: 20
                        },
                        bodyFont: {
                            size: 20
                        },
                        padding: 14,
                        cornerRadius: 6
                    }
                },

                scales: {
                    x: {
                        ticks: {
                            color: '#ffffff',       // WHITE x-axis labels
                            font: {
                                size: 18
                            }
                        },
                        grid: {
                            color: 'rgba(15, 165, 225, 0.1)'
                        }
                    },
                    y: {
                        ticks: {
                            color: '#ffffff',       // WHITE y-axis labels
                            font: {
                                size: 18
                            }
                        },
                        grid: {
                            color: 'rgba(255,255,255,0.1)'
                        }
                    }
                }
            }


        });
    }

    renderChart(chartType);

    // Toggle Buttons
    document.getElementById("barBtn").onclick = () => {
        chartType = 'bar';
        renderChart(chartType);
    };

    document.getElementById("doughnutBtn").onclick = () => {
        chartType = 'doughnut';
        renderChart(chartType);
    };

    // Animated Counters
    document.querySelectorAll('.counter').forEach(counter => {
        const target = +counter.getAttribute('data-target');
        let count = 0;
        const increment = target / 60;

        const update = () => {
            if (count < target) {
                count += increment;
                counter.innerText = Math.floor(count);
                requestAnimationFrame(update);
            } else {
                counter.innerText = target;
            }
        };

        update();
    });

    // Export PDF
    // Export PDF
    // ================= EXPORT PDF =================
    // ================= EXPORT PDF =================
    document.getElementById("exportPdf").onclick = async () => {

        const { jsPDF } = window.jspdf;
        const pdf = new jsPDF();

        const pageWidth = pdf.internal.pageSize.getWidth();
        const pageHeight = pdf.internal.pageSize.getHeight();

        // ===== GLOBAL VALUES =====
        const safeCount = Number(window.SAFE_COUNT || 0);
        const riskyCount = Number(window.RISKY_COUNT || 0);
        const cancelCount = Number(window.CANCEL_COUNT || 0);
        const selectedUser = window.SELECTED_USER || "Overall System";

        const fromDate = (window.FROM_DATE && window.FROM_DATE !== "None")
            ? window.FROM_DATE
            : "All";

        const toDate = (window.TO_DATE && window.TO_DATE !== "None")
            ? window.TO_DATE
            : "All";

        const total = safeCount + riskyCount + cancelCount;

        const riskyPercent = total > 0
            ? ((riskyCount / total) * 100).toFixed(2)
            : 0;

        let riskLevel = "LOW";
        let riskColor = [25, 135, 84];

        if (riskyPercent > 30 && riskyPercent <= 60) {
            riskLevel = "MODERATE";
            riskColor = [255, 193, 7];
        }
        if (riskyPercent > 60) {
            riskLevel = "HIGH";
            riskColor = [220, 53, 69];
        }

        const logo = new Image();
        logo.src = "/static/images/logo.png";
        await new Promise(resolve => logo.onload = resolve);

        // =========================
        // PAGE 1
        // =========================

        // -------- Gradient Header Simulation --------
        for (let i = 0; i < 30; i++) {
            pdf.setFillColor(14 - i*0.2, 36 - i*0.3, 66 - i*0.5);
            pdf.rect(0, i, pageWidth, 1, "F");
        }

        pdf.setTextColor(255,255,255);
        pdf.setFontSize(18);
        pdf.setFont(undefined,"bold");
        pdf.text("Fraud Risk Assessment Report", 20, 18);

        pdf.addImage(logo, "PNG", pageWidth - 38, 5, 25, 20);

        // -------- Watermark --------
        pdf.setTextColor(230,230,230);
        pdf.setFontSize(60);
        pdf.text("CONFIDENTIAL", pageWidth/2, pageHeight/2, {
            angle: 45,
            align: "center"
        });

        pdf.setTextColor(0,0,0);
        pdf.setFontSize(11);
        pdf.setFont(undefined,"normal");

        pdf.text(`Customer Name: ${selectedUser}`, 20, 45);
        pdf.text(`Reporting Period: ${fromDate} to ${toDate}`, 20, 52);
        pdf.text(`Generated On: ${new Date().toLocaleString()}`, 20, 59);

        pdf.setFontSize(14);
        pdf.setFont(undefined,"bold");
        pdf.text("Transaction Summary", 20, 75);
        pdf.setFont(undefined,"normal");

        function drawKPI(x, y, title, value, color) {
            const width = 55;
            const height = 30;

            pdf.setFillColor(...color);
            pdf.roundedRect(x, y, width, height, 6, 6, "F");

            pdf.setTextColor(255,255,255);
            pdf.setFontSize(10);
            pdf.setFont(undefined,"bold");
            pdf.text(title, x + 8, y + 12);

            pdf.setFontSize(18);
            pdf.text(String(value), x + 8, y + 24);

            pdf.setFont(undefined,"normal");
            pdf.setTextColor(0,0,0);
        }

        drawKPI(20, 85, "SAFE", safeCount, [25,135,84]);
        drawKPI(85, 85, "RISKY", riskyCount, [255,140,0]);
        drawKPI(150, 85, "CANCELLED", cancelCount, [220,53,69]);

        pdf.setFontSize(12);
        pdf.text(`Fraud Risk Score: ${riskyPercent}%`, 20, 135);

        pdf.setFillColor(...riskColor);
        pdf.roundedRect(150, 125, 40, 15, 4,4,"F");

        pdf.setTextColor(255,255,255);
        pdf.setFontSize(10);
        pdf.text(riskLevel, 158, 135);

        pdf.setTextColor(0,0,0);

        // Chart
        pdf.setFontSize(14);
        pdf.setFont(undefined,"bold");
        pdf.text("Fraud Distribution Analysis", 20, 160);
        pdf.setFont(undefined,"normal");


        // ===== FORCE AXIS BLACK FOR PDF ONLY =====

        // Save original colors
        const originalXColor = chart.options.scales.x.ticks.color;
        const originalYColor = chart.options.scales.y.ticks.color;

        // Change to black
        chart.options.scales.x.ticks.color = '#000000';
        chart.options.scales.y.ticks.color = '#000000';

        // If doughnut legend visible, make legend black too
        if (chart.options.plugins.legend) {
            chart.options.plugins.legend.labels.color = '#000000';
        }

        chart.update();

        // Wait for chart to re-render
        await new Promise(resolve => setTimeout(resolve, 300));

        // Capture updated chart
        const canvas = document.getElementById("fraudChart");
        const imgData = canvas.toDataURL("image/png", 1.0);
        pdf.addImage(imgData, "PNG", 30, 170, 150, 75);

        // Restore original colors
        chart.options.scales.x.ticks.color = originalXColor;
        chart.options.scales.y.ticks.color = originalYColor;

        if (chart.options.plugins.legend) {
            chart.options.plugins.legend.labels.color = '#ffffff';
        }

        chart.update();




        pdf.setDrawColor(200);
        pdf.line(15, pageHeight-20, pageWidth-15, pageHeight-20);
        pdf.setFontSize(9);
        pdf.text("Confidential Banking Report – Internal Use Only", 15, pageHeight-12);
        pdf.text("Page 1 of 2", pageWidth-30, pageHeight-12);

        // =========================
        // PAGE 2
        // =========================

        pdf.addPage();

        // Watermark again
        pdf.setTextColor(240,240,240);
        pdf.setFontSize(60);
        pdf.text("SECURE DATA", pageWidth/2, pageHeight/2, {
            angle: 45,
            align: "center"
        });

        pdf.setTextColor(0,0,0);
        pdf.setFontSize(16);
        pdf.setFont(undefined,"bold");
        pdf.text("Detailed Risk Interpretation", 20, 30);
        pdf.setFont(undefined,"normal");

        pdf.setFontSize(12);
        pdf.text(`Total Transactions Reviewed: ${total}`, 20, 50);
        pdf.text(`Safe Transactions: ${safeCount}`, 20, 60);
        pdf.text(`Risky Transactions: ${riskyCount}`, 20, 70);
        pdf.text(`Cancelled Transactions: ${cancelCount}`, 20, 80);

        let interpretation =
            "Fraud levels remain within acceptable operational thresholds.";

        if (riskLevel === "MODERATE")
            interpretation =
            "Moderate anomaly levels detected. Manual verification advised.";

        if (riskLevel === "HIGH")
            interpretation =
            "High fraud probability detected. Immediate investigation required.";

        pdf.setFillColor(245,245,245);
        pdf.roundedRect(15, 95, 180, 40, 5,5,"F");

        pdf.text("Assessment:", 20, 110);
        pdf.text(interpretation, 20, 120);


        // -------- Digital Stamp Image --------
        const stampImg = new Image();
        stampImg.src = "/static/images/stamp.png";
        await new Promise(resolve => stampImg.onload = resolve);

        // Adjust size if needed
        pdf.addImage(stampImg, "PNG", 130, 140, 60, 60);


        pdf.setTextColor(0,0,0);
        pdf.setFontSize(11);
        pdf.text("Authorized By:", 20, 160);
        pdf.line(20, 170, 80, 170);
        pdf.text("Fraud Monitoring Officer", 20, 180);



        // -------- Bottom Document Image (Page 2) --------
        const docImg = new Image();
        docImg.src = "/static/images/document.png";
        await new Promise(resolve => docImg.onload = resolve);

        // Adjust size and position if needed
        pdf.addImage(docImg, "PNG", pageWidth/2 - 30, pageHeight - 100, 70, 100);




        pdf.setDrawColor(200);
        pdf.line(15, pageHeight-20, pageWidth-15, pageHeight-20);
        pdf.setFontSize(9);
        pdf.text("UPI Fraud Detection System – Secure Analytics Engine", 15, pageHeight-12);
        pdf.text("Page 2 of 2", pageWidth-30, pageHeight-12);

        const cleanUserName = selectedUser.replace(/\s+/g, "_");
        pdf.save(`${cleanUserName}_fraud_analytics.pdf`);
    };

});
