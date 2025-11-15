# base_datos.py
from typing import Dict, List, Optional


class BaseDatosVehiculos:
    def __init__(self):
        self.vehiculos = {
            "Hyundai": {
                "Accent": {"2018-2024": {"1.6L Gasolina": {
                    "tipo_aceite": "5W-20", "especificacion": "API SN, ILSAC GF-5",
                    "capacidad": 4.2, "intervalo_km": 8000, "intervalo_meses": 6,
                    "filtro_aceite": "26300-35503", "filtro_aire": "28113-H8100",
                    "servicio_mayor_km": 60000
                }}},
                "Elantra": {"2017-2024": {
                    "1.6L Gasolina": {
                        "tipo_aceite": "5W-20", "especificacion": "API SN Plus",
                        "capacidad": 4.2, "intervalo_km": 8000,
                        "filtro_aceite": "26300-35530", "filtro_aire": "28113-F2000",
                        "servicio_mayor_km": 60000
                    },
                    "2.0L Gasolina": {
                        "tipo_aceite": "5W-30", "especificacion": "API SN Plus",
                        "capacidad": 4.8, "intervalo_km": 8000,
                        "filtro_aceite": "26300-35504", "filtro_aire": "28113-3X000",
                        "servicio_mayor_km": 60000
                    }
                }},
                "Tucson": {"2016-2024": {"2.0L Gasolina": {
                    "tipo_aceite": "5W-30", "especificacion": "API SN",
                    "capacidad": 4.7, "intervalo_km": 8000,
                    "filtro_aceite": "26300-35503", "filtro_aire": "28113-D3300",
                    "servicio_mayor_km": 60000
                }}}
            },
            "Peugeot": {
                "Partner": {"2015-2024": {"1.6L Diésel": {
                    "tipo_aceite": "5W-30", "especificacion": "ACEA C2/C3, PSA B71 2290",
                    "capacidad": 3.75, "intervalo_km": 20000, "intervalo_meses": 12,
                    "filtro_aceite": "1109.CK", "filtro_aire": "1444.VH",
                    "servicio_mayor_km": 80000
                }}}
            },
            "Chevrolet": {
                "Aveo": {"2018-2024": {"1.5L Gasolina": {
                    "tipo_aceite": "5W-30", "especificacion": "API SN Plus, dexos1 Gen 2",
                    "capacidad": 4.0, "intervalo_km": 10000, "intervalo_meses": 12,
                    "filtro_aceite": "96879797", "filtro_aire": "96950990",
                    "servicio_mayor_km": 50000
                }}}
            }
        }

        self.reglas_diagnostico = [
            {
                "sintoma": "Luz Check Engine encendida",
                "causas_probables": ["Sensor", "Inyección"],
                "accion": "Escaneo OBD-II",
                "urgencia": "PRONTO"
            },
            {
                "sintoma": "Ruido metálico en el motor",
                "causas_probables": ["Válvulas"],
                "accion": "Inspección",
                "urgencia": "INMEDIATO"
            },
            {
                "sintoma": "Ruido chirriante al frenar",
                "causas_probables": ["Pastillas"],
                "accion": "Revisar frenos",
                "urgencia": "INMEDIATO"
            },
            {
                "sintoma": "Dificultad para arrancar en frío",
                "causas_probables": ["Batería"],
                "accion": "Prueba",
                "urgencia": "PROGRAMABLE"
            },
            {
                "sintoma": "Pérdida de potencia del motor",
                "causas_probables": ["Filtro"],
                "accion": "Cambio",
                "urgencia": "PRONTO"
            }
        ]

    def buscar_vehiculo(self, marca: str, modelo: str, año: int, motor: str) -> Optional[Dict]:
        """
        Busca las especificaciones de un vehículo en la base de datos

        Args:
            marca: Marca del vehículo
            modelo: Modelo del vehículo
            año: Año del vehículo
            motor: Tipo de motor

        Returns:
            Diccionario con especificaciones o None si no se encuentra
        """
        try:
            if marca not in self.vehiculos or modelo not in self.vehiculos[marca]:
                return None

            for rango_años, motores in self.vehiculos[marca][modelo].items():
                inicio, fin = map(int, rango_años.split('-'))
                if inicio <= año <= fin and motor in motores:
                    especificaciones = motores[motor].copy()
                    especificaciones.update({
                        'marca': marca,
                        'modelo': modelo,
                        'año': año,
                        'motor': motor
                    })
                    return especificaciones
        except:
            pass
        return None

    def obtener_marcas(self) -> List[str]:
        """
        Obtiene la lista de todas las marcas disponibles

        Returns:
            Lista de nombres de marcas
        """
        return list(self.vehiculos.keys())

    def obtener_modelos(self, marca: str) -> List[str]:
        """
        Obtiene la lista de modelos para una marca específica

        Args:
            marca: Nombre de la marca

        Returns:
            Lista de nombres de modelos
        """
        if marca in self.vehiculos:
            return list(self.vehiculos[marca].keys())
        return []

    def obtener_motores(self, marca: str, modelo: str) -> List[str]:
        """
        Obtiene la lista de motores disponibles para una marca y modelo

        Args:
            marca: Nombre de la marca
            modelo: Nombre del modelo

        Returns:
            Lista de tipos de motor
        """
        motores_disponibles = set()

        if marca in self.vehiculos and modelo in self.vehiculos[marca]:
            for rangos_años in self.vehiculos[marca][modelo].values():
                motores_disponibles.update(rangos_años.keys())

        return list(motores_disponibles)