# vercel.py
from flask import Flask, render_template, request, jsonify
from base_datos import BaseDatosVehiculos
from motor_ia import IAMantenimientoDifuso
import logging

# Configuración de registro
logging.basicConfig(level=logging.INFO)
registrador = logging.getLogger(__name__)

# Inicializar Flask
aplicacion = Flask(__name__)
aplicacion.config['JSON_AS_ASCII'] = False  # Para caracteres especiales

# Inicializar componentes del sistema experto
base_datos = BaseDatosVehiculos()
ia = IAMantenimientoDifuso()


@aplicacion.route('/')
def indice():
    """Página principal"""
    registrador.info(" Acceso a página principal")
    return render_template('index.html', marcas=base_datos.obtener_marcas())


@aplicacion.route('/modelos/<marca>')
def obtener_modelos(marca):
    """API: Obtener modelos por marca"""
    registrador.info(f"Solicitando modelos para: {marca}")
    modelos = base_datos.obtener_modelos(marca)
    registrador.info(f"Modelos encontrados: {modelos}")
    return jsonify(modelos)


@aplicacion.route('/motores/<marca>/<modelo>')
def obtener_motores(marca, modelo):
    """API: Obtener motores por marca y modelo"""
    registrador.info(f"Solicitando motores para {marca} {modelo}")
    motores = base_datos.obtener_motores(marca, modelo)
    registrador.info(f"Motores encontrados: {motores}")
    return jsonify(motores)


@aplicacion.route('/recomendacion', methods=['POST'])
def recomendacion():
    """
    API: Generar recomendación de mantenimiento
    Aplica motor de inferencia + lógica difusa
    """
    datos = request.json
    registrador.info(f"Solicitud de recomendación: {datos}")

    try:
        # Buscar especificaciones en base de conocimiento
        especificaciones = base_datos.buscar_vehiculo(
            datos['marca'],
            datos['modelo'],
            int(datos['año']),
            datos['motor']
        )

        if not especificaciones:
            return jsonify({"error": "Vehículo no encontrado en base de datos"}), 404

        # Calcular kilometraje desde último cambio
        km_actual = int(datos['km_actual'])
        km_ultimo = int(datos['km_aceite'])
        km_desde = km_actual - km_ultimo

        # Aplicar lógica difusa para evaluar riesgo
        riesgo, nivel = ia.riesgo_aceite_difuso(km_desde, especificaciones['intervalo_km'])

        # Predicción de fallas basada en historial
        prediccion = ia.predecir_falla(datos['marca'], datos['modelo'], km_actual)

        # Generar alertas
        alertas = []
        if riesgo == "Crítico":
            alertas.append({
                "tipo": "URGENTE",
                "titulo": "Cambio de aceite VENCIDO",
                "mensaje": f"Ha excedido {km_desde - especificaciones['intervalo_km']} km del intervalo recomendado"
            })
        elif riesgo == "Alto":
            alertas.append({
                "tipo": "ADVERTENCIA",
                "titulo": "Cambio de aceite próximo",
                "mensaje": f"Quedan {especificaciones['intervalo_km'] - km_desde} km aproximadamente"
            })

        # Verificar servicio mayor
        if km_actual >= especificaciones['servicio_mayor_km'] * 0.9:
            km_restantes = especificaciones['servicio_mayor_km'] - km_actual
            if km_restantes <= 0:
                alertas.append({
                    "tipo": "URGENTE",
                    "titulo": "Servicio mayor vencido",
                    "mensaje": f"Excedido por {abs(km_restantes)} km"
                })
            else:
                alertas.append({
                    "tipo": "INFO",
                    "titulo": "Servicio mayor próximo",
                    "mensaje": f"Faltan {km_restantes} km"
                })

        return jsonify({
            "especificaciones": especificaciones,
            "km_desde": km_desde,
            "riesgo": {
                "nivel": riesgo,
                "valor": round(nivel * 100, 1)
            },
            "prediccion": prediccion,
            "alertas": alertas
        })

    except Exception as error:
        registrador.error(f"✗ Error en recomendación: {error}")
        return jsonify({"error": str(error)}), 400


@aplicacion.route('/diagnostico', methods=['POST'])
def diagnostico():
    """
    API: Diagnóstico por síntomas usando PLN
    Procesa texto en lenguaje natural
    """
    datos = request.json
    texto = datos.get('texto', '').strip()
    marca = datos.get('marca', 'desconocida')
    modelo = datos.get('modelo', 'desconocido')
    km_actual = int(datos.get('km_actual', 0))

    registrador.info(f"Diagnóstico solicitado: '{texto}'")

    if not texto:
        return jsonify({"error": "Texto vacío"}), 400

    # Aplicar PLN para diagnosticar
    diagnostico_resultado = ia.diagnosticar_pln(texto, base_datos.reglas_diagnostico)

    if diagnostico_resultado:
        # Registrar síntoma para aprendizaje
        ia.registrar_sintoma(marca, modelo, km_actual, diagnostico_resultado['sintoma'])
        registrador.info(f" Diagnóstico: {diagnostico_resultado['sintoma']}")
        return jsonify(diagnostico_resultado)
    else:
        registrador.warning("No se detectó síntoma conocido")
        return jsonify({
            "error": "No se detectó síntoma conocido",
            "sugerencia": "Intenta describir el problema con más detalle"
        })


if __name__ == '__main__':
    print("=" * 60)
    print("  SISTEMA INTELIGENTE DE MANTENIMIENTO VEHICULAR")


    aplicacion.run(host='0.0.0.0', port=5000, debug=True)