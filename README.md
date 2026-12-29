# Sistema de Gestión de Calificaciones Académicas con MCP

Aplicación académica en Python que calcula y visualiza las calificaciones de 10 estudiantes ficticios en 5 asignaturas, mediante una API REST, un tablero web y un servidor MCP para agentes de IA.

![Tablero web](documentacion/assets/dashboard_full.png)

## Características

- Nota definitiva por asignatura (promedio de 3 cortes), promedio por estudiante y del grupo.
- Clasificación: **Perdió** (menor que 3.0), **Ganó** (de 3.0 a menos de 4.0) y **Sobresaliente** (de 4.0 a 5.0).
- Tablero web con gráficas (Chart.js).
- Siete herramientas MCP, incluidas dos que generan gráficas.

## Arquitectura

```mermaid
flowchart LR
    JSON[(estudiantes.json)] --> G[gestor_academico.py]
    G --> API[api.py · Flask] --> WEB[index.html]
    G --> T[tools_academicos.py] --> MCP[mcp_server.py · stdio] --> AG[Agente: OpenCode]
```

## Estructura del proyecto

| Archivo | Responsabilidad |
|---|---|
| `estudiantes.json` | Fuente de datos |
| `gestor_academico.py` | Dominio: clases `Asignatura`, `Estudiante` y `GestorAcademico` |
| `api.py` | API REST |
| `index.html` | Tablero web |
| `mcp_server.py` | Declaración de herramientas MCP |
| `tools_academicos.py` | Lógica de las herramientas (recarga en caliente) |
| `requirements.txt` | Dependencias |
| `documentacion/` | Informe del proyecto |

## Requisitos

- Python 3.10 o superior (desarrollado con 3.13)
- Git y un navegador moderno
- Conexión a internet (Chart.js se carga desde un CDN)
- Opcional: [OpenCode](https://opencode.ai) para usar el servidor MCP

## Instalación

```bash
git clone https://github.com/<usuario>/<repositorio>.git
cd <repositorio>
python -m venv venv
```

Activar el entorno:

```powershell
.\venv\Scripts\Activate.ps1      # Windows (PowerShell)
```

```bash
source venv/bin/activate         # Linux / macOS
```

Instalar dependencias:

```bash
pip install -r requirements.txt
```

## Ejecución del tablero web

Desde la raíz del proyecto:

```bash
python api.py
```

Luego abre `http://localhost:5000` en el navegador. No abras `index.html` con doble clic: así no carga los datos.

## API REST

| Método | Ruta | Respuesta |
|---|---|---|
| GET | `/api/estudiantes` | Promedio del grupo y lista de estudiantes |
| GET | `/api/estudiantes/<codigo>` | Detalle de un estudiante (404 si no existe) |

```bash
curl http://localhost:5000/api/estudiantes/EST001
```

## Servidor MCP

| Herramienta | Función |
|---|---|
| `listar_estudiantes()` | Códigos y nombres |
| `consultar_estudiante(codigo)` | Datos académicos completos |
| `consultar_notas(codigo)` | Notas por corte |
| `consultar_promedio(codigo)` | Promedio general |
| `consultar_reprobados()` | Estudiantes con asignaturas perdidas |
| `generar_grafico_estudiante(codigo)` | Gráfica individual (PNG en Base64) |
| `grafico_comparativa_promedios()` | Gráfica comparativa del grupo |

### Configuración en OpenCode

Crea `opencode.json` en la raíz (no se sube al repositorio) con la ruta absoluta de tu equipo. Formato de OpenCode 2:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "gestor-academico": {
        "type": "local",
        "command": ["C:/ruta/al/proyecto/venv/Scripts/python.exe", "C:/ruta/al/proyecto/mcp_server.py"]
      }
    }
  }
}
```

En OpenCode 1.x se omite el nivel `servers`. En Linux o macOS el intérprete es `venv/bin/python`. El cliente inicia el servidor por sí mismo.

Ejemplos de preguntas: «Lista los estudiantes», «¿Quiénes perdieron materias?», «Grafica las notas de EST001».

## Solución de problemas

| Síntoma | Solución |
|---|---|
| El tablero no carga datos | Verifica que `python api.py` siga en ejecución |
| El puerto 5000 está ocupado (frecuente en macOS por AirPlay) | Libera el puerto o desactiva el receptor AirPlay |
| `No module named ...` | Activa el entorno y reinstala las dependencias |
| No aparece una herramienta nueva | Reinicia el cliente MCP |

## Alcance y seguridad

Proyecto académico para **uso local**. No tiene autenticación y usa el servidor de desarrollo de Flask: no lo expongas a internet. Los datos de estudiantes son ficticios.

