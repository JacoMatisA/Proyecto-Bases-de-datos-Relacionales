"""Cliente interactivo de consola para probar el chatbot de PlayScope sin abrir el navegador."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from Functions.Conexion_Bases_De_Datos import buscar_por_mensaje


def main() -> None:
    print("=== CHATBOT PLAYSCOPE (Escribe 'salir' para terminar) ===")
    print("Ejemplos:")
    print("  - ¿Qué juegos de terror duran menos de 10 horas en historia principal?")
    print("  - ¿Qué juegos similares a Zelda están en PC por 30 dólares o menos?")
    print("  - ¿Qué opinan las reseñas sobre el rendimiento de Cyberpunk 2077?")
    print("  - ¿Qué portada muestra una ciudad futurista de neón azul y amarillo?\n")

    while True:
        pregunta = input("Tú > ").strip()
        if not pregunta or pregunta.lower() in ("salir", "exit", "quit"):
            print("Hasta luego.")
            break
        res = buscar_por_mensaje(pregunta)
        print(f"\nPlayScope [{res['tipo_consulta']} | id_consulta={res['id_consulta']}]:")
        print(res["respuesta"])
        if res["sql_ejecutados"]:
            print("\n  [SQL ejecutado en modo READ ONLY]:")
            for q in res["sql_ejecutados"]:
                print("   ", q.replace("\n", " "))
        print("-" * 70)


if __name__ == "__main__":
    main()
