// ========== UTILIDADES GENERALES ==========

/**
 * Formatear número como moneda
 */
function formatCurrency(amount) {
    return new Intl.NumberFormat('es-MX', {
        style: 'currency',
        currency: 'MXN'
    }).format(amount);
}

/**
 * Formatear fecha
 */
function formatDate(dateString) {
    const options = { year: 'numeric', month: 'long', day: 'numeric' };
    return new Date(dateString).toLocaleDateString('es-MX', options);
}

/**
 * Mostrar notificación
 */
function showNotification(message, type = 'info') {
    // Crear elemento de notificación
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;
    
    // Estilos inline para la notificación
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 1rem 1.5rem;
        border-radius: 8px;
        background-color: ${type === 'success' ? '#10b981' : type === 'error' ? '#ef4444' : '#3b82f6'};
        color: white;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        z-index: 9999;
        animation: slideIn 0.3s ease;
    `;
    
    document.body.appendChild(notification);
    
    // Eliminar después de 3 segundos
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// ========== VALIDACIONES ==========

/**
 * Validar campo de texto no vacío
 */
function validateNotEmpty(value, fieldName) {
    if (!value || value.trim() === '') {
        showNotification(`El campo ${fieldName} es requerido`, 'error');
        return false;
    }
    return true;
}

/**
 * Validar año del vehículo
 */
function validateYear(year) {
    const currentYear = new Date().getFullYear();
    if (year < 1900 || year > currentYear + 1) {
        showNotification(`El año debe estar entre 1900 y ${currentYear + 1}`, 'error');
        return false;
    }
    return true;
}

/**
 * Validar número positivo
 */
function validatePositiveNumber(value, fieldName) {
    if (value < 0) {
        showNotification(`${fieldName} debe ser un número positivo`, 'error');
        return false;
    }
    return true;
}

// ========== MANEJO DE DATOS ==========

/**
 * Realizar petición POST a la API
 */
async function postData(url, data) {
    try {
        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            throw new Error('Error en la petición');
        }
        
        return await response.json();
    } catch (error) {
        console.error('Error:', error);
        showNotification('Error al procesar la solicitud', 'error');
        throw error;
    }
}

/**
 * Realizar petición GET a la API
 */
async function getData(url) {
    try {
        const response = await fetch(url);
        
        if (!response.ok) {
            throw new Error('Error en la petición');
        }
        
        return await response.json();
    } catch (error) {
        console.error('Error:', error);
        showNotification('Error al cargar los datos', 'error');
        throw error;
    }
}

// ========== FUNCIONES ESPECÍFICAS ==========

/**
 * Cargar estadísticas en la página principal
 */
async function loadStatistics() {
    try {
        const stats = await getData('/api/estadisticas');
        
        const totalVehiculosEl = document.getElementById('totalVehiculos');
        const totalMantenimientosEl = document.getElementById('totalMantenimientos');
        const costoTotalEl = document.getElementById('costoTotal');
        
        if (totalVehiculosEl) {
            animateNumber(totalVehiculosEl, stats.total_vehiculos);
        }
        
        if (totalMantenimientosEl) {
            animateNumber(totalMantenimientosEl, stats.total_mantenimientos);
        }
        
        if (costoTotalEl) {
            animateCurrency(costoTotalEl, stats.costo_total);
        }
    } catch (error) {
        console.error('Error al cargar estadísticas:', error);
    }
}

/**
 * Animar números
 */
function animateNumber(element, targetValue, duration = 1000) {
    const startValue = 0;
    const increment = targetValue / (duration / 16);
    let currentValue = startValue;
    
    const timer = setInterval(() => {
        currentValue += increment;
        if (currentValue >= targetValue) {
            element.textContent = Math.round(targetValue);
            clearInterval(timer);
        } else {
            element.textContent = Math.round(currentValue);
        }
    }, 16);
}

/**
 * Animar moneda
 */
function animateCurrency(element, targetValue, duration = 1000) {
    const startValue = 0;
    const increment = targetValue / (duration / 16);
    let currentValue = startValue;
    
    const timer = setInterval(() => {
        currentValue += increment;
        if (currentValue >= targetValue) {
            element.textContent = formatCurrency(targetValue);
            clearInterval(timer);
        } else {
            element.textContent = formatCurrency(currentValue);
        }
    }, 16);
}

/**
 * Cargar alertas de mantenimiento
 */
async function loadAlerts() {
    try {
        const alerts = await getData('/api/alertas');
        const container = document.getElementById('alertsContainer');
        
        if (!container) return;
        
        if (alerts.length === 0) {
            container.innerHTML = '<p class="no-alerts">✅ No hay mantenimientos próximos</p>';
            return;
        }
        
        let html = '';
        alerts.forEach(alert => {
            const urgenciaClass = `alert-${alert.urgencia}`;
            const urgenciaIcon = alert.urgencia === 'alta' ? '🔴' : 
                                alert.urgencia === 'media' ? '🟡' : '🟢';
            
            html += `
                <div class="alert-card ${urgenciaClass}">
                    <div class="alert-icon">${urgenciaIcon}</div>
                    <div class="alert-content">
                        <h4>${alert.vehiculo}</h4>
                        <p><strong>Mantenimiento:</strong> ${alert.tipo}</p>
                        <p><strong>Fecha programada:</strong> ${formatDate(alert.fecha_programada)}</p>
                        <p><strong>Días restantes:</strong> ${alert.dias_restantes} días</p>
                    </div>
                </div>
            `;
        });
        
        container.innerHTML = html;
    } catch (error) {
        console.error('Error al cargar alertas:', error);
    }
}

/**
 * Filtrar tabla
 */
function filterTable(inputId, tableId) {
    const input = document.getElementById(inputId);
    const table = document.getElementById(tableId);
    
    if (!input || !table) return;
    
    input.addEventListener('keyup', function() {
        const filter = this.value.toUpperCase();
        const rows = table.getElementsByTagName('tr');
        
        for (let i = 1; i < rows.length; i++) {
            const row = rows[i];
            const cells = row.getElementsByTagName('td');
            let found = false;
            
            for (let j = 0; j < cells.length; j++) {
                const cell = cells[j];
                if (cell) {
                    const textValue = cell.textContent || cell.innerText;
                    if (textValue.toUpperCase().indexOf(filter) > -1) {
                        found = true;
                        break;
                    }
                }
            }
            
            row.style.display = found ? '' : 'none';
        }
    });
}

// ========== INICIALIZACIÓN ==========

document.addEventListener('DOMContentLoaded', function() {
    // Resaltar enlace activo en navegación
    const currentPath = window.location.pathname;
    const navLinks = document.querySelectorAll('.nav-link');
    
    navLinks.forEach(link => {
        if (link.getAttribute('href') === currentPath) {
            link.style.backgroundColor = 'rgba(255, 255, 255, 0.2)';
        }
    });
    
    // Cargar datos si estamos en la página principal
    if (currentPath === '/' || currentPath === '') {
        loadStatistics();
        loadAlerts();
    }
    
    // Agregar animación a las tarjetas
    const cards = document.querySelectorAll('.feature-card, .vehiculo-card, .result-card');
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '0';
                entry.target.style.transform = 'translateY(20px)';
                
                setTimeout(() => {
                    entry.target.style.transition = 'all 0.5s ease';
                    entry.target.style.opacity = '1';
                    entry.target.style.transform = 'translateY(0)';
                }, 100);
                
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.1 });
    
    cards.forEach(card => observer.observe(card));
});

// ========== EXPORTAR FUNCIONES GLOBALES ==========
window.showNotification = showNotification;
window.formatCurrency = formatCurrency;
window.formatDate = formatDate;
window.loadStatistics = loadStatistics;
window.loadAlerts = loadAlerts;
window.filterTable = filterTable;