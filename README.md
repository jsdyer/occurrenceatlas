# Occurrence Atlas

Filter Canadian transportation occurrences by mode, province, year, place and type. Open an occurrence number for a shareable record view and download the filtered results.

<!-- coolcode:guide -->
Search for derailments in British Columbia or look for the Harbour Princess grounding in Burrard Inlet under Marine. Click an occurrence ID to show its source and share that record. Rail has thousands of rows, while the other modes currently show selected TSB records.
Explore the rail snapshot by province and open selected aviation, marine and pipeline records.
 This table covers incidents reported under the federal regulator’s jurisdiction. Each incident keeps its CER identifier. The tool’s TSB investigations reflect a different reporting process. The published event and cause fields can contain several classifications.
CER pipeline records can be filtered by company and year. The company comparison groups reported cubic metres by substance and gives the number of incidents with a numeric volume.
Air Canada Flight 624’s Halifax investigation includes the airport’s passenger movements in the year of the occurrence.
<!-- /coolcode:guide -->

The rail snapshot uses Transport Canada's public [RODS ArcGIS layer](https://services3.arcgis.com/4ctlIwTXTNrszdvn/ArcGIS/rest/services/RODS_EGIS/FeatureServer/0), based on [TSB rail occurrence data](https://www.tsb.gc.ca/eng/stats/rail/data-5.html). It captures the current year and previous two calendar years from the available layer, excludes rows without a public ID or date and folds duplicate IDs. The publisher’s coordinates may be interpolated. This release omits them. Source-layer dates are represented in UTC.

Marine, pipeline and aviation examples are selected from linked official TSB pages. Official mode-by-mode CSV downloads remain available through the [TSB search guide](https://www.tsb.gc.ca/eng/search/help). The published snapshot is an explorer of covered records and offers no cross-mode denominator.

## Expand or customize

Run `python3 scripts/collect.py` to rebuild the rail snapshot. Add verified official record URLs and fields to `web/data/investigations.json` for the other modes. Run `node --test tests/*.test.mjs`, `python3 -m unittest discover -s tests -v` and `python3 scripts/build.py`. GitHub Actions builds the checked-in data. Data filters run locally.

The offline build also publishes `/records/` and a project sitemap from the same saved data used by the browser. The index links to each reported result, the source and a preselected explorer.

## Canadian pipeline incidents by company and province

Compare federally regulated pipeline incidents by company, reporting year and province. See the substance, reported approximate release volume in cubic metres and contributing factors for each incident. The annual comparison groups numeric volumes by substance and keeps the source’s missing reasons. [Annual company totals](https://coolcode.ca/occurrenceatlas/records/pipeline-company-trends/) · [Open the collection](https://coolcode.ca/occurrenceatlas/pipeline-incidents/).

Edit the source URLs and example in `feature.json`. Run `python3 scripts/refresh_feature.py` to rebuild the saved collection, then run the normal project tests and build. Source dates and field definitions appear beside the results.

The curated [A15H0002 record](https://coolcode.ca/occurrenceatlas/records/a15h0002/) pairs the airport explicitly identified by the TSB with Statistics Canada’s Halifax/Robert L Stanfield International series for 2015. Its passenger total counts enplaned and deplaned passengers, independent of the number aboard the flight.
