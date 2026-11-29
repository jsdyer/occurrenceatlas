"""Capture the recent rail window from Transport Canada's Rail Occurrence data layer."""
import json
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "https://services3.arcgis.com/4ctlIwTXTNrszdvn/ArcGIS/rest/services/RODS_EGIS/FeatureServer/0"
FIELDS = ("occ_no", "occ_date", "province", "near_location", "station", "occurrence_type", "acc_inc_type", "OBJECTID")


def query(**params):
    with urlopen(f"{SOURCE}/query?{urlencode(dict(params, f='json'))}", timeout=60) as response:
        body = json.load(response)
    if "error" in body:
        raise ValueError(body["error"])
    return body


def main():
    captured = datetime.now(UTC)
    first_year = captured.year - 2
    where = f"occ_year >= {first_year}"
    expected = query(where=where, returnCountOnly="true")["count"]
    records = {}
    for offset in range(0, expected, 750):
        page = query(where=where, outFields=",".join(FIELDS), returnGeometry="false",
                     orderByFields="OBJECTID", resultOffset=offset, resultRecordCount=750)
        for feature in page["features"]:
            a = feature["attributes"]
            if not a.get("occ_no") or a.get("occ_date") is None:
                continue
            record = {"id": a["occ_no"], "mode": "Rail",
                      "date": datetime.fromtimestamp(a["occ_date"] / 1000, UTC).date().isoformat(),
                      "province": a["province"] or "", "place": a["near_location"] or a["station"] or "",
                      "type": a["acc_inc_type"] or a["occurrence_type"] or "",
                      "category": a["occurrence_type"] or ""}
            existing = records.setdefault(record["id"], record)
            if existing != record:
                raise ValueError(f"Conflicting occurrence fields for {record['id']}")
    if not expected or not records or query(where=where, returnCountOnly="true")["count"] != expected:
        raise ValueError("The rail source changed during collection. Retry the capture.")
    snapshot = {"captured": captured.isoformat(), "firstYear": first_year, "sourceRows": expected, "source": SOURCE,
                "records": sorted(records.values(), key=lambda row: (row["date"], row["id"]), reverse=True)}
    (ROOT / "web/data/rail.json").write_text(json.dumps(snapshot, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(f"Captured {len(records)} distinct rail occurrences from {expected} source rows")


if __name__ == "__main__":
    main()
