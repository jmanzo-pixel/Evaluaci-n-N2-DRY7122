import requests

API_KEY = "9546f5f2-6c17-4832-8354-46b7de517def"

BASE_URL = "https://graphhopper.com/api/1/route"
GEO_URL  = "https://graphhopper.com/api/1/geocode"

CONSUMO_L_POR_KM = 0.08

def geocodificar(ciudad):
    params = {"q": ciudad + ", Chile", "limit": 1, "key": API_KEY}
    r = requests.get(GEO_URL, params=params)
    r.raise_for_status()
    hits = r.json().get("hits", [])
    if not hits:
        raise ValueError(f"No se encontró la ciudad: {ciudad}")
    punto = hits[0]["point"]
    return punto["lat"], punto["lng"]

def obtener_ruta(lat1, lon1, lat2, lon2):
    params = {
        "point": [f"{lat1},{lon1}", f"{lat2},{lon2}"],
        "vehicle": "car",
        "locale": "es",
        "key": API_KEY,
        "instructions": "true",
    }
    r = requests.get(BASE_URL, params=params)
    r.raise_for_status()
    return r.json()

def formatear_tiempo(ms):
    total_seg = ms / 1000
    horas     = int(total_seg // 3600)
    minutos   = int((total_seg % 3600) // 60)
    segundos  = total_seg % 60
    return horas, minutos, segundos

def imprimir_ruta(data):
    instrucciones = data["paths"][0].get("instructions", [])
    print("\n--- Narrativa del viaje ---")
    for paso in instrucciones:
        distancia_m = paso.get("distance", 0)
        texto       = paso.get("text", "")
        print(f"  {texto} ({distancia_m/1000:.2f} km)")
    print("---------------------------\n")

def calcular_viaje(origen, destino):
    try:
        print(f"\nCalculando ruta: {origen} → {destino} ...")
        lat1, lon1 = geocodificar(origen)
        lat2, lon2 = geocodificar(destino)
        data     = obtener_ruta(lat1, lon1, lat2, lon2)
        path     = data["paths"][0]
        distancia_km = path["distance"] / 1000
        horas, mins, segs = formatear_tiempo(path["time"])
        combustible  = distancia_km * CONSUMO_L_POR_KM
        print(f"\n{'='*40}")
        print(f"  Origen  : {origen}")
        print(f"  Destino : {destino}")
        print(f"{'='*40}")
        print(f"  Distancia      : {distancia_km:.2f} km")
        print(f"  Duración       : {horas} h  {mins} min  {segs:.2f} seg")
        print(f"  Combustible    : {combustible:.2f} litros")
        print(f"{'='*40}")
        imprimir_ruta(data)
    except ValueError as e:
        print(f"[Error] {e}")
    except requests.HTTPError as e:
        print(f"[Error HTTP] {e}")

print("\n=== Evaluación N2 DRY7122 - Consumo de API Pública ===")
calcular_viaje("Santiago", "Ovalle")

print("\nIngresa ciudades (escribe 'q' para salir):\n")
while True:
    origen  = input("Ciudad de Origen  (o 'q' para salir): ").strip()
    if origen.lower() == "q":
        print("Saliendo del programa. ¡Hasta luego!")
        break
    destino = input("Ciudad de Destino (o 'q' para salir): ").strip()
    if destino.lower() == "q":
        print("Saliendo del programa. ¡Hasta luego!")
        break
    calcular_viaje(origen, destino)
    