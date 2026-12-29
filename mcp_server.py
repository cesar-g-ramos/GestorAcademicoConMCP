# Requisitos: pip install "mcp>=2.3.0" matplotlib
# Ejecución: python mcp_server.py
"""Servidor MCP del gestor académico — capa de transporte estable.

Este archivo solo declara las herramientas y delega la lógica en
tools_academicos.py, que se recarga con importlib.reload en cada llamada.
Así, editar tools_academicos.py surte efecto sin reiniciar el servidor MCP
ni reconectar el cliente.

Lo que SÍ requiere reinicio (el catálogo se anuncia en el handshake inicial):
- agregar o quitar herramientas
- cambiar el nombre, la firma o el docstring de una herramienta
"""
import importlib

from mcp.server.mcpserver import MCPServer

mcp = MCPServer("GestorAcademicoMCP")

# Módulo de lógica cacheado. Se recarga en cada llamada.
_modulo = None


def _ejecutar(nombre: str, *args, **kwargs) -> str:
    """Recarga tools_academicos y ejecuta la función pedida.

    Si la recarga falla (por ejemplo, un error de sintaxis mientras editas),
    devuelve el error como texto en vez de tumbar la llamada: el servidor
    sigue vivo y reintenta en la próxima invocación, así que puedes corregir
    el archivo y volver a llamar sin reiniciar nada.
    """
    global _modulo
    try:
        if _modulo is None:
            import tools_academicos
            _modulo = tools_academicos
        else:
            _modulo = importlib.reload(_modulo)

        return getattr(_modulo, nombre)(*args, **kwargs)

    except Exception as exc:
        return (f"Error en la herramienta '{nombre}': {type(exc).__name__}: {exc}\n"
                f"Revisa tools_academicos.py. El servidor MCP sigue activo y "
                f"reintentará la recarga en la próxima llamada.")


@mcp.tool()
def listar_estudiantes() -> str:
    """Retorna los 10 estudiantes registrados con su código y nombre."""
    return _ejecutar("listar_estudiantes")


@mcp.tool()
def consultar_estudiante(codigo: str) -> str:
    """Retorna los datos académicos detallados de un estudiante a partir de su código."""
    return _ejecutar("consultar_estudiante", codigo)


@mcp.tool()
def consultar_notas(codigo: str) -> str:
    """Retorna únicamente las calificaciones de las cinco asignaturas para un estudiante específico."""
    return _ejecutar("consultar_notas", codigo)


@mcp.tool()
def consultar_promedio(codigo: str) -> str:
    """Retorna el promedio general del estudiante."""
    return _ejecutar("consultar_promedio", codigo)


@mcp.tool()
def consultar_reprobados() -> str:
    """Retorna los estudiantes que tienen al menos una asignatura perdida."""
    return _ejecutar("consultar_reprobados")


@mcp.tool()
def generar_grafico_estudiante(codigo: str) -> str:
    """
    IMPORTANTE PARA LA IA: Esta herramienta genera un gráfico visual del rendimiento académico del estudiante.
    Retorna un string en formato Markdown con una imagen Base64 incrustada.
    Úsalo cuando el usuario pida 'visualizar', 'ver la gráfica', o 'mostrar visualmente' las notas.
    """
    return _ejecutar("generar_grafico_estudiante", codigo)


@mcp.tool()
def grafico_comparativa_promedios() -> str:
    """
    IMPORTANTE PARA LA IA: Genera el gráfico comparativo de los promedios generales de TODOS los
    estudiantes registrados. Equivale a la sección "Comparativa de Promedios por Estudiante" del
    dashboard (index.html, groupChart).
    Retorna un string en formato Markdown con una imagen Base64 incrustada.
    Úsalo cuando el usuario pida comparar estudiantes, ver el panorama del grupo o el ranking de promedios.
    """
    return _ejecutar("grafico_comparativa_promedios")


if __name__ == "__main__":
    # Inicia el servidor usando STDIO
    mcp.run()
