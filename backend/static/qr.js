let sessionId = null;

function initQR(id){
    sessionId = id;

    console.log("INIT QR:", sessionId);

    generateQR();

    setInterval(generateQR, 1000);
}

function generateQR(){

    if(!sessionId) return;

    let canvas = document.getElementById("qr");

    if(!canvas){
        console.log("Canvas not found");
        return;
    }

    let timeWindow = Math.floor(Date.now() / 30000);
    let qrData = "TEST_SESSION|" + sessionId;
    QRCode.toCanvas(canvas, qrData, function (err) {
        if (err) {
            console.log("QR ERROR:", err);
        } else {
            console.log("QR OK");
        }
    });
}


.then(data => {

        console.log("Response:", data);



        document.getElementById("msg").innerText = data.message;



        if(data.message === "login success"){

            window.location.href = "/admin/teacher/dashbooard";

        }

    })

    <form method="POST" action="/admin/update-profile" enctype="multipart/form-data">