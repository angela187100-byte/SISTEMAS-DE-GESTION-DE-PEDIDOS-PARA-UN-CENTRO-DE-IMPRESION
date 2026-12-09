const API = "http://localhost:5000";
const token = localStorage.getItem("token");

if (!token && !window.location.pathname.includes("login")) {
    window.location.href = "/login";
}

function headers() {
    return {
        "Content-Type": "application/json",
        "Authorization": "Bearer " + localStorage.getItem("token")
    };
}

function cerrarSesion() {
    localStorage.removeItem("token");
    localStorage.removeItem("usuario");
    window.location.href = "/login";
}

async function cargarUsuario() {
    if (!token) return;
    try {
        const r = await fetch(API + "/api/me", { headers: headers() });
        if (r.ok) {
            const u = await r.json();
            const el = document.getElementById("usuarioActual");
            if (el) el.textContent = `${u.nombre} (${u.rol})`;
        }
    } catch (e) { console.error(e); }
}
cargarUsuario();