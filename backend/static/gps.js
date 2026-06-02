function getLocation(callback){

    if(navigator.geolocation){

        navigator.geolocation.getCurrentPosition(pos => {

    fetch("/teacher/create_session", {
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body: JSON.stringify({
            class_name: class_name.value,
            token: localStorage.getItem("token"),
            lat: pos.coords.latitude,
            lng: pos.coords.longitude
        })
    })

});
    }
}