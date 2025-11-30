"""
Script para generar datos de prueba en la base de datos
Crea juegos de ejemplo para las pruebas de carga y estrés

Autor: [Tu nombre]
Fecha: 29 de noviembre de 2025
"""

import sys
import os
from datetime import date, timedelta
import random

# Añadir el directorio padre al path para importar módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import SessionLocal
from models import Juego

# ============================================================================
# DATOS DE EJEMPLO
# ============================================================================

NOMBRES_JUEGOS = [
    "The Legend of Code", "Final Database", "Call of API", 
    "Grand Theft Backend", "The Witcher: Wild Query",
    "Cyberpunk 2077 Lines", "Red Dead Deployment", "Minecraft Server",
    "Among Us Developers", "Fortnite Framework", "League of Languages",
    "Valorant Variables", "Overwatch Objects", "Apex Functions",
    "Counter-Strike: Global Exceptions", "Dota 2 Debug", "Rocket League Refactor",
    "Hades Hell Code", "Hollow Knight Null", "Celeste Compile",
    "Stardew Valley Validation", "Terraria Testing", "Don't Starve Debug",
    "Sekiro: Syntax Dies Twice", "Dark Souls: Prepare to Debug Edition",
    "Elden Ring of Fire(wall)", "Bloodborne Bugs", "Demon's Souls Source",
    "God of War on Warnings", "Spider-Man: Memory Leak",
    "The Last of Us Part Exception", "Uncharted: Legacy of Legacy Code",
    "Horizon Zero Errors", "Ghost of TypeScript", "Death Stranding Deadlock",
    "Control Flow", "Alan Wake Up Call", "Max Payne Points",
    "Portal 2.0", "Half-Life 3: Still Waiting", "Team Fortress Two Factor",
    "Left 4 Dead Threads", "Bioshock Infinite Loop", "Borderlands 3000",
    "Assassin's Creed: Brotherhood of Bugs", "Far Cry for Help",
    "Rainbow Six: Siege of Errors", "Watch Dogs Watch Logs",
    "Splinter Cell: Chaos in Theory", "Metal Gear Solid State",
]

GENEROS = [
    "Acción", "Aventura", "RPG", "FPS", "Estrategia",
    "Simulación", "Deportes", "Carreras", "Puzzle", "Horror",
    "Plataformas", "Metroidvania", "Roguelike", "MOBA", "Battle Royale"
]

PLATAFORMAS = [
    "PC", "PlayStation 5", "Xbox Series X", "Nintendo Switch",
    "PlayStation 4", "Xbox One", "Mobile", "VR", "Steam Deck",
    "Multi-plataforma"
]

# ============================================================================
# FUNCIÓN PRINCIPAL
# ============================================================================

def generar_juegos(cantidad: int = 100, limpiar_antes: bool = False):
    """
    Genera juegos de prueba en la base de datos
    
    Args:
        cantidad: Número de juegos a generar
        limpiar_antes: Si True, elimina todos los juegos existentes
    """
    db = SessionLocal()
    
    try:
        # Limpiar base de datos si se solicita
        if limpiar_antes:
            print("🗑️  Limpiando base de datos...")
            count = db.query(Juego).count()
            db.query(Juego).delete()
            db.commit()
            print(f"✅ Eliminados {count} juegos existentes")
        
        print(f"\n📝 Generando {cantidad} juegos de prueba...")
        
        # Fecha base para generar fechas de lanzamiento
        fecha_base = date(2020, 1, 1)
        juegos_creados = 0
        
        for i in range(cantidad):
            # Seleccionar nombre (con posibilidad de repetir, pero añadiendo número)
            nombre_base = random.choice(NOMBRES_JUEGOS)
            if random.random() > 0.7:  # 30% de probabilidad de añadir número
                nombre = f"{nombre_base} {random.randint(2, 5)}"
            else:
                nombre = nombre_base
            
            # Generar otros atributos aleatorios
            genero = random.choice(GENEROS)
            plataforma = random.choice(PLATAFORMAS)
            
            # Fecha aleatoria entre 2020 y 2025
            dias_random = random.randint(0, 1825)  # 5 años
            fecha_lanzamiento = fecha_base + timedelta(days=dias_random)
            
            # Precio aleatorio entre 9.99 y 69.99
            precio = round(random.uniform(9.99, 69.99), 2)
            
            # Crear juego
            juego = Juego(
                nombre=nombre,
                genero=genero,
                plataforma=plataforma,
                fecha_lanzamiento=fecha_lanzamiento,
                precio=precio
            )
            
            db.add(juego)
            juegos_creados += 1
            
            # Commit cada 50 juegos para mejor rendimiento
            if juegos_creados % 50 == 0:
                db.commit()
                print(f"   ✓ {juegos_creados}/{cantidad} juegos creados...")
        
        # Commit final
        db.commit()
        print(f"\n✅ ¡Generación completada! Total: {juegos_creados} juegos")
        
        # Mostrar estadísticas
        mostrar_estadisticas(db)
        
    except Exception as e:
        print(f"\n❌ Error al generar juegos: {str(e)}")
        db.rollback()
    finally:
        db.close()


def mostrar_estadisticas(db):
    """Muestra estadísticas de la base de datos"""
    print("\n" + "="*60)
    print("📊 ESTADÍSTICAS DE LA BASE DE DATOS")
    print("="*60)
    
    total = db.query(Juego).count()
    print(f"\nTotal de juegos: {total}")
    
    # Juegos por género
    print("\n🎮 Por Género:")
    for genero in GENEROS[:5]:  # Mostrar solo los primeros 5
        count = db.query(Juego).filter(Juego.genero == genero).count()
        if count > 0:
            print(f"   {genero}: {count}")
    
    # Juegos por plataforma
    print("\n🎯 Por Plataforma:")
    for plataforma in PLATAFORMAS[:5]:  # Mostrar solo las primeras 5
        count = db.query(Juego).filter(Juego.plataforma == plataforma).count()
        if count > 0:
            print(f"   {plataforma}: {count}")
    
    # Rango de precios
    print("\n💰 Precios:")
    precios = [j.precio for j in db.query(Juego.precio).all()]
    if precios:
        print(f"   Mínimo: ${min(precios):.2f}")
        print(f"   Máximo: ${max(precios):.2f}")
        print(f"   Promedio: ${sum(precios)/len(precios):.2f}")
    
    print("\n" + "="*60 + "\n")


def limpiar_base_datos():
    """Elimina todos los juegos de la base de datos"""
    db = SessionLocal()
    try:
        count = db.query(Juego).count()
        if count == 0:
            print("ℹ️  La base de datos ya está vacía")
            return
        
        respuesta = input(f"⚠️  ¿Estás seguro de eliminar {count} juegos? (s/n): ")
        if respuesta.lower() == 's':
            db.query(Juego).delete()
            db.commit()
            print(f"✅ {count} juegos eliminados correctamente")
        else:
            print("❌ Operación cancelada")
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        db.rollback()
    finally:
        db.close()


# ============================================================================
# MENÚ INTERACTIVO
# ============================================================================

def menu():
    """Menú interactivo para el usuario"""
    print("\n" + "="*60)
    print("🎮 GENERADOR DE DATOS DE PRUEBA - API DE JUEGOS")
    print("="*60)
    print("\nOpciones:")
    print("  1. Generar 50 juegos")
    print("  2. Generar 100 juegos")
    print("  3. Generar 500 juegos")
    print("  4. Generar cantidad personalizada")
    print("  5. Limpiar base de datos (eliminar todos los juegos)")
    print("  6. Ver estadísticas")
    print("  0. Salir")
    print("="*60)
    
    opcion = input("\nSelecciona una opción: ")
    
    if opcion == "1":
        generar_juegos(50)
    elif opcion == "2":
        generar_juegos(100)
    elif opcion == "3":
        generar_juegos(500)
    elif opcion == "4":
        try:
            cantidad = int(input("¿Cuántos juegos quieres generar?: "))
            limpiar = input("¿Limpiar base de datos antes? (s/n): ").lower() == 's'
            generar_juegos(cantidad, limpiar)
        except ValueError:
            print("❌ Por favor, ingresa un número válido")
    elif opcion == "5":
        limpiar_base_datos()
    elif opcion == "6":
        db = SessionLocal()
        mostrar_estadisticas(db)
        db.close()
    elif opcion == "0":
        print("\n👋 ¡Hasta luego!")
        return False
    else:
        print("❌ Opción no válida")
    
    return True


# ============================================================================
# EJECUCIÓN
# ============================================================================

if __name__ == "__main__":
    print("\n🚀 Iniciando generador de datos de prueba...")
    
    # Verificar conexión a la base de datos
    try:
        db = SessionLocal()
        db.execute("SELECT 1")
        db.close()
        print("✅ Conexión a la base de datos exitosa\n")
    except Exception as e:
        print(f"❌ Error de conexión a la base de datos: {str(e)}")
        print("\n⚠️  Asegúrate de que:")
        print("   1. Docker esté ejecutándose")
        print("   2. El contenedor de PostgreSQL esté activo")
        print("   3. La variable DATABASE_URL esté configurada correctamente\n")
        sys.exit(1)
    
    # Menú interactivo
    continuar = True
    while continuar:
        continuar = menu()
