# Requisitos: pip install flask flask-cors
import os
from flask import Flask, jsonify, send_from_directory
from gestor_academico import GestorAcademico

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
gestor = GestorAcademico(os.path.join(BASE_DIR, "estudiantes.json"))

@app.route('/')
def inicio():
    return send_from_directory(BASE_DIR, 'index.html')

@app.route('/api/estudiantes', methods=['GET'])
def listar_estudiantes():
    datos = gestor.obtener_todos()
    promedio_grupo = gestor.calcular_promedio_grupo()
    return jsonify({
        "promedio_grupo": promedio_grupo,
        "estudiantes": datos
    })

@app.route('/api/estudiantes/<codigo>', methods=['GET'])
def consultar_estudiante(codigo):
    estudiante = gestor.obtener_por_codigo(codigo)
    if estudiante:
        return jsonify(estudiante.to_dict())
    return jsonify({"error": "Estudiante no encontrado"}), 404

if __name__ == '__main__':
    # Ejecuta la API en el puerto 5000
    app.run(debug=False, port=5000)