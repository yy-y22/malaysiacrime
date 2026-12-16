{% load static %}// ----- crime marker icons (Leaflet version)
// Names are kept the same as the old Google Maps version, because
// each crime in the database stores the icon name (e.g. "GUN_ICON").
// Image URLs use the Django static tag so they follow STATIC_URL.

var G_DEFAULT_ICON = new L.Icon.Default();

var CRIME_ICON_URLS = {
    rempit: {image: "{% static 'images/icons/rempit/image.png' %}", shadow: "{% static 'images/icons/rempit/shadow.png' %}"},
    gun: {image: "{% static 'images/icons/gun/image.png' %}", shadow: "{% static 'images/icons/gun/shadow.png' %}"},
    skull: {image: "{% static 'images/icons/skull/image.png' %}", shadow: "{% static 'images/icons/skull/shadow.png' %}"},
    parang: {image: "{% static 'images/icons/parang/image.png' %}", shadow: "{% static 'images/icons/parang/shadow.png' %}"},
    rape: {image: "{% static 'images/icons/rape/image.png' %}", shadow: "{% static 'images/icons/rape/shadow.png' %}"}
};

function makeCrimeIcon(folder) {
    return L.icon({
        iconUrl:      CRIME_ICON_URLS[folder].image,
        shadowUrl:    CRIME_ICON_URLS[folder].shadow,
        iconSize:     [39, 39],
        shadowSize:   [59, 39],
        iconAnchor:   [20, 39],
        shadowAnchor: [20, 39],
        popupAnchor:  [0, -39]
    });
}

var REMPIT_ICON = makeCrimeIcon('rempit');
var GUN_ICON    = makeCrimeIcon('gun');
var SKULL_ICON  = makeCrimeIcon('skull');
var PARANG_ICON = makeCrimeIcon('parang');
var RAPE_ICON   = makeCrimeIcon('rape');
