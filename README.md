# AI Reasoning Systems

Proyecto académico de Aplicaciones de Inteligencia Artificial — Ingeniería en Informática, INACAP (2026).

Prototipo educativo en Python 3.10+ con interfaz Rich y tres dominios: orientación no diagnóstica de síntomas, recomendación de cursos y resolución de fallos de hardware.

## Ejecución en Windows

1. Instalar Python 3.10 o posterior desde https://www.python.org/downloads/ y habilitar «Add Python to PATH» cuando aparezca.
2. Abrir `instalar_y_ejecutar.bat` mediante doble clic. Crea un entorno virtual `.venv`, instala la dependencia desde `requirements.txt` e inicia el programa.
3. Elegir un caso (1, 2 o 3). En las preguntas agrupadas escribir, por ejemplo, `1,3`; el `0` significa ninguna opción.

La primera instalación de Rich necesita Internet. El programa no registra ni envía información personal. Se puede volver al menú para probar otros casos.

**Alternativa manual:** `py -3 -m pip install -r requirements.txt` y `py -3 sistemas_razonamiento.py`.

## Pruebas

En la carpeta del proyecto, tras instalar las dependencias:

`.venv\Scripts\python.exe -m unittest -v test_sistemas.py`

Las 18 pruebas unitarias se ejecutaron correctamente en un entorno Python de revisión. Incluye pruebas de disparo simultáneo de reglas, cambios de nivel por coincidencias, prioridad de alarmas, saltos condicionales de preguntas, recomendación de varios cursos, validación de notas y seguridad ante olor a quemado.

## Compilar un EXE (opcional)

Ejecutar `crear_exe.bat` **desde Windows y tras ejecutar el instalador**. Instala PyInstaller y genera `dist\SistemasDeRazonamiento.exe` para ese sistema. No se distribuye un ejecutable ya compilado porque depende de la plataforma de destino.

## Arquitectura

- **Hechos:** entradas de síntomas, calificaciones/intereses o defectos de hardware.
- **Base de conocimiento:** objetos `Regla` y condiciones de recomendaciones.
- **Motor de inferencia:** `evaluar_sintomas`, `recomendar_cursos` y `diagnosticar_hardware`.
- **Mecanismo de control:** detección de reglas activables, agregación de resultados y precedencia de seguridad.
- **Interfaz:** tablas y paneles Rich. El módulo se puede importar sin iniciar el menú.

## Alcance y advertencia del caso médico

Este es un ejercicio de razonamiento simbólico y **NO diagnostica** gripe, infección u otras patologías. Varias enfermedades diferentes pueden compartir síntomas. El recuento de reglas no es probabilidad ni medida clínica validada de gravedad. Ante dificultad para respirar, dolor o presión persistente en el pecho, confusión nueva u otros signos de emergencia, debe solicitarse atención médica inmediata. Fuente: [CDC — Enfermedades respiratorias](https://www.cdc.gov/respiratory-viruses/es/about/acerca-de-las-enfermedades-respiratorias.html).

## Equipo

Proyecto académico grupal desarrollado por Manuel Valenzuela, Jorge Olivares, Daniel Balcarce, Alexander Méndez y Makarena Burgos.

La compilación del ejecutable en Windows no se ha verificado en esta revisión.
