// --- MAP LAYERS ---
var osmLayer = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; OpenStreetMap contributors'
});

var satelliteLayer = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
    attribution: 'Tiles &copy; Esri'
});

var googleHybrid = L.tileLayer('http://{s}.google.com/vt/lyrs=s,h&x={x}&y={y}&z={z}',{
    maxZoom: 20,
    subdomains:['mt0','mt1','mt2','mt3']
});

// Initialize Map
var map = L.map('map', {
    center: [41.2995, 69.2401],
    zoom: 13,
    layers: [osmLayer]
});

// Layer Control
var baseMaps = {
    "Standart (Xarita)": osmLayer,
    "Sputnik (Yo'ldosh)": satelliteLayer,
    "Gibrid (Google)": googleHybrid
};

L.control.layers(baseMaps).addTo(map);

var drawnItems = new L.FeatureGroup();
map.addLayer(drawnItems);

var drawControl = new L.Control.Draw({
    draw: {
        polygon: {
            allowIntersection: false,
            showArea: true,
            shapeOptions: { color: '#198754' }
        },
        marker: false,
        circle: false,
        circlemarker: false,
        polyline: false,
        rectangle: true
    },
    edit: {
        featureGroup: drawnItems,
        remove: true
    }
});
map.addControl(drawControl);

// --- GEOLOCATION BUTTON ---
var locateControl = L.Control.extend({
    options: { position: 'topleft' },
    onAdd: function (map) {
        var container = L.DomUtil.create('div', 'leaflet-bar leaflet-control leaflet-control-custom');
        container.style.backgroundColor = 'white';
        container.style.width = '34px';
        container.style.height = '34px';
        container.style.cursor = 'pointer';
        container.style.display = 'flex';
        container.style.justifyContent = 'center';
        container.style.alignItems = 'center';
        container.title = "Mening joylashuvim";

        var icon = L.DomUtil.create('i', 'fas fa-crosshairs', container);
        icon.style.fontSize = '18px';
        icon.style.color = '#333';

        container.onclick = function(){
            if (navigator.geolocation) {
                icon.className = 'fas fa-spinner fa-spin';
                navigator.geolocation.getCurrentPosition(function(position) {
                    var lat = position.coords.latitude;
                    var lng = position.coords.longitude;
                    map.setView([lat, lng], 16);
                    if (window.myLocationMarker) map.removeLayer(window.myLocationMarker);
                    window.myLocationMarker = L.marker([lat, lng]).addTo(map).bindPopup("Siz shu yerdasiz").openPopup();
                    icon.className = 'fas fa-crosshairs';
                }, function(error) {
                    alert("Joylashuvni aniqlab bo'lmadi.");
                    icon.className = 'fas fa-crosshairs';
                });
            } else {
                alert("Geolokatsiya qo'llab-quvvatlanmaydi.");
            }
        }
        return container;
    }
});
map.addControl(new locateControl());

var currentLayer = null;
var prices = {}; 

const API_URL = 'http://127.0.0.1:5000/api';

// Load Settings
fetch(`${API_URL}/settings`)
    .then(res => res.json())
    .then(data => {
        prices = data;
        document.getElementById('price-display-analysis').innerText = prices.price_analysis.toLocaleString();
        document.getElementById('price-display-monitoring').innerText = prices.price_monitoring.toLocaleString();
        document.getElementById('price-display-subscription').innerText = prices.subscription_price.toLocaleString();

        const subCard = document.getElementById('subscription-card');
        if (prices.subscription_active) {
            subCard.style.display = 'block';
            const subList = document.getElementById('subscription-features-list');
            if(subList && prices.subscription_features) {
                subList.innerHTML = '';
                prices.subscription_features.forEach(feature => {
                    subList.innerHTML += `<li><i class="fas fa-check text-success me-2"></i> ${feature}</li>`;
                });
            }
        } else {
            subCard.style.display = 'none';
        }

        const select = document.getElementById('service-type');
        select.innerHTML = `
            <option value="analysis">AI Tahlil (${prices.price_analysis.toLocaleString()} so'm/ga)</option>
            <option value="spraying">O'g'it sepish (${prices.price_spraying.toLocaleString()} so'm/ga)</option>
            <option value="monitoring">Monitoring (${prices.price_monitoring.toLocaleString()} so'm/ga)</option>
        `;
    });

// Load Drones
fetch(`${API_URL}/drones`)
    .then(res => res.json())
    .then(drones => {
        const container = document.getElementById('drones-display-list');
        container.innerHTML = '';
        if (drones.length === 0) {
            container.innerHTML = '<p class="text-center text-muted">Hozircha dronlar mavjud emas.</p>';
            return;
        }
        drones.forEach(drone => {
            const images = [
                'https://images.unsplash.com/photo-1579829366248-204fe8413f31?ixlib=rb-1.2.1&auto=format&fit=crop&w=800&q=80',
                'https://images.unsplash.com/photo-1508614589041-895b8cba7e32?ixlib=rb-1.2.1&auto=format&fit=crop&w=800&q=80',
                'https://images.unsplash.com/photo-1473968512647-3e447244af8f?ixlib=rb-1.2.1&auto=format&fit=crop&w=800&q=80'
            ];
            const randomImg = images[Math.floor(Math.random() * images.length)];
            const aiBadge = drone.has_ai ? '<span class="badge bg-success"><i class="fas fa-brain"></i> AI Mavjud</span>' : '<span class="badge bg-secondary">AI Yo\'q</span>';
            
            container.innerHTML += `
                <div class="col-md-4">
                    <div class="card hover-card h-100">
                        <img src="${randomImg}" class="card-img-top" alt="${drone.name}">
                        <div class="card-body">
                            <h5 class="card-title fw-bold">${drone.name}</h5>
                            <p class="card-text text-muted">${drone.model}</p>
                            <div class="mb-3">${aiBadge}</div>
                            <p class="small text-muted"><i class="fas fa-map-marker-alt"></i> Joylashuv: ${drone.location}</p>
                        </div>
                    </div>
                </div>
            `;
        });
    });

map.on(L.Draw.Event.CREATED, function (e) {
    if (currentLayer) drawnItems.removeLayer(currentLayer);
    var layer = e.layer;
    currentLayer = layer;
    drawnItems.addLayer(layer);
    calculateArea(layer);
});

map.on(L.Draw.Event.DELETED, function(e) {
    currentLayer = null;
    document.getElementById('area-size').innerText = "0";
    document.getElementById('total-price').innerText = "0";
});

// --- ANIQLIK BILAN HISOBLASH ---
function calculateGeodesicArea(latLngs) {
    var pointsCount = latLngs.length,
        area = 0.0,
        d2r = Math.PI / 180,
        p1, p2;

    if (pointsCount > 2) {
        for (var i = 0; i < pointsCount; i++) {
            p1 = latLngs[i];
            p2 = latLngs[(i + 1) % pointsCount];
            area += ((p2.lng - p1.lng) * d2r) *
                    (2 + Math.sin(p1.lat * d2r) + Math.sin(p2.lat * d2r));
        }
        area = area * 6378137.0 * 6378137.0 / 2.0;
    }
    return Math.abs(area);
}

function calculateArea(layer) {
    // Polygon yoki Rectangle ekanligini tekshiramiz
    var latlngs = layer.getLatLngs()[0];
    
    // Kvadrat metrda hisoblash
    var areaSqM = calculateGeodesicArea(latlngs);
    
    // Gektarga o'tkazish (1 ga = 10,000 m2)
    var areaHa = (areaSqM / 10000).toFixed(4); // 4 xona aniqlikda
    
    // Minimal maydon (masalan 0.01 ga)
    if (areaHa < 0.0001) areaHa = 0;

    // Ekranga chiqarish (2 xona aniqlikda)
    document.getElementById('area-size').innerText = parseFloat(areaHa).toFixed(2);
    calculatePrice(areaHa);
}

function calculatePrice(area) {
    var serviceType = document.getElementById('service-type').value;
    var rate = 100000; 
    
    if (serviceType === 'analysis') rate = prices.price_analysis;
    if (serviceType === 'spraying') rate = prices.price_spraying;
    if (serviceType === 'monitoring') rate = prices.price_monitoring;
    
    var price = Math.round(area * rate);
    document.getElementById('total-price').innerText = price.toLocaleString();
}

document.getElementById('service-type').addEventListener('change', function() {
    var area = parseFloat(document.getElementById('area-size').innerText);
    if (area > 0) calculatePrice(area);
});

document.getElementById('order-form').addEventListener('submit', function(e) {
    e.preventDefault();
    const user = JSON.parse(localStorage.getItem('user'));
    if (!user) {
        alert("Buyurtma berish uchun avval tizimga kiring!");
        window.location.href = 'login.html';
        return;
    }
    if (!currentLayer) {
        alert("Iltimos, xaritada hududni belgilang!");
        return;
    }

    var orderData = {
        fullname: document.getElementById('fullname').value,
        phone: document.getElementById('phone').value,
        service: document.getElementById('service-type').value,
        area: document.getElementById('area-size').innerText,
        price: document.getElementById('total-price').innerText,
        coordinates: currentLayer.getLatLngs()
    };

    fetch(`${API_URL}/orders`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(orderData),
    })
    .then(response => response.json())
    .then(data => {
        alert("Buyurtma qabul qilindi! ID: " + data.order_id);
        window.location.reload();
    })
    .catch((error) => {
        console.error('Error:', error);
        alert("Xatolik yuz berdi!");
    });
});
