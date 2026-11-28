
from datetime import datetime
import re
from bs4 import BeautifulSoup
import requests
from ytmusicapi import YTMusic

fecha = input(
    "¿A qué fecha te gustaría viajar? Escribe la fecha en formato YYYY-MM-DD: "
)
entrada = datetime.strptime(fecha, "%Y-%m-%d")

url = f"https://www.billboard.com/charts/hot-100/{fecha}/"
headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        " (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

respuesta = requests.get(url, headers=headers)
respuesta.encoding = "utf-8"
soup = BeautifulSoup(respuesta.content, "html.parser")

# Filtrar títulos obvios que no son canciones
titulos_excluir = {
    "Gains in Weekly Performance",
    "Additional Awards",
    "Songwriter(s)",
    "Producer(s)",
    "Imprint/Label",
    "Imprint",
    "Label",
}
canciones_titulos = [
    el.get_text(strip=True)
    for el in soup.find_all("h3", id="title-of-a-story")
    if el.get_text(strip=True)
    and el.get_text(strip=True) not in titulos_excluir
][:100] # filtra solo los 100 primeras canciones

# Filtrar artistas: quitar vacíos, números, fechas (ej. 09/05/98) y etiquetas conocidas
textos_ignorar = {
    "NEW",
    "RE-ENTRY",
    "-",
    "LW",
    "PEAK",
    "WEEKS AT NO. 1",
    "WEEKS ON CHART",
    "Songwriter(s)",
    "Producer(s)",
}
canciones_artistas = []
for el in soup.find_all("span", class_="c-label"):
  texto = el.get_text(strip=True)
  if (
      not texto
      or texto in textos_ignorar
      or texto.isdigit()
      or re.match(r"^\d{1,2}/\d{1,2}/\d{2,4}$", texto)
  ):
    continue
  canciones_artistas.append(texto)

# --- COMPROBACIÓN ANTES DE CREAR LA PLAYLIST ---
print(f"Estado HTTP: {respuesta.status_code}")
print("Títulos limpios:", len(canciones_titulos), canciones_titulos[:8])
print("Artistas limpios:", len(canciones_artistas), canciones_artistas[:8])

cancionesyartistas = [
    f"{cancion} {artista}"
    for cancion, artista in zip(canciones_titulos, canciones_artistas)
]
print(f"Parejas listas para buscar: {len(cancionesyartistas)}")
print("Primeras 5 búsquedas:", cancionesyartistas[:5])


yt = YTMusic("browser.json")

playlist_name = f"{fecha} Billboard 100"
playlist = yt.get_library_playlists()

playlist_ya_existe = any(pl.get("title") == playlist_name for pl in playlist)
playlist_id = None
if playlist_ya_existe:
    print(f"La lista '{playlist_name}' ya existe. No se creará un duplicado.")
    for pl in playlist:
        if pl.get("title") == playlist_name:
            playlist_id = pl.get("playlistId")
            break
else:
    playlist_id = yt.create_playlist(
        f"{fecha} Billboard 100",
        f"Top 100 canciones de {fecha}",
        privacy_status="PRIVATE",
    )
    print(f"Lista '{playlist_name}' creada con ID: {playlist_id}")

canciones_id = []
for item in cancionesyartistas:
    try:
        resultados = yt.search(item, filter="songs")
        if resultados and "videoId" in resultados[0]:
            canciones_id.append(resultados[0]["videoId"])
        else:
            print(f"No se encuentra '{item}'")
    except Exception as e:
        print(f"Error buscando '{item}': {e}")

if canciones_id:
    yt.add_playlist_items(playlist_id, canciones_id)
    print(f"Se agregaron {len(canciones_id)} canciones a '{playlist_name}'.")