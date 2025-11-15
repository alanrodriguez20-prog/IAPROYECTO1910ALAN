// ========================================
// APLICACIÓN JAVASCRIPT - SISTEMA IA MANTENIMIENTO
// Proyecto IA 1910 - FES Aragón
// ========================================

// Carga dinámica de modelos según la marca seleccionada
document.getElementById('marca').addEventListener('change', function () {
  const marca = this.value;
  const selectorModelo = document.getElementById('modelo');
  const selectorMotor = document.getElementById('motor');

  // Resetear campos dependientes
  selectorModelo.innerHTML = '<option>Cargando modelos...</option>';
  selectorModelo.disabled = true;
  selectorMotor.innerHTML = '<option>Primero selecciona modelo...</option>';
  selectorMotor.disabled = true;

  if (!marca) {
    selectorModelo.innerHTML = '<option value="">Primero selecciona una marca...</option>';
    return;
  }

  // Consultar modelos disponibles para la marca
  fetch(`/modelos/${marca}`)
    .then(respuesta => respuesta.json())
    .then(modelos => {
      selectorModelo.innerHTML = '<option value="">Seleccionar modelo...</option>';
      modelos.forEach(modelo => {
        selectorModelo.innerHTML += `<option>${modelo}</option>`;
      });
      selectorModelo.disabled = false;
    })
    .catch(error => {
      console.error('Error cargando modelos:', error);
      selectorModelo.innerHTML = '<option value="">Error al cargar</option>';
    });
});

// Carga dinámica de motores según marca y modelo
document.getElementById('modelo').addEventListener('change', function () {
  const marca = document.getElementById('marca').value;
  const modelo = this.value;
  const selectorMotor = document.getElementById('motor');

  selectorMotor.innerHTML = '<option>Cargando motores...</option>';
  selectorMotor.disabled = true;

  if (!modelo) {
    selectorMotor.innerHTML = '<option value="">Primero selecciona modelo...</option>';
    return;
  }

  // Consultar motores disponibles
  fetch(`/motores/${marca}/${modelo}`)
    .then(respuesta => respuesta.json())
    .then(motores => {
      selectorMotor.innerHTML = '<option value="">Seleccionar motor...</option>';
      motores.forEach(motor => {
        selectorMotor.innerHTML += `<option>${motor}</option>`;
      });
      selectorMotor.disabled = false;
    })
    .catch(error => {
      console.error('Error cargando motores:', error);
      selectorMotor.innerHTML = '<option value="">Error al cargar</option>';
    });
});

// Consulta principal de mantenimiento
document.getElementById('formularioVehiculo').addEventListener('submit', function (evento) {
  evento.preventDefault();

  // Recopilar datos del formulario
  const datosVehiculo = {
    marca: document.getElementById('marca').value,
    modelo: document.getElementById('modelo').value,
    año: document.getElementById('año').value,
    motor: document.getElementById('motor').value,
    km_actual: document.getElementById('km_actual').value,
    km_aceite: document.getElementById('km_aceite').value
  };

  // Enviar consulta al sistema experto
  fetch('/recomendacion', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(datosVehiculo)
  })
  .then(respuesta => respuesta.json())
  .then(resultado => {
    if (resultado.error) {
      alert('Error: ' + resultado.error);
      return;
    }
    mostrarResultado(resultado);
  })
  .catch(error => {
    console.error('Error en consulta:', error);
    alert('Error al consultar el sistema');
  });
});

// Función de diagnóstico usando PLN
function diagnosticar() {
  const textoSintoma = document.getElementById('texto_diagnostico').value.trim();

  if (!textoSintoma) {
    alert("Por favor escribe una descripción del problema");
    return;
  }

  // Preparar datos para el diagnóstico
  const datosDiagnostico = {
    texto: textoSintoma,
    marca: document.getElementById('marca').value || "desconocida",
    modelo: document.getElementById('modelo').value || "desconocido",
    km_actual: document.getElementById('km_actual').value || 0
  };

  // Enviar al sistema de PLN
  fetch('/diagnostico', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(datosDiagnostico)
  })
  .then(respuesta => respuesta.json())
  .then(diagnostico => {
    const contenedor = document.getElementById('contenidoResultados');

    if (diagnostico.error) {
      // Mostrar error del diagnóstico
      contenedor.innerHTML = `
        <div class="alert alert-warning">
          <h6>⚠️ ${diagnostico.error}</h6>
          ${diagnostico.sugerencia ? `<p class="mb-0"><small>${diagnostico.sugerencia}</small></p>` : ''}
        </div>
      `;
    } else {
      // Mostrar diagnóstico exitoso
      const colorUrgencia = obtenerColorUrgencia(diagnostico.urgencia);
      contenedor.innerHTML = `
        <div class="alert alert-${colorUrgencia}">
          <h5>🔍 Diagnóstico identificado</h5>
          <hr>
          <p class="mb-2"><strong>Síntoma:</strong> ${diagnostico.sintoma}</p>
          <p class="mb-2"><strong>Causas probables:</strong> ${diagnostico.causas_probables.join(', ')}</p>
          <p class="mb-2"><strong>Acción recomendada:</strong> ${diagnostico.accion}</p>
          <p class="mb-0">
            <span class="badge bg-${colorUrgencia}">Urgencia: ${diagnostico.urgencia}</span>
          </p>
        </div>
        <div class="alert alert-info mt-2">
          <small>✓ Este síntoma ha sido registrado en el historial de aprendizaje del sistema</small>
        </div>
      `;
    }

    // Mostrar panel de resultados
    document.getElementById('panelResultados').style.display = 'block';
    document.getElementById('panelResultados').scrollIntoView({ behavior: 'smooth' });
  })
  .catch(error => {
    console.error('Error en diagnóstico:', error);
    alert('Error al procesar el diagnóstico');
  });
}

// Función para determinar color según urgencia
function obtenerColorUrgencia(urgencia) {
  const colores = {
    'INMEDIATO': 'danger',
    'URGENTE': 'danger',
    'PRONTO': 'warning',
    'PROGRAMABLE': 'info'
  };
  return colores[urgencia] || 'secondary';
}

// Mostrar resultado completo del análisis
function mostrarResultado(datos) {
  const especificaciones = datos.especificaciones;
  const kmDesde = datos.km_desde;
  const riesgo = datos.riesgo;
  const prediccion = datos.prediccion || [];
  const alertas = datos.alertas || [];

  // Determinar color del riesgo
  const colorRiesgo = obtenerColorRiesgo(riesgo.valor);

  // Generar HTML del resultado
  let html = `
    <div class="resultado-principal">
      <h4 class="text-primary mb-3">
        🚗 ${especificaciones.marca} ${especificaciones.modelo} ${especificaciones.año}
      </h4>

      <!-- Especificaciones del aceite -->
      <div class="card mb-3">
        <div class="card-body">
          <h6>🛢️ Especificaciones de Aceite</h6>
          <table class="table table-sm">
            <tr>
              <td><strong>Tipo:</strong></td>
              <td>${especificaciones.tipo_aceite}</td>
            </tr>
            <tr>
              <td><strong>Especificación:</strong></td>
              <td>${especificaciones.especificacion}</td>
            </tr>
            <tr>
              <td><strong>Capacidad:</strong></td>
              <td>${especificaciones.capacidad} litros</td>
            </tr>
            <tr>
              <td><strong>Intervalo:</strong></td>
              <td>${especificaciones.intervalo_km.toLocaleString()} km</td>
            </tr>
          </table>
        </div>
      </div>

      <!-- Filtros -->
      <div class="card mb-3">
        <div class="card-body">
          <h6>🔧 Filtros</h6>
          <p class="mb-1"><strong>Filtro Aceite:</strong> ${especificaciones.filtro_aceite}</p>
          <p class="mb-0"><strong>Filtro Aire:</strong> ${especificaciones.filtro_aire}</p>
        </div>
      </div>

      <!-- Análisis de riesgo con lógica difusa -->
      <div class="card mb-3">
        <div class="card-body">
          <h6>📊 Análisis de Riesgo (Lógica Difusa)</h6>
          <p class="mb-2"><strong>KM desde último cambio:</strong> ${kmDesde.toLocaleString()} km</p>

          <div class="mb-2">
            <strong>Nivel de Riesgo:</strong>
            <span class="badge bg-${colorRiesgo} fs-6">${riesgo.nivel}</span>
          </div>

          <div class="progress mb-2" style="height: 25px;">
            <div class="progress-bar bg-${colorRiesgo}"
                 role="progressbar"
                 style="width: ${riesgo.valor}%"
                 aria-valuenow="${riesgo.valor}"
                 aria-valuemin="0"
                 aria-valuemax="100">
              ${riesgo.valor}%
            </div>
          </div>

          ${generarBarraDifusa(riesgo.valor)}
        </div>
      </div>
  `;

  // Agregar alertas si existen
  if (alertas.length > 0) {
    html += `
      <div class="card mb-3">
        <div class="card-body">
          <h6>⚠️ Alertas del Sistema</h6>
    `;

    alertas.forEach(alerta => {
      const colorAlerta = obtenerColorAlerta(alerta.tipo);
      html += `
        <div class="alert alert-${colorAlerta} py-2 mb-2">
          <strong>${alerta.titulo}</strong><br>
          <small>${alerta.mensaje}</small>
        </div>
      `;
    });

    html += `
        </div>
      </div>
    `;
  }

  // Agregar predicciones si existen
  if (prediccion.length > 0) {
    html += `
      <div class="card mb-3">
        <div class="card-body">
          <h6>🔮 Predicción basada en Historial</h6>
          <p class="text-muted mb-2">
            <small>El sistema detectó patrones en vehículos similares:</small>
          </p>
    `;

    prediccion.forEach(falla => {
      html += `<span class="badge bg-warning text-dark me-2">${falla}</span>`;
    });

    html += `
        </div>
      </div>
    `;
  }

  // Información del servicio mayor
  html += `
    <div class="alert alert-info mb-0">
      <small>
        <strong>Servicio mayor:</strong>
        Recomendado a los ${especificaciones.servicio_mayor_km.toLocaleString()} km
      </small>
    </div>
  `;

  html += `</div>`;

  // Insertar en el DOM
  document.getElementById('contenidoResultados').innerHTML = html;
  document.getElementById('panelResultados').style.display = 'block';
  document.getElementById('panelResultados').scrollIntoView({ behavior: 'smooth' });
}

// Obtener color según nivel de riesgo
function obtenerColorRiesgo(valor) {
  if (valor < 50) return 'success';
  if (valor < 80) return 'warning';
  return 'danger';
}

// Obtener color según tipo de alerta
function obtenerColorAlerta(tipo) {
  const colores = {
    'URGENTE': 'danger',
    'ADVERTENCIA': 'warning',
    'INFO': 'info'
  };
  return colores[tipo] || 'secondary';
}

// Generar visualización de barra difusa
function generarBarraDifusa(valor) {
  const bloques = Math.round(valor / 10);
  const barraLlena = '█'.repeat(bloques);
  const barraVacia = '░'.repeat(10 - bloques);

  return `
    <div class="text-center font-monospace" style="font-size: 1.2rem; letter-spacing: 2px;">
      <span class="text-primary">${barraLlena}</span><span class="text-muted">${barraVacia}</span>
    </div>
  `;
}

// Mensaje de inicialización
console.log('✓ Sistema Inteligente de Mantenimiento Vehicular cargado');
console.log('📊 Técnicas: Sistema Experto + Lógica Difusa + PLN + Aprendizaje');