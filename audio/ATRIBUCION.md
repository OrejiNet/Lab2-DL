# Atribución del audio

Las cuatro grabaciones de esta carpeta son las que usa el trabajo. Están **sin
modificar**, tal como las distribuye Jamendo a través del dataset MTG-Jamendo, y se
redistribuyen bajo su licencia Creative Commons, con fines académicos y no
comerciales. La licencia de cada una es la que declara el propio archivo en su
etiqueta de copyright (ID3 `TCOP`/`WCOP`).

| Archivo | Obra | Artista | Álbum (año) | Licencia |
|---|---|---|---|---|
| `track_1373035.mp3` | Menage A Trois | John Russell | *Neopolitan* (2016) | [CC BY-NC-ND 3.0](http://creativecommons.org/licenses/by-nc-nd/3.0/) |
| `track_1373037.mp3` | On The Take | John Russell | *Neopolitan* (2016) | [CC BY-NC-ND 3.0](http://creativecommons.org/licenses/by-nc-nd/3.0/) |
| `track_1369712.mp3` | Bohemian Grove | John Russell | *Silver* (2016) | [CC BY-NC-ND 3.0](http://creativecommons.org/licenses/by-nc-nd/3.0/) |
| `track_1088103.mp3` | SERA D'OTTOBRE - smooth jazz funk mandolin version | Angus & Friends | *revised and corrected vol.3* (2013) | [CC BY-ND 3.0](http://creativecommons.org/licenses/by-nd/3.0/) |

Fuentes: [1373035](http://www.jamendo.com/en/track/1373035) ·
[1373037](http://www.jamendo.com/en/track/1373037) ·
[1369712](http://www.jamendo.com/en/track/1369712) ·
[1088103](http://www.jamendo.com/en/track/1088103).
En los metadatos de MTG-Jamendo, y por eso en los notebooks, el artista de la
cuarta figura como *Angus*.

## Qué no está acá

Las **series extraídas** (`datos/*.csv`) no se versionan. Se regeneran desde estos
MP3 con el script de extracción, y la regeneración es exacta: las diferencias con
las series que usaron los notebooks son del orden de 10⁻⁸.

```bash
cd scripts
python -P 02_extraer_serie.py ../audio/track_1373035.mp3
python -P 02_extraer_serie.py ../audio/track_1373037.mp3
python -P 02_extraer_serie.py ../audio/track_1369712.mp3
python -P 02_extraer_serie.py ../audio/track_1088103.mp3
```

Las otras trece pistas candidatas que se midieron al elegir el dataset tampoco
están; `scripts/01_descargar_audio.py` las baja desde la fuente.
