"""Download the OpenFlights route, airport and airline tables.

Source : https://openflights.org/data.html  (raw files hosted in the
         openflights repository: https://github.com/jpatokal/openflights/tree/master/data)
Licence: Open Database License (ODbL) 1.0 - attribution and share-alike.
         See https://opendatacommons.org/licenses/odbl/1-0/
The files are small, so they are committed under data/ and this script only
refreshes them.
Run:  python prepare_data.py
"""
import os
import urllib.request

BASE = "https://raw.githubusercontent.com/jpatokal/openflights/master/data/"
FILES = ["routes.dat", "airports.dat", "airlines.dat"]


def main() -> None:
    os.makedirs("data", exist_ok=True)
    for name in FILES:
        with urllib.request.urlopen(BASE + name, timeout=120) as resp:
            blob = resp.read()
        with open(os.path.join("data", name), "wb") as fh:
            fh.write(blob)
        print(name, len(blob), "bytes")


if __name__ == "__main__":
    main()
