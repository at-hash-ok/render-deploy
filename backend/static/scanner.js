function startScanner(student_id){

    function onScanSuccess(decodedText){

    alert("QR Detected");

    navigator.geolocation.getCurrentPosition(

        pos => {

            alert("GPS Received");

            fetch("/student/mark", {
                method:"POST",
                headers:{
                    "Content-Type":"application/json"
                },
                body:JSON.stringify({
                    session_token: decodedText,
                    student_id: student_id,
                    latitude: pos.coords.latitude,
                    longitude: pos.coords.longitude
                })
            })
            .then(res => res.json())
            .then(data => {

                alert("Server Response: " + data.message);

                document.getElementById("msg").innerText =
                    data.message;
            })
            .catch(err => {

                console.log(err);
                alert("ERROR");
            });

        },

        err => {
            alert("GPS Permission Denied");
        }

    );
}

    let scanner = new Html5QrcodeScanner("reader", {
        fps: 10,
        qrbox: 250
    });

    scanner.render(onScanSuccess);
}