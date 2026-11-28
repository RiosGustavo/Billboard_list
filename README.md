# Billboard Hot 100 to YouTube Music

Script en Python que consulta el ranking histórico **Billboard Hot 100** para una fecha específica (`YYYY-MM-DD`) y crea automáticamente una lista de reproducción privada en **YouTube Music** con las canciones encontradas.

## Tecnologías usadas
- `requests` y `BeautifulSoup` para extraer y limpiar títulos y artistas.
- `ytmusicapi` para buscar las canciones y generar la playlist.

## Uso rápido
1. Instala las dependencias: `pip install requests beautifulsoup4 ytmusicapi`
2. Configura tu sesión de YouTube Music (`browser.json`).
3. Ejecuta `python main.py` o `python billboard.py` e ingresa la fecha deseada.
