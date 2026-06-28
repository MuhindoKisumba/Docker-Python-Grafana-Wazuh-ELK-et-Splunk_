const socket = new WebSocket("ws://localhost:6789");

const map = L.map("map").setView([20, 0], 2);

L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png")
.addTo(map);

const markers = {};

socket.onmessage = function(event){

    const data = JSON.parse(event.data);

    const lat = Math.random()*140-70;
    const lng = Math.random()*360-180;

    const key = data.user_id;

    if(markers[key]){
        markers[key].setLatLng([lat,lng]);
    } else {
        markers[key] = L.circleMarker([lat,lng],{
            radius:8
        }).addTo(map);
    }

    markers[key].bindPopup(
        "User: " + data.user_id +
        "<br>Action: " + data.action +
        "<br>IP: " + data.ip
    );
};