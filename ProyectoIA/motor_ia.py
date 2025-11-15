# motor_ia.py
import json
import os
from datetime import datetime
from collections import Counter
from typing import List, Dict, Optional, Tuple


class IAMantenimientoDifuso:
    """
    Motor de IA con técnicas avanzadas:
    - Lógica Difusa para evaluación de riesgo
    - PLN simple para diagnóstico de texto
    - Aprendizaje del historial para predicción
    """

    def __init__(self):
        self.ruta_historial = "historial.json"
        self.historial = self._cargar_historial()

        # Vocabulario para PLN (Procesamiento de Lenguaje Natural)
        self.vocabulario = {
            "Luz Check Engine encendida": ["check", "luz", "encendida", "motor", "tablero"],
            "Ruido metálico en el motor": ["ruido", "metalico", "metálico", "motor", "golpeteo"],
            "Ruido chirriante al frenar": ["freno", "chirri", "ruido", "frenar", "chillido"],
            "Dificultad para arrancar en frío": ["arrancar", "frio", "frío", "arranque", "dificil"],
            "Pérdida de potencia del motor": ["potencia", "lento", "acelera", "fuerza", "power"]
        }

    def _cargar_historial(self) -> dict:
        """Carga el historial de mantenimientos previos"""
        if os.path.exists(self.ruta_historial):
            try:
                with open(self.ruta_historial, 'r', encoding='utf-8') as archivo:
                    return json.load(archivo)
            except:
                return {}
        return {}

    def guardar_historial(self):
        """Guarda el historial en disco"""
        try:
            with open(self.ruta_historial, 'w', encoding='utf-8') as archivo:
                json.dump(self.historial, archivo, indent=2, ensure_ascii=False)
            print(f"✓ Historial guardado: {self.ruta_historial}")
        except Exception as error:
            print(f"✗ Error guardando historial: {error}")

    def diagnosticar_pln(self, texto: str, reglas: List[Dict]) -> Optional[Dict]:
        """
        Diagnóstico usando PLN (Procesamiento de Lenguaje Natural)
        Busca palabras clave en el texto del usuario
        """
        texto = texto.lower()
        puntuaciones = []

        for regla in reglas:
            sintoma = regla["sintoma"]
            palabras_clave = self.vocabulario.get(sintoma, [])

            # Contar coincidencias de palabras clave
            coincidencias = sum(1 for palabra in palabras_clave if palabra in texto)

            if coincidencias > 0:
                puntuaciones.append((regla, coincidencias))

        # Retornar la regla con más coincidencias
        if puntuaciones:
            return max(puntuaciones, key=lambda x: x[1])[0]
        return None

    def riesgo_aceite_difuso(self, km_desde: int, intervalo: int) -> Tuple[str, float]:
        """
        Lógica Difusa para evaluar el riesgo del cambio de aceite
        Retorna: (nivel_riesgo, valor_difuso)
        """
        if intervalo == 0:
            return "Desconocido", 0.0

        proporcion = km_desde / intervalo

        # Funciones de pertenencia difusa
        if proporcion <= 0.7:
            return "Bajo", 0.0
        elif proporcion <= 0.9:
            # Interpolación lineal entre 0.7 y 0.9
            return "Moderado", (proporcion - 0.7) / 0.2
        elif proporcion <= 1.1:
            # Interpolación lineal entre 0.9 y 1.1
            return "Alto", min(1.0, (proporcion - 0.9) / 0.2)
        else:
            return "Crítico", 1.0

    def predecir_falla(self, marca: str, modelo: str, kilometraje: int) -> List[str]:
        """
        Predicción de fallas basada en historial
        Busca patrones en vehículos similares
        """
        clave = f"{marca}_{modelo}"
        fallas = []

        # Buscar en historial de vehículos similares
        for entrada in self.historial.get(clave, []):
            # Si el kilometraje es similar (±15000 km)
            if abs(entrada["km"] - kilometraje) < 15000:
                fallas.extend(entrada.get("sintomas", []))

        # Retornar las 2 fallas más comunes
        if fallas:
            contador = Counter(fallas)
            return [falla for falla, _ in contador.most_common(2)]
        return []

    def registrar_sintoma(self, marca: str, modelo: str, kilometraje: int, sintoma: str):
        """
        Registra un síntoma para aprendizaje del sistema
        """
        clave = f"{marca}_{modelo}"

        if clave not in self.historial:
            self.historial[clave] = []

        self.historial[clave].append({
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "km": kilometraje,
            "sintomas": [sintoma]
        })

        self.guardar_historial()
        print(f"✓ Síntoma registrado: {sintoma} en {marca} {modelo}")