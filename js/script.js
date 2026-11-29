/* =========================================
   LÚA MILANO - SCRIPT MINIMALISTA
   ========================================= */

// 1. COUNTDOWN (solo si existe el elemento)
const countdownEl = document.getElementById('countdown');
if (countdownEl) {
    let hours = 47;
    setInterval(() => {
        hours = hours > 0 ? hours - 1 : 47;
        countdownEl.textContent = hours;
    }, 3600000);
}

// 2. FORMULARIO (solo si existe)
const form = document.getElementById('asesoriaForm');
if (form) {
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const btn = form.querySelector('.btn-submit');
        const originalText = btn.textContent;
        btn.textContent = 'Enviando...';
        btn.disabled = true;

        const formData = {
            nombre: document.getElementById('nombre').value,
            email: document.getElementById('email').value,
            telefono: document.getElementById('telefono').value,
            mensaje: document.getElementById('mensaje').value
        };

        try {
            const response = await fetch('/api/leads', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(formData)
            });

            if (response.ok) {
                alert('¡Gracias! Te contactaremos pronto.');
                form.reset();
            } else {
                alert('Hubo un error. Escríbenos por WhatsApp.');
            }
        } catch (error) {
            alert('Error de conexión. Escríbenos por WhatsApp.');
        } finally {
            btn.textContent = originalText;
            btn.disabled = false;
        }
    });
}

// 3. SMOOTH SCROLL
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) target.scrollIntoView({ behavior: 'smooth' });
    });
});

// 4. CARRUSELES 3D (solo si existen los contenedores)
document.addEventListener('DOMContentLoaded', () => {
    const heroContainer = document.getElementById('hero-carousel');
    const lifestyleContainer = document.getElementById('lifestyle-carousel');

    if (heroContainer) {
        console.log('✅ Hero carousel container encontrado');
        // Aquí irá el carrusel panorama cuando funcione el básico
        heroContainer.innerHTML = '<p style="color:white; text-align:center; padding:20px;">Carrusel Hero cargando...</p>';
    }

    if (lifestyleContainer) {
        console.log('✅ Lifestyle carousel container encontrado');
        lifestyleContainer.innerHTML = '<p style="color:white; text-align:center; padding:20px;">Carrusel Lifestyle cargando...</p>';
    }
});

console.log('✅ Script.js cargado correctamente');