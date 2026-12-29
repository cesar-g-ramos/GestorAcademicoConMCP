"""Lógica de las herramientas académicas expuestas por el servidor MCP.

Este módulo se recarga en caliente desde mcp_server.py (importlib.reload) en
cada llamada a una herramienta, de modo que editar este archivo surte efecto
sin reiniciar el servidor MCP ni reconectar OpenCode.

Limitación: agregar o quitar herramientas, o cambiar sus firmas, NO se refleja
en caliente porque el catálogo se anuncia en el handshake inicial. Para eso hay
que reiniciar el cliente.
"""
import os
import io
import base64

import matplotlib
# Backend 'Agg' para que matplotlib no intente abrir ventanas GUI (crucial en servidores).
# Solo se cambia si hace falta, para que las recargas repetidas sean idempotentes.
if matplotlib.get_backend().lower() != 'agg':
    matplotlib.use('Agg')
import matplotlib.pyplot as plt

from gestor_academico import GestorAcademico

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE_DIR, "estudiantes.json")

gestor = GestorAcademico(archivo_json=JSON_PATH)


def listar_estudiantes() -> str:
    """Retorna los 10 estudiantes registrados con su código y nombre."""
    estudiantes = gestor.cargar_estudiantes()
    if not estudiantes:
        return "No hay estudiantes registrados."

    resultado = ["Lista de Estudiantes Registrados:"]
    for est in estudiantes:
        resultado.append(f"- Código: {est.codigo} | Nombre: {est.nombre}")
    return "\n".join(resultado)


def consultar_estudiante(codigo: str) -> str:
    """Retorna los datos académicos detallados de un estudiante a partir de su código."""
    est = gestor.obtener_por_codigo(codigo)
    if not est:
        return f"Error: No se encontró ningún estudiante con el código {codigo}."

    dict_est = est.to_dict()
    resultado = [f"Datos de: {dict_est['nombre']} (Código: {dict_est['codigo']})", "Asignaturas:"]

    for asig in dict_est['asignaturas']:
        resultado.append(
            f"  - {asig['nombre']}: Notas {asig['cortes']} -> "
            f"Definitiva: {asig['definitiva']} ({asig['clasificacion']})"
        )

    return "\n".join(resultado)


def consultar_notas(codigo: str) -> str:
    """Retorna únicamente las calificaciones de las cinco asignaturas para un estudiante específico."""
    est = gestor.obtener_por_codigo(codigo)
    if not est:
        return f"Estudiante con código {codigo} no encontrado."

    resultado = [f"Notas de {est.nombre}:"]
    for asig in est.asignaturas:
        resultado.append(
            f"  {asig.nombre}: Corte 1 ({asig.cortes[0]}), "
            f"Corte 2 ({asig.cortes[1]}), Corte 3 ({asig.cortes[2]})"
        )
    return "\n".join(resultado)


def consultar_promedio(codigo: str) -> str:
    """Retorna el promedio general del estudiante."""
    est = gestor.obtener_por_codigo(codigo)
    if not est:
        return f"Estudiante con código {codigo} no encontrado."

    promedio = est.calcular_promedio_general()
    return f"El promedio general del estudiante {est.nombre} es: {promedio:.2f}"


def consultar_reprobados() -> str:
    """Retorna los estudiantes que tienen al menos una asignatura perdida."""
    estudiantes = gestor.cargar_estudiantes()
    reprobados = []

    for est in estudiantes:
        perdidas = [a.nombre for a in est.asignaturas if a.obtener_clasificacion() == "Perdió"]
        if perdidas:
            reprobados.append(f"- {est.nombre} (Código {est.codigo}). Perdió: {', '.join(perdidas)}")

    if not reprobados:
        return "Ningún estudiante tiene asignaturas reprobadas."

    return "\n".join(["Estudiantes con asignaturas reprobadas:"] + reprobados)


def generar_grafico_estudiante(codigo: str) -> str:
    """
    IMPORTANTE PARA LA IA: Esta herramienta genera un gráfico visual del rendimiento académico del estudiante.
    Retorna un string en formato Markdown con una imagen Base64 incrustada.
    Úsalo cuando el usuario pida 'visualizar', 'ver la gráfica', o 'mostrar visualmente' las notas.
    """
    est = gestor.obtener_por_codigo(codigo)
    if not est:
        return f"Error: No se encontró ningún estudiante con el código {codigo}."

    # Preparar datos para matplotlib
    asignaturas = [a.nombre for a in est.asignaturas]
    definitivas = [a.calcular_definitiva() for a in est.asignaturas]

    # Definir colores según nota
    colores = ['#e74c3c' if d < 3.0 else '#27ae60' if d < 4.0 else '#2980b9' for d in definitivas]

    # Crear gráfico. El layout "constrained" reserva espacio para las etiquetas
    # rotadas y coloca el rótulo del eje X debajo de ellas, sin solapamientos.
    fig, ax = plt.subplots(figsize=(8, 5), layout="constrained")
    barras = ax.bar(asignaturas, definitivas, color=colores)

    ax.set_title(f'Rendimiento Académico: {est.nombre}', fontsize=14)
    ax.set_xlabel('Asignaturas', labelpad=8)
    ax.set_ylabel('Nota Definitiva')
    # Tope en 5.4 (y no en 5.0) para que la etiqueta de la barra más alta
    # quede dentro del área de trazado y no choque con el título.
    ax.set_ylim(0, 5.4)
    ax.tick_params(axis='x', rotation=45)  # Rotar nombres para mejor lectura
    for etiqueta in ax.get_xticklabels():
        etiqueta.set_horizontalalignment('right')

    # Añadir las etiquetas de datos sobre cada barra
    for barra in barras:
        yval = barra.get_height()
        ax.text(barra.get_x() + barra.get_width() / 2, yval + 0.1, round(yval, 2),
                ha='center', va='bottom')

    # Guardar en memoria (BytesIO)
    img_buffer = io.BytesIO()
    fig.savefig(img_buffer, format='png')
    plt.close(fig)  # Limpiar memoria de matplotlib

    # Convertir a Base64
    img_buffer.seek(0)
    img_base64 = base64.b64encode(img_buffer.read()).decode('utf-8')

    # Retornar como imagen Markdown válida para interfaces de chat LLM
    markdown_img = f"Aquí está el gráfico de rendimiento de {est.nombre}:\n\n"
    markdown_img += f"![Gráfico de Notas](data:image/png;base64,{img_base64})"

    return markdown_img


def grafico_comparativa_promedios() -> str:
    """
    IMPORTANTE PARA LA IA: Genera el gráfico comparativo de los promedios generales de TODOS los
    estudiantes registrados. Equivale a la sección "Comparativa de Promedios por Estudiante" del
    dashboard (index.html, groupChart).
    Retorna un string en formato Markdown con una imagen Base64 incrustada.
    Úsalo cuando el usuario pida comparar estudiantes, ver el panorama del grupo o el ranking de promedios.
    """
    estudiantes = gestor.cargar_estudiantes()
    if not estudiantes:
        return "No hay estudiantes registrados para graficar."

    nombres = [e.nombre for e in estudiantes]
    promedios = [e.calcular_promedio_general() for e in estudiantes]
    promedio_grupo = gestor.calcular_promedio_grupo()

    # Mismo criterio de colores que el dashboard: rojo < 3.0, verde < 4.0, azul el resto
    colores = ['#e74c3c' if p < 3.0 else '#27ae60' if p < 4.0 else '#2980b9' for p in promedios]

    fig, ax = plt.subplots(figsize=(10, 5), layout="constrained")
    barras = ax.bar(nombres, promedios, color=colores)

    ax.set_title('Comparativa de Promedios por Estudiante', fontsize=14)
    ax.set_xlabel('Estudiante', labelpad=8)
    ax.set_ylabel('Promedio General')
    ax.set_ylim(0, 5.0)
    ax.tick_params(axis='x', rotation=45)
    for etiqueta in ax.get_xticklabels():
        etiqueta.set_horizontalalignment('right')

    # Valor exacto sobre cada barra
    for barra in barras:
        yval = barra.get_height()
        ax.text(barra.get_x() + barra.get_width() / 2, yval + 0.1, f"{yval:.2f}",
                ha='center', va='bottom', fontsize=8)

    img_buffer = io.BytesIO()
    fig.savefig(img_buffer, format='png', dpi=110)
    plt.close(fig)

    img_buffer.seek(0)
    img_base64 = base64.b64encode(img_buffer.read()).decode('utf-8')

    return (f"Comparativa de Promedios por Estudiante (promedio del grupo: {promedio_grupo:.2f}):\n\n"
            f"![Comparativa de Promedios](data:image/png;base64,{img_base64})")
