import json
import os

class Asignatura:
    def __init__(self, nombre, cortes):
        self.nombre = nombre
        self.cortes = cortes

    def calcular_definitiva(self):
        return sum(self.cortes) / len(self.cortes)

    def obtener_clasificacion(self):
        definitiva = self.calcular_definitiva()
        if definitiva < 3.0:
            return "Perdió"
        elif 3.0 <= definitiva < 4.0:
            return "Ganó"
        else:
            return "Sobresaliente"

    def to_dict(self):
        return {
            "nombre": self.nombre,
            "cortes": self.cortes,
            "definitiva": round(self.calcular_definitiva(), 2),
            "clasificacion": self.obtener_clasificacion()
        }

class Estudiante:
    def __init__(self, codigo, nombre, asignaturas_data):
        self.codigo = codigo
        self.nombre = nombre
        self.asignaturas = [Asignatura(a['nombre'], a['cortes']) for a in asignaturas_data]

    def calcular_promedio_general(self):
        if not self.asignaturas:
            return 0.0
        suma = sum(a.calcular_definitiva() for a in self.asignaturas)
        return suma / len(self.asignaturas)
        
    def estadisticas_asignaturas(self):
        aprobadas = sum(1 for a in self.asignaturas if a.obtener_clasificacion() in ["Ganó", "Sobresaliente"])
        reprobadas = sum(1 for a in self.asignaturas if a.obtener_clasificacion() == "Perdió")
        sobresalientes = sum(1 for a in self.asignaturas if a.obtener_clasificacion() == "Sobresaliente")
        return aprobadas, reprobadas, sobresalientes

    def to_dict(self):
        aprobadas, reprobadas, sobresalientes = self.estadisticas_asignaturas()
        return {
            "codigo": self.codigo,
            "nombre": self.nombre,
            "asignaturas": [a.to_dict() for a in self.asignaturas],
            "promedio_general": round(self.calcular_promedio_general(), 2),
            "estadisticas": {
                "aprobadas": aprobadas,
                "reprobadas": reprobadas,
                "sobresalientes": sobresalientes
            }
        }

class GestorAcademico:
    def __init__(self, archivo_json="estudiantes.json"):
        self.archivo_json = archivo_json

    def cargar_estudiantes(self):
        if not os.path.exists(self.archivo_json):
            return []
        with open(self.archivo_json, "r", encoding="utf-8") as f:
            datos = json.load(f)
        return [Estudiante(d["codigo"], d["nombre"], d["asignaturas"]) for d in datos]

    def obtener_todos(self):
        return [e.to_dict() for e in self.cargar_estudiantes()]

    def obtener_por_codigo(self, codigo):
        estudiantes = self.cargar_estudiantes()
        for e in estudiantes:
            if e.codigo == codigo:
                return e
        return None

    def calcular_promedio_grupo(self):
        estudiantes = self.cargar_estudiantes()
        if not estudiantes: return 0.0
        suma_promedios = sum(e.calcular_promedio_general() for e in estudiantes)
        return round(suma_promedios / len(estudiantes), 2)