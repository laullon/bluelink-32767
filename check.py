"""Check the per-trip motor energy reported by Hyundai Driving Insight."""

import argparse
import getpass
import json
import logging
import math
import sys
import warnings
from datetime import date
from pathlib import Path
from typing import NamedTuple
from urllib.parse import urlencode

SAMPLE = Path(__file__).with_name("sample.json")
LIMIT = 32767
FIELDS = (
    "totalPowerConsumption", "motorConsumption", "climateConsumption",
    "electricDeviceConsumption", "batteryManageConsumption", "regenPower",
)


class Trip(NamedTuple):
    km: float
    total: int
    motor: int
    climate: int
    devices: int
    battery: int
    regen: int

    @property
    def difference(self):
        return self.total - (self.motor + self.climate + self.devices + self.battery)


def parse(payload):
    if isinstance(payload, dict) and "data" in payload:
        payload = payload["data"]
    rows = payload.get("content") if isinstance(payload, dict) else None
    if not isinstance(rows, list) or not rows:
        raise ValueError("No trips in content / Sin trayectos en content")

    trips = []
    for i, row in enumerate(rows, start=1):
        try:
            km = row["drvDist"]
            energy = row["evEnergyUsage"]
            values = [energy[field] for field in FIELDS]
            if type(km) not in (int, float) or not math.isfinite(km) or km < 0:
                raise ValueError
            if any(type(n) is not int for n in values):
                raise ValueError
        except (KeyError, TypeError, ValueError, OverflowError):
            raise ValueError(f"Invalid record / Registro incorrecto #{i}") from None
        trips.append(Trip(km, *values))
    return sorted(trips, key=lambda t: t.km)


def report(trips):
    print("     km   motor   total  climate  devices  battery   regen   delta  [Wh]")
    for t in trips:
        flag = " *" if t.motor == LIMIT else ""
        print(f"{t.km:7.1f} {t.motor:7} {t.total:7} {t.climate:8} {t.devices:8}"
              f" {t.battery:8} {t.regen:7} {t.difference:7}{flag}")
    print(f"\n* motorConsumption = {LIMIT} Wh")
    for label, group in [
        ("> 200 km", [t for t in trips if t.km > 200]),
        ("<= 200 km", [t for t in trips if t.km <= 200]),
        ("Total", trips),
    ]:
        hits = sum(t.motor == LIMIT for t in group)
        print(f"{label:>10}   {hits}/{len(group)}")
    errors = sum(t.difference != 0 for t in trips)
    print(f"delta != 0   {errors}/{len(trips)}")
    return int(errors > 0)


def fetch(day):
    """Use only the account's stored EU trip history. No vehicle commands."""
    logging.disable(logging.CRITICAL)
    try:
        from hyundai_kia_connect_api.HyundaiCciApiEU import HyundaiCciApiEU
    except ImportError:
        raise ValueError("Install / Instala requirements.txt (Python 3.13+)") from None

    class HistoryClient(HyundaiCciApiEU):
        def _register_device(self, token):
            # Skip push notification registration during login.
            pass

    stage = "login / acceso"
    try:
        api = HistoryClient(9, 2, "en")  # EU CCI, Hyundai
        email = input("Hyundai email: ").strip()
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            password = getpass.getpass("Password / Contraseña: ")
        token = api.login(email, password)
        stage = "vehicle / vehículo"
        cars = api.get_vehicles(token)
        if len(cars) == 1:
            car = cars[0]
        else:
            if not cars:
                raise ValueError
            for index, car in enumerate(cars, 1):
                print(index, car.model)
            number = int(input("Vehicle number / Número de vehículo: "))
            if not 1 <= number <= len(cars):
                raise ValueError
            car = cars[number - 1]
        stage = "history / historial"
        query = urlencode({"date": day.strftime("%Y%m%d"), "vin": car.VIN})
        payload = api._di_request(token, car, "/drive-history/trip?" + query)
        if payload is None:
            raise ValueError
        return payload
    except Exception:
        # A library exception may contain a private URL or account details.
        raise ValueError(f"Bluelink error ({stage})") from None


def main():
    parser = argparse.ArgumentParser(description="Bluelink | 32767 Wh")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--json", type=Path, default=SAMPLE, help="Local JSON")
    source.add_argument("--xlsx", type=Path, help="Local Bluelink Excel (.xlsx)")
    source.add_argument("--date", type=date.fromisoformat, metavar="YYYY-MM-DD",
                        help="Online / En línea (Hyundai EU)")
    args = parser.parse_args()
    try:
        if args.xlsx:
            from bluelink_excel import report_excel
            return report_excel(args.xlsx)
        if args.date:
            payload = fetch(args.date)
        else:
            try:
                payload = json.loads(args.json.read_text(encoding="utf-8-sig"))
            except (OSError, ValueError):
                raise ValueError("Cannot read JSON / No se puede leer el JSON") from None
        return report(parse(payload))
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
