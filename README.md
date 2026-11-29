# Occurrence Atlas

Filter Canadian transportation occurrences by mode, province, year, place and type. Open an occurrence number for a shareable record view and download the filtered results.

<!-- coolcode:guide -->
Search for derailments in British Columbia or look for the Harbour Princess grounding in Burrard Inlet under Marine. Click an occurrence ID to show its source and share that record. Rail has thousands of rows, while the other modes currently show selected TSB records.
Explore the rail snapshot by province and open selected aviation, marine and pipeline records.
<!-- /coolcode:guide -->

The rail snapshot uses Transport Canada's public [RODS ArcGIS layer](https://services3.arcgis.com/4ctlIwTXTNrszdvn/ArcGIS/rest/services/RODS_EGIS/FeatureServer/0), based on [TSB rail occurrence data](https://www.tsb.gc.ca/eng/stats/rail/data-5.html). It captures the current year and previous two calendar years from the available layer, excludes rows without a public ID or date and folds duplicate IDs. The publisher’s coordinates may be interpolated. This release omits them. Source-layer dates are represented in UTC.

Marine, pipeline and aviation examples are selected from linked official TSB pages. Official mode-by-mode CSV downloads remain available through the [TSB search guide](https://www.tsb.gc.ca/eng/search/help). The published snapshot is an explorer of covered records and offers no cross-mode denominator.

## Expand or customize

Run `python3 scripts/collect.py` to rebuild the rail snapshot. Add verified official record URLs and fields to `web/data/investigations.json` for the other modes. Run `node --test tests/*.test.mjs`, `python3 -m unittest discover -s tests -v` and `python3 scripts/build.py`. GitHub Actions builds the checked-in data. Data filters run locally.

The offline build also publishes `/records/` and a project sitemap from the same saved data used by the browser. The index links to each reported result, the source and a preselected explorer.
