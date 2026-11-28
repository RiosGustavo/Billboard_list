import requests
from bs4 import BeautifulSoup
from datetime import datetime
from ytmusicapi import YTMusic

fecha = input("a que año te gustaria viajar? Escriba la fecha en este formato YYYY-MM-DD: ")
entrada = datetime.strptime(fecha, "%Y-%m-%d")


url = f"https://www.billboard.com/charts/hot-100/{fecha}/"
respuesta = requests.get(url)

respuesta.encoding = "utf-8"
web_page = respuesta.text
soup = BeautifulSoup(respuesta.content, "html.parser")
#print(web_page)

canciones_titulos =[]
for titulo in soup.find_all("h3", class_="chart-entry__title"):
    titulos = titulo.getText()
    canciones_titulos.append(titulos)
print(canciones_titulos)

canciones_artistas =[]
for artista in soup.find_all("span", class_="chart-entry__artist"):
    artistas = artista.getText()
    canciones_artistas.append(artistas)
print(canciones_artistas)

cancionesyartistas=[]
for cancion, artista in zip(canciones_titulos, canciones_artistas):
    cancionesyartistas.append(f"{cancion} {artista}")

print(cancionesyartistas)



yt = YTMusic('browser.json')

playlist_name = f"{fecha} Billboard 100"
playlist = yt.get_library_playlists()

playlist_ya_existe = any(pl.get("title") == playlist_name for pl in playlist)
playlist_id = None
if playlist_ya_existe:
    print(f"la lista '{playlist_name}' ya existe. No se creara un duplicado")
    for pl in playlist:
        if pl.get("title") == playlist_name:
            playlist_id = pl.get("playlistId")
            break
else:

    playlist_id = yt.create_playlist(f"{fecha} Billboard 100", f"Top 100 canciones de {fecha}", privacy_status="PRIVATE")
    print(f"lista '{playlist_name}' creado con ID: {playlist_id}")


# print(f"Found {len(playlist)} playlists in your library")

canciones_id = []
for item in cancionesyartistas:
    try:
        resultados = yt.search(item, filter="songs")
        if resultados and "videoId" in resultados[0]:
            canciones_id.append(resultados[0]["videoId"])
        else:
            print(f"no se encuentra en '{item}'")
    except Exception as e:
        print(f"Error buscando '{item}' : {e} ")

if canciones_id:
    yt.add_playlist_items(playlist_id, canciones_id)
    print(f"se agregaron {len(canciones_id)} canciones a '{playlist_name}'. ")