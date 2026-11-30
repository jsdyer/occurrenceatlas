"""Build summaries of the published rail edition and selected TSB records."""
from collections import Counter, defaultdict
from html import escape
import json
from urllib.parse import urlencode

from result_pages import link, publish, slug, table

RAIL_DATA = "https://www.tsb.gc.ca/eng/stats/rail/data-5.html"
RELATED = {
    "BRITISH COLUMBIA": ("/collisionledger/places/british-columbia/", "/ferryrecord/routes/"),
    "NOVA SCOTIA": ("/bridgeledger/bridges/", "/ferrycountss/"),
}
RELATED_LABELS = {
    "/collisionledger/places/british-columbia/": "Compare B.C. road death and injury rates in Collision Ledger",
    "/ferryrecord/routes/": "Browse B.C. ferry route service histories",
    "/bridgeledger/bridges/": "Read published Nova Scotia bridge inspections",
    "/ferrycountss/": "Explore Halifax and Vancouver harbour ferry boardings",
}
RECORD_NOTES = {
    "M25P0156": "The Harbour Princess grounded near Starboat Cove while approaching Point Atkinson. The TSB page is a published occurrence summary.",
    "M24A0412": "The TSB investigated a fire aboard the fishing vessel Fundy Leader southwest of Cape Sable. The report covers the crew response and the safety issues examined by investigators.",
    "P24H0018": "The TSB investigation covers the rupture and subsequent fire on a NOVA Gas Transmission pipeline near Edson. The linked source includes the completed investigation.",
    "P22H0023": "The TSB found external corrosion led to the rupture and fire on the NOVA Gas Transmission line west of Fox Creek.",
    "A15H0002": "Air Canada Flight 624 struck terrain on approach to runway 05 at Halifax Stanfield. The TSB investigation covers the approach, approach lighting and visibility.",
    "A24W0008": "The investigation examines the departure accident at Fort Smith and includes the aircraft performance analysis and the Board’s findings.",
}
MODE_LINKS = {
    "Marine": ("/spillledger/", "Compare compensation claims in Spill Ledger"),
    "Aviation": ("/strangeskies/", "Browse aviation reports in Strange Skies"),
    "Pipeline": ("/contaminatedplaces/", "Browse the federal contaminated sites inventory"),
}


def explorer(tool, **params):
    return tool["url"] + "?" + urlencode(params)


def publish_profiles(stage, tool):
    rail = json.loads((stage / "data/rail.json").read_text())
    incidents = json.loads((stage / "data/investigations.json").read_text())
    by_area = defaultdict(list)
    for row in rail["records"]:
        by_area[row["province"]].append(row)
    records = []
    for name, rows in sorted(by_area.items()):
        if not name or len(rows) < 20:
            continue
        display = name.title()
        first = min(row["date"] for row in rows)
        last = max(row["date"] for row in rows)
        categories = Counter(row["category"].title() or "Unreported" for row in rows)
        types = Counter(row["type"].title() or "Unreported" for row in rows)
        years = Counter(row["date"][:4] for row in rows)
        title = f"Reported rail accidents and incidents in {display}"
        intro = f"The available rail snapshot for {display} contains {len(rows):,} distinct reported occurrences from {first} to {last}."
        body = table("Reported occurrences by year", ("Year", "Records"), sorted(years.items()))
        body += table("Reported categories", ("Category", "Records"), sorted(categories.items()))
        body += table("Most frequent reported types", ("Occurrence type", "Records"), sorted(types.items(), key=lambda row: (-row[1], row[0]))[:8])
        body += (f'<p>Snapshot retrieved {escape(rail["captured"][:10])} UTC. The figures count records in the Transport Canada RODS layer. '
                 'They are not accident rates and omit occurrences outside the captured window. The latest year can be incomplete.</p>')
        body += '<p>' + link(explorer(tool, mode="Rail", province=name), f"Search and export rail records for {display}") + '</p>'
        body += '<p>' + link(rail["source"], "Transport Canada RODS source layer") + ' · ' + link(RAIL_DATA, "TSB rail data and dictionary") + '</p>'
        if name in RELATED:
            body += '<p>' + ' · '.join(link(path, RELATED_LABELS[path]) for path in RELATED[name]) + '</p>'
        records.append((f"rail-{slug(name)}", f"{display} rail occurrences", title, intro, body))
    for row in incidents:
        code = row["id"]
        title = f'{code} · {row["type"]} near {row["place"].removeprefix("Near ")}'
        if row["place"] == "Off Cape Sable":
            title = f'{code} · {row["type"]} off Cape Sable'
        intro = f'{row["mode"]} occurrence recorded on {row["date"]} in the TSB’s published material.'
        body = table("Published record fields", ("Field", "Value"), (
            ("Place", row["place"]), ("Province or territory", row["province"].title()),
            ("Reported type", row["type"]), ("Source classification", row["category"])))
        if code in RECORD_NOTES:
            body += '<p>' + escape(RECORD_NOTES[code]) + '</p>'
        body += '<p>' + link(row["url"], "Read the original TSB record") + ' · ' + link(explorer(tool, id=code), "Open this record in Occurrence Atlas") + '</p>'
        if traffic := row.get("traffic"):
            body += table("Passenger traffic in the occurrence year",
                          ("Airport", "Calendar year", "Passengers boarded and disembarked"),
                          [(traffic["airport"], traffic["year"], f'{traffic["passengers"]:,}')])
            body += '<p>The airport’s annual movements count boardings and arrivals across all flights. ' + link(traffic["source"], "Statistics Canada table 23-10-0253-01") + ' · ' + link(traffic["history"], "Halifax passenger traffic history") + '</p>'
        mode_path, mode_label = MODE_LINKS[row["mode"]]
        body += '<p>' + link(mode_path, mode_label) + '</p>'
        records.append((code.lower(), f'{code} · {row["type"]}', title, intro, body))
    from pipeline_summary import result
    pipeline = json.loads((stage / "pipeline-incidents/records.json").read_text())
    records.append(result(pipeline, tool))
    publish(stage, tool, "records", "Canadian rail summaries and selected transportation occurrences",
            "Browse rail counts by province and open the selected marine, air and pipeline records. Each result links to the original source and the configured explorer.", records)
