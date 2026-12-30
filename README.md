# Bluelink registra 32.767 Wh de motor en ocho trayectos largos

**Español** · [English](README.en.md)

## TL;DR

- En **8 de 8 trayectos largos** de un IONIQ 5, Bluelink registró exactamente **32 767 Wh de motor**. Es el máximo de un entero con signo de 16 bits. Hyundai tendría que confirmar si hay un límite y dónde se aplica.
- En 286,4 km, el historial implica **8,19 km/kWh**. La caída de batería sugiere **unos 4,5 km/kWh**.
- Ejecuta `python3 check.py` para reproducir el hallazgo sin cuenta. Para comparar tus viajes sin dar tu contraseña al script, [descarga el Excel de la app](#excel). Para comprobar el valor exacto del motor necesitas el desglose de Driving Insight mediante `--date` o `--json`.

En un Hyundai IONIQ 5 Long Range de 84 kWh, con un motor trasero de 168 kW (228 CV) y Bluelink Lite en España, los ocho trayectos de entre 230 y 289,2 km tienen **exactamente el mismo valor de `motorConsumption`**. El consumo total sí cambia. En un tramo de 286,4 km, ese total implica 8,19 km/kWh, mientras que la caída de batería apunta a unos 4,5 km/kWh.

## Reproducir el hallazgo

Con Python 3.9 o posterior, sin cuenta, conexión ni paquetes adicionales una vez descargado el repositorio.

```sh
git clone https://github.com/laullon/bluelink-32767.git
cd bluelink-32767
python3 check.py
```

El programa marca con un asterisco cada coincidencia exacta y termina con este resumen.

```text
* motorConsumption = 32767 Wh
  > 200 km   8/8
 <= 200 km   0/13
     Total   8/21
delta != 0   0/21
```

Los 200 km solo separan los dos grupos de la muestra. Los otros 13 registros abarcan de 0 a 14,6 km, incluidos cuatro de distancia cero. Faltan trayectos intermedios para localizar el punto a partir del cual aparece el patrón.

## Histórico anonimizado

[La muestra](sample.json) contiene los 21 registros de cuatro días seleccionados del historial de Driving Insight de un único coche. Se conservan seis campos de energía en Wh y la distancia redondeada a 0,1 km. Los registros están ordenados por distancia, sin fechas, rutas ni identificadores. Estos son los ocho trayectos más largos.

| km | Motor (Wh) | Otros consumos (Wh) | Total (Wh) | Regeneración (Wh) |
|---:|---:|---:|---:|---:|
| 230,0 | 32767 | 1666 | 34433 | 8018 |
| 230,6 | 32767 | 535 | 33302 | 5835 |
| 245,1 | 32767 | 970 | 33737 | 5627 |
| 246,5 | 32767 | 1042 | 33809 | 5866 |
| 246,9 | 32767 | 2076 | 34843 | 9967 |
| 247,6 | 32767 | 2672 | 35439 | 7517 |
| 286,4 | 32767 | 2218 | 34985 | 3160 |
| 289,2 | 32767 | 1264 | 34031 | 8077 |

En los 21 registros, `delta` vale cero. Es la diferencia entre `totalPowerConsumption` y la suma de `motorConsumption`, `climateConsumption`, `electricDeviceConsumption` y `batteryManageConsumption`. La regeneración (`regenPower`) se muestra por separado. La suma cuadra incluso cuando el dato del motor parece limitado.

Al contrastar el historial con la exportación de Excel, el consumo total y la regeneración coinciden en los 21 registros tras convertir Wh a kWh y redondear a dos decimales. La repetición de 32767 ya aparece en el historial antes de esa conversión. El Excel original se mantiene privado.

## Comprobación independiente con la batería

En el tramo de 286,4 km, el desglose es `32767 + 1455 + 690 + 73 = 34985 Wh`. La batería pasó aproximadamente del 91–92 % al 12 % sin cargar en ese tramo. Suponiendo 80 kWh útiles y una relación lineal entre porcentaje y energía, la caída de 79–80 puntos equivale a `80 × (0,79–0,80) = 63,2–64,0 kWh`.

| Referencia | Energía | km/kWh | kWh/100 km |
|---|---:|---:|---:|
| Total del historial | 34,985 kWh | 8,19 | 12,22 |
| Estimación por batería | 63,2–64,0 kWh | 4,48–4,53 | 22,07–22,35 |

El total registrado queda alrededor de un 45 % por debajo de esa estimación. Los porcentajes son lecturas recordadas por el conductor y la capacidad útil es un supuesto. El cálculo sirve para contrastar el orden de magnitud. La detección de 32767 es independiente de esos supuestos.

## Qué puede comprobar Hyundai

32767 es el máximo de un entero con signo de 16 bits (`2¹⁵ − 1`). El patrón es compatible con una saturación. La muestra por sí sola no identifica el tipo de dato ni permite ubicar la causa en el vehículo, la transmisión o el servicio. Tampoco permite recuperar los Wh que pudieran faltar.

Pedimos a Hyundai que compare el contador original y el historial antes y después de superar los 32 767 Wh de motor en un único trayecto, confirme las unidades y el tratamiento de la regeneración, y compruebe si se pueden recalcular los totales históricos. Un valor de motor superior a 32767 en otro vehículo o versión ayudaría a delimitar el alcance.

## Privacidad y credenciales

- **Sin conexión.** Con la muestra incluida, `--xlsx` o `--json`, el script no pide credenciales ni envía datos a ningún sitio.
- **Con Bluelink (`--date`).** El script te pedirá en el terminal tu usuario de Bluelink (correo electrónico) y tu contraseña. La contraseña no se muestra mientras la escribes. El cliente envía tus credenciales a Hyundai para iniciar sesión y consulta tus vehículos y el historial de la fecha elegida.
- **Tus resultados se quedan en tu equipo.** El script muestra el análisis en el terminal. No guarda en disco tu usuario, contraseña, tokens de sesión ni las respuestas de Hyundai. Tampoco envía credenciales, datos del coche ni resultados al autor del proyecto, a GitHub ni a otros terceros.

<a id="excel"></a>

## Descargar y analizar el Excel de la app

1. Abre myHyundai (Bluelink), inicia sesión y selecciona tu coche. Busca **Mis viajes** o **Información de conducción**. Si no ves el historial, consulta las [preguntas frecuentes de Hyundai](https://notice.hyundai.com/cci_hyundai_eu/faq/683?country=ES&lang=es).
2. Elige un periodo que incluya algún trayecto largo. Busca la opción de descargar o exportar el historial en Excel, si está disponible en tu versión. Guarda el archivo `.xlsx` en tu ordenador. Para seguir el ejemplo, llámalo `driving.xlsx` y déjalo en Descargas.
3. Busca el tramo que quieras comparar con el cuadro del coche. Usa una sola fila del historial y la lectura del cuadro para ese mismo tramo. Evita mezclar trayectos separados por una recarga.

### Sin Python

En el Excel en inglés, divide `Distance(km)` entre `Energy Usage (kWh)`. Si la distancia está en E, el consumo en G y los datos empiezan en la fila 7, usa `=E7/G7` para km/kWh o `=100*G7/E7` para kWh/100 km. Aplica las fórmulas solo a filas con distancia y consumo numéricos positivos. Deja `Recuperation (kWh)` aparte para reproducir el total publicado.

**Ejemplo.** La app exportó 286 km y 34,99 kWh. La división da **8,17 km/kWh**. La diferencia respecto a 8,19 se explica por el redondeo del Excel. Ese redondeo no explica la distancia hasta los 4,5 km/kWh estimados por batería.

### Con el script, sin contraseña

Desde el directorio del repositorio en macOS o Linux, instala el lector de Excel una vez y ejecuta el análisis.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install "openpyxl>=3.1,<4"
.venv/bin/python check.py --xlsx "$HOME/Downloads/driving.xlsx"
```

El lector abre la hoja activa en modo de solo lectura y muestra los trayectos de mayor a menor distancia, con el número de fila para localizar cada uno. El resumen indica cuántos superan los 200 km y el intervalo de consumo total de esos viajes. Un guion indica que falta una distancia exacta o que la distancia o el consumo no son positivos. Se ha probado con la exportación en inglés y con ejemplos de cabeceras en español. Si el lector no reconoce tu formato, comprueba los nombres y las unidades de las tres columnas.

**Límite del Excel.** La exportación probada no incluye `motorConsumption`. Permite detectar una discrepancia con el cuadro, pero no demostrar que el motor se haya quedado en 32 767 Wh. No subas el Excel a GitHub, ya que puede contener fechas, horas y etiquetas personales.

## Comprobar el motor con Driving Insight

**Archivo local.** Ejecuta `python3 check.py --json /ruta/datos.json`. Usa la estructura de [sample.json](sample.json) o una respuesta con `data.content`. Cada registro necesita `drvDist` en km y los seis enteros en Wh de `evEnergyUsage`. Se admiten valores negativos. El script conserva los valores superiores a 32767. El Excel carece del desglose necesario para esta prueba.

**Consulta opcional a Hyundai Europa.** Requiere Python 3.13 o posterior y el [cliente comunitario](https://github.com/Hyundai-Kia-Connect/hyundai_kia_connect_api). Revisa el código antes de usar tu cuenta. En macOS o Linux, sustituye `AAAA-MM-DD` por el día de un trayecto que ya figure en tu historial.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python check.py --date AAAA-MM-DD
```

Si hay varios coches, elige el número correspondiente. El script omite el registro de notificaciones y no envía órdenes al coche. El acceso depende de la cuenta y de interfaces internas que pueden cambiar. Un error de acceso o un día vacío dejan la prueba sin resultado.

**Pruebas.** Ejecuta `python3 -m unittest -v`. En el modo Excel, 0 indica que el archivo se ha leído correctamente. Con datos de motor, el analizador devuelve 0 si las sumas cuadran, 1 si alguna difiere y 2 si falla la lectura o faltan datos. El asterisco señala la coincidencia con 32767 independientemente del código de salida.

Para comunicar resultados, comparte solo recuentos, modelo y valores de energía revisados. Evita publicar el JSON original, capturas de la cuenta, matrículas, VIN, ubicaciones o credenciales.
