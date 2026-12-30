"""Local analysis of per-trip totals exported by the Bluelink app."""

import math
import unicodedata


def normalize(value):
    text = unicodedata.normalize("NFKD", str(value or "").lower())
    return "".join(char for char in text if char.isalnum())


HEADERS = (
    {"distancekm", "distanciakm"},
    {"energyusagekwh", "consumodeenergiakwh", "usodeenergiakwh", "energiaconsumidakwh"},
    {"recuperationkwh", "recuperacionkwh", "energiarecuperadakwh", "regeneracionkwh"},
)


def number(value):
    result = float(str(value).strip().replace(",", "."))
    if not math.isfinite(result):
        raise ValueError
    return result


def read_rows(rows):
    indexed = enumerate(rows, start=1)
    for _, row in indexed:
        labels = [normalize(cell) for cell in row]
        columns = [[i for i, label in enumerate(labels) if label in names]
                   for names in HEADERS]
        if all(len(matches) == 1 for matches in columns):
            distance, usage, regen = (matches[0] for matches in columns)
            break
    else:
        raise ValueError("Check Excel headers and units / Revisa las cabeceras y unidades del Excel")

    trips = []
    for index, row in indexed:
        if all(cell is None or cell == "" for cell in row):
            continue
        try:
            raw = row[distance]
            if str(raw).strip().lower() in {"less than 1 km", "menos de 1 km", "<1 km", "< 1 km"}:
                km = None
            else:
                km = number(raw)
                if km < 0:
                    raise ValueError
            trips.append((index, km, number(row[usage]), number(row[regen])))
        except (ValueError, IndexError):
            raise ValueError(f"Invalid Excel row / Fila incorrecta {index}") from None
    if not trips:
        raise ValueError("No trips / Sin trayectos")
    return trips


def report_excel(path):
    try:
        from openpyxl import load_workbook
    except ImportError:
        raise ValueError("Install / Instala openpyxl (python -m pip install openpyxl)") from None

    try:
        book = load_workbook(path, read_only=True, data_only=True, keep_links=False)
        try:
            rows = list(book.active.values)
        finally:
            book.close()
    except Exception:
        raise ValueError("Cannot read XLSX / No se puede leer el XLSX") from None

    trips = read_rows(rows)
    print("Excel | motorConsumption unavailable / sin desglose de motor")
    print("Row/Fila       km   Usage kWh   Regen kWh   km/kWh   kWh/100 km")
    for index, km, usage, regen in sorted(trips, key=lambda t: t[1] or 0, reverse=True):
        distance = "<1" if km is None else f"{km:.1f}"
        efficiency = intensity = "-"
        if km and usage > 0:
            efficiency = f"{km / usage:.2f}"
            intensity = f"{100 * usage / km:.2f}"
        print(f"{index:8} {distance:8} {usage:11.2f} {regen:11.2f} {efficiency:8} {intensity:12}")
    long = [usage for _, km, usage, _ in trips if km and km > 200]
    print(f"> 200 km   {len(long)}/{len(trips)}")
    if long:
        print(f"Usage / Uso (> 200 km)   {min(long):.2f} … {max(long):.2f} kWh")
    return 0
