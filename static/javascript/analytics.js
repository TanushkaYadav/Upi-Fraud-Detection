let pieChart;
let barChart;

document.addEventListener("DOMContentLoaded", function(){

let safe = 0;
let risky = 0;
let cancelled = 0;

let amountData = {
SAFE:0,
RISKY:0,
CANCELLED:0
};

transactions.forEach(txn=>{

if(txn.status==="SAFE"){
safe++;
amountData.SAFE += txn.amount;
}

if(txn.status==="RISKY"){
risky++;
amountData.RISKY += txn.amount;
}

if(txn.status==="CANCELLED"){
cancelled++;
amountData.CANCELLED += txn.amount;
}

});

let total = safe + risky + cancelled;


/* KPI VALUES */

document.getElementById("totalTxn").innerText = total;
document.getElementById("safeTxn").innerText = safe;
document.getElementById("riskyTxn").innerText = risky;
document.getElementById("cancelTxn").innerText = cancelled;



/* PIE CHART */

pieChart = new Chart(document.getElementById("pieChart"),{

type:'pie',

data:{
labels:["SAFE","RISKY","CANCELLED"],

datasets:[{
data:[safe,risky,cancelled],

backgroundColor:[
"#27ae60",
"#f39c12",
"#e74c3c"
],

borderWidth:2
}]
},

options:{
responsive:true,
maintainAspectRatio:false,

layout:{
padding:30
},

animation:{
duration:1500
},

plugins:{

legend:{
position:"bottom",
labels:{
color:"white",
font:{
size:25
},
padding:25
}
},

tooltip:{
titleFont:{
size:22
},
bodyFont:{
size:30
}
}

}

}
});




/* BAR CHART */

barChart = new Chart(document.getElementById("barChart"), {

type: 'bar',

data: {
labels: ["SAFE","RISKY","CANCELLED"],

datasets:[{
label:"Transaction Count",
data:[safe,risky,cancelled],

backgroundColor:[
"#27ae60",
"#f39c12",
"#e74c3c"
],

borderRadius:10,
barThickness:120,
maxBarThickness:150
}]

},




options:{
responsive:true,
maintainAspectRatio:false,

animation:{
duration:1500
},

plugins:{
legend:{
labels:{
color:"white",
font:{
size:18,
weight:"bold"
},
padding:20
}
},

tooltip:{
titleFont:{
size:18
},
bodyFont:{
size:18
}
}

},

scales:{

y:{
beginAtZero:true,
ticks:{
color:"white",
font:{
size:27,
weight:"bold"
}
},

title:{
display:true,
text:"Transactions",
color:"#0fd69a",
font:{
size:27
}
}

},

x:{
ticks:{
color:"white",
font:{
size:25,
weight:"bold"
}
},

title:{
display:true,
text:"Status",
color:"#0fd69a",
font:{
size:25
}
}

}

}

}

});



/* SWITCH TO AMOUNT */

window.showAmount = function(){

barChart.data.datasets[0].label="Total Amount";

barChart.data.datasets[0].data=[
amountData.SAFE,
amountData.RISKY,
amountData.CANCELLED
];

barChart.update();

};


/* SWITCH TO COUNT */

window.showCount = function(){

barChart.data.datasets[0].label="Transaction Count";

barChart.data.datasets[0].data=[
safe,
risky,
cancelled
];

barChart.update();

};


});






/* EXPORT PDF */

function exportPDF(){





}