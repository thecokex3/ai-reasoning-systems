"""EVA4: tres sistemas de producción con interfaz Rich. Python 3.10+.
La demostración de síntomas NO realiza diagnósticos médicos.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import FrozenSet, Iterable

from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.rule import Rule
from rich.table import Table


@dataclass(frozen=True)
class Regla:
    codigo: str
    condiciones: FrozenSet[str]
    conclusion: str
    explicacion: str


@dataclass(frozen=True)
class EvaluacionMedica:
    sintomas: FrozenSet[str]
    coincidencias: tuple[Regla, ...]
    senales_alarma: tuple[str, ...]
    nivel: str
    recomendacion: str


@dataclass(frozen=True)
class EvaluacionCursos:
    nota: float
    intereses: FrozenSet[str]
    recomendaciones: tuple[str, ...]
    reglas: tuple[str, ...]


@dataclass(frozen=True)
class EvaluacionHardware:
    problemas: FrozenSet[str]
    acciones: tuple[str, ...]
    reglas: tuple[str, ...]


# Base de conocimiento: M1/M2, C1/C2 y H1/H2 reproducen la consigna.
# Los demás antecedentes amplían el prototipo con fines exclusivamente didácticos.
REGLAS_MEDICAS: tuple[Regla, ...] = (
    Regla("M1", frozenset({"fiebre", "tos_seca"}),
          "Patrón compatible con un cuadro respiratorio", "Fiebre Y tos seca"),
    Regla("M2", frozenset({"fiebre", "dolor_cabeza"}),
          "Patrón compatible con un síndrome gripal", "Fiebre Y dolor de cabeza"),
    Regla("M3", frozenset({"congestion_nasal", "estornudos"}),
          "Patrón de vías respiratorias altas", "Congestión nasal Y estornudos"),
    Regla("M4", frozenset({"tos_seca", "dolor_garganta"}),
          "Patrón de irritación de garganta", "Tos seca Y dolor de garganta"),
)
SINTOMAS_VALIDOS = frozenset({
    "fiebre", "fatiga", "dolor_muscular", "tos_seca", "tos_productiva",
    "congestion_nasal", "estornudos", "dolor_cabeza", "dolor_garganta",
    "dificultad_respirar", "dolor_pecho", "confusion", "fiebre_reaparece", "tos_reaparece"
})
SENALES_ALARMA = {
    "dificultad_respirar": "Dificultad para respirar",
    "dolor_pecho": "Dolor o presión persistentes en el pecho",
    "confusion": "Confusión nueva o imposibilidad de mantenerse alerta",
    "fiebre_reaparece": "Fiebre que mejora y luego regresa o empeora",
    "tos_reaparece": "Tos que mejora y luego regresa o empeora",
}
REGLAS_HARDWARE = (
    Regla("H1", frozenset({"pantalla_apagada"}),
          "Comprobar corriente eléctrica, alimentación y conexiones del monitor",
          "Pantalla no enciende"),
    Regla("H2", frozenset({"no_responde"}),
          "Si es seguro hacerlo, intentar un reinicio controlado",
          "El dispositivo no responde"),
    Regla("H3", frozenset({"sobrecalienta"}),
          "Apagar, dejar enfriar y revisar ventilación externa",
          "Sobrecalentamiento"),
    Regla("H4", frozenset({"olor_quemado"}),
          "Suspender uso, cortar alimentación si es seguro y solicitar soporte técnico",
          "Olor a quemado"),
)


def _normalizar(datos: Iterable[str], permitidos: FrozenSet[str]) -> FrozenSet[str]:
    hechos = frozenset(datos)
    if desconocidos := (hechos - permitidos):
        raise ValueError("Hechos no reconocidos: " + ", ".join(sorted(desconocidos)))
    return hechos


def evaluar_sintomas(sintomas: Iterable[str]) -> EvaluacionMedica:
    """Todas las reglas se evalúan, sin excluir las siguientes con elif.
    Advertencia por cantidad = criterio didáctico, NO gravedad clínica real.
    """
    hechos = _normalizar(sintomas, SINTOMAS_VALIDOS)
    disparadas = tuple(r for r in REGLAS_MEDICAS if r.condiciones.issubset(hechos))
    alarmas = tuple(texto for clave, texto in SENALES_ALARMA.items() if clave in hechos)
    if alarmas:
        nivel = "URGENTE"
        consejo = "Busca atención médica inmediata mediante el servicio de urgencias local."
    elif len(disparadas) >= 3:
        nivel = "ELEVADO (académico)"
        consejo = "Se cumplen varios patrones; consulta con personal sanitario para una valoración."
    elif len(disparadas) == 2:
        nivel = "MODERADO (académico)"
        consejo = "Se cumplen dos patrones; valora una consulta profesional si los síntomas persisten."
    elif len(disparadas) == 1:
        nivel = "INFORMATIVO (académico)"
        consejo = "Un patrón no identifica una enfermedad. Consulta si los síntomas preocupan."
    else:
        nivel = "SIN COINCIDENCIAS"
        consejo = "No se activaron reglas; esto NO descarta enfermedades. Consulta ante dudas."
    return EvaluacionMedica(hechos, disparadas, alarmas, nivel, consejo)


def recomendar_cursos(nota: float, intereses: Iterable[str]) -> EvaluacionCursos:
    """Escala local 1,0–7,0. Reglas de producción independientes y acumulativas."""
    if not 1.0 <= nota <= 7.0:
        raise ValueError("La nota debe estar entre 1,0 y 7,0.")
    preferencias = _normalizar(intereses, frozenset({"ciencias", "tecnologia", "matematicas"}))
    cursos, reglas = [], []
    if nota >= 6.0:
        cursos.append("Cursos avanzados")
        reglas.append("C1: promedio sobresaliente ≥ 6,0")
    if "ciencias" in preferencias:
        cursos.extend(("Física", "Química"))
        reglas.append("C2: interés en ciencias")
    if "tecnologia" in preferencias:
        cursos.append("Programación aplicada")
        reglas.append("C3: interés en tecnología (ampliación)")
    if "matematicas" in preferencias:
        cursos.append("Lógica y resolución de problemas")
        reglas.append("C4: interés en matemáticas (ampliación)")
    if not cursos:
        cursos.append("Exploración vocacional inicial")
        reglas.append("C0: alternativa general")
    return EvaluacionCursos(nota, preferencias, tuple(cursos), tuple(reglas))


def diagnosticar_hardware(problemas: Iterable[str]) -> EvaluacionHardware:
    """Dispara múltiples reglas; bloquea reiniciar ante posible daño eléctrico."""
    hechos = _normalizar(problemas, frozenset({
        "pantalla_apagada", "no_responde", "sobrecalienta", "olor_quemado"
    }))
    disparadas = tuple(r for r in REGLAS_HARDWARE if r.condiciones.issubset(hechos))
    if "olor_quemado" in hechos:
        disparadas = tuple(r for r in disparadas if r.codigo != "H2")
    acciones = tuple(r.conclusion for r in disparadas) or (
        "No hay regla aplicable; consultar servicio técnico si persiste el problema.",
    )
    return EvaluacionHardware(hechos, acciones, tuple(r.codigo for r in disparadas))

# Capa de interacción: Rich ofrece paneles, tablas y preguntas multipropósito.
console = Console()


def seleccionar(titulo: str, opciones: dict[str, str]) -> set[str]:
    """Multiselección: 1,3,4 en una sola entrada; 0 = ninguno."""
    tabla = Table(title=titulo, box=box.ROUNDED, header_style="bold cyan")
    tabla.add_column("Nº", justify="center", width=5)
    tabla.add_column("Selección", min_width=32)
    pares = list(opciones.items())
    for n, (_, descripcion) in enumerate(pares, 1):
        tabla.add_row(str(n), descripcion)
    tabla.add_row("0", "Ninguna de las anteriores")
    console.print(tabla)
    console.print("[dim]Puedes marcar varias opciones a la vez: 1,3,4[/dim]")
    numeros = {str(i) for i in range(1, len(pares) + 1)}
    while True:
        respuesta = Prompt.ask("Números separados por coma").replace(";", ",").replace(" ", "")
        if respuesta == "0":
            return set()
        partes = respuesta.split(",")
        if partes and all(p in numeros for p in partes):
            return {pares[int(p) - 1][0] for p in partes}
        console.print("[red]Entrada inválida. Usa números de la tabla o 0.[/red]")


def consultar_sintomas() -> FrozenSet[str]:
    """Pregunta por grupos, profundiza solo en grupos seleccionados y controla alarmas siempre."""
    console.print(Rule("Caso 1 · Orientación académica de síntomas", style="cyan"))
    console.print(Panel(
        "[bold yellow]IMPORTANTE:[/bold yellow] Este sistema no diagnostica enfermedades "
        "ni sustituye una evaluación profesional. Ante síntomas de alarma, busca ayuda urgente.",
        border_style="yellow"))
    sintomas: set[str] = set()
    grupos = seleccionar("1. ¿En qué grupos percibes molestias?", {
        "generales": "Temperatura y malestar general",
        "respiratorios": "Tos, congestión o estornudos",
        "cabeza": "Dolor de cabeza o garganta",
    })
    if "generales" in grupos:
        sintomas.update(seleccionar("2A. Síntomas generales", {
            "fiebre": "Fiebre", "fatiga": "Fatiga", "dolor_muscular": "Dolor muscular"
        }))
    if "respiratorios" in grupos:
        sintomas.update(seleccionar("2B. Síntomas respiratorios", {
            "tos_seca": "Tos seca", "tos_productiva": "Tos con flema",
            "congestion_nasal": "Congestión nasal", "estornudos": "Estornudos"
        }))
    if "cabeza" in grupos:
        sintomas.update(seleccionar("2C. Cabeza y garganta", {
            "dolor_cabeza": "Dolor de cabeza", "dolor_garganta": "Dolor de garganta"
        }))
    # Preguntas de seguimiento condicional: el usuario no ve preguntas irrelevantes.
    if "fiebre" in sintomas and Confirm.ask("¿La fiebre mejoró pero luego regresó o empeoró?", default=False):
        sintomas.add("fiebre_reaparece")
    if ("tos_seca" in sintomas or "tos_productiva" in sintomas) and Confirm.ask(
        "¿La tos mejoró pero luego regresó o empeoró?", default=False
    ):
        sintomas.add("tos_reaparece")
    # La evaluación de urgencia es obligatoria, incluso si no hay grupos seleccionados.
    sintomas.update(seleccionar("3. Señales de alarma: marca todas las presentes", {
        "dificultad_respirar": "Dificultad para respirar",
        "dolor_pecho": "Dolor o presión persistentes en el pecho",
        "confusion": "Confusión nueva o incapacidad para mantenerse alerta",
    }))
    return frozenset(sintomas)


def pantalla_medica() -> None:
    r = evaluar_sintomas(consultar_sintomas())
    color = "red" if r.nivel == "URGENTE" else (
        "yellow" if len(r.coincidencias) > 1 else "cyan"
    )
    console.print(Panel(f"[bold]{r.nivel}[/bold]\n{r.recomendacion}",
                        title="Advertencia", border_style=color))
    tabla = Table(title="Todas las reglas activadas", box=box.SIMPLE_HEAVY)
    tabla.add_column("ID", style="cyan")
    tabla.add_column("Orientación no diagnóstica")
    tabla.add_column("Antecedentes")
    for regla in r.coincidencias:
        tabla.add_row(regla.codigo, regla.conclusion, regla.explicacion)
    if not r.coincidencias:
        tabla.add_row("—", "Sin coincidencias", "No descarta ninguna enfermedad")
    console.print(tabla)
    if r.senales_alarma:
        console.print(Panel("\n".join(f"• {a}" for a in r.senales_alarma),
                            title="Señales de alarma detectadas", border_style="red"))
    console.print("[dim]Advertencia por cantidad de coincidencias: clasificación "
                  "educativa, NO escala de gravedad médica validada.[/dim]")


def pantalla_cursos() -> None:
    console.print(Rule("Caso 2 · Recomendador de cursos", style="cyan"))
    while True:
        try:
            nota = float(Prompt.ask("Promedio 1,0 a 7,0").replace(",", "."))
            if 1.0 <= nota <= 7.0:
                break
        except ValueError:
            pass
        console.print("[red]Nota inválida. Ingresa un número entre 1,0 y 7,0.[/red]")
    intereses = seleccionar("Intereses académicos", {
        "ciencias": "Ciencias", "tecnologia": "Tecnología", "matematicas": "Matemáticas"
    })
    resultado = recomendar_cursos(nota, intereses)
    tabla = Table(title="Cursos recomendados", box=box.ROUNDED)
    tabla.add_column("Nº", justify="center")
    tabla.add_column("Curso")
    for i, curso in enumerate(resultado.recomendaciones, 1):
        tabla.add_row(str(i), curso)
    console.print(tabla)
    console.print(Panel("\n".join(resultado.reglas), title="Reglas activadas", border_style="cyan"))


def pantalla_hardware() -> None:
    console.print(Rule("Caso 3 · Diagnóstico básico de hardware", style="cyan"))
    problemas = seleccionar("Problemas detectados", {
        "pantalla_apagada": "La pantalla no enciende",
        "no_responde": "El dispositivo no responde",
        "sobrecalienta": "Se sobrecalienta",
        "olor_quemado": "Tiene olor a quemado",
    })
    r = diagnosticar_hardware(problemas)
    if "olor_quemado" in r.problemas:
        console.print(Panel("[red bold]No reiniciar ni abrir el equipo.[/red bold] "
                            "Prioriza la seguridad y consulta a un técnico.", border_style="red"))
    tabla = Table(title="Acciones recomendadas", box=box.ROUNDED)
    tabla.add_column("Paso")
    tabla.add_column("Acción")
    for numero, accion in enumerate(r.acciones, 1):
        tabla.add_row(str(numero), accion)
    console.print(tabla)
    console.print(f"[dim]Reglas disparadas: {', '.join(r.reglas) or 'ninguna'}[/dim]")


def main() -> None:
    console.print(Panel("[bold white]SISTEMAS DE RAZONAMIENTO[/bold white]\n"
                        "[cyan]Aplicaciones de Inteligencia Artificial · EVA4[/cyan]",
                        title="INACAP · Proyecto académico", border_style="cyan"))
    while True:
        tabla = Table(title="Menú de casos", box=box.MINIMAL, show_header=False)
        tabla.add_column("Opción", style="bold cyan")
        tabla.add_column("Descripción")
        tabla.add_row("1", "Orientación de síntomas (NO diagnóstico médico)")
        tabla.add_row("2", "Recomendación de cursos")
        tabla.add_row("3", "Diagnóstico de hardware")
        tabla.add_row("0", "Salir")
        console.print(tabla)
        opcion = Prompt.ask("Elige una opción", choices=["0", "1", "2", "3"], default="1")
        if opcion == "0":
            console.print("[green]Programa finalizado.[/green]")
            return
        if opcion == "1":
            pantalla_medica()
        elif opcion == "2":
            pantalla_cursos()
        else:
            pantalla_hardware()
        if not Confirm.ask("¿Volver al menú?", default=True):
            return


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        console.print("\n[yellow]Sesión finalizada por el usuario.[/yellow]")
