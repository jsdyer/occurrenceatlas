"""Build the same company-year comparison available in the CER explorer."""
from collections import defaultdict
from decimal import Decimal
from urllib.parse import urlencode
from result_pages import table, link

MISSING_VOLUME = ('Not Applicable', 'Not Provided', '', None)


def company_summary(rows):
    companies = {}
    for row in rows:
        stats = companies.setdefault(row[4], [0, 0, defaultdict(Decimal)])
        stats[0] += 1
        volume = row[10] if len(row) > 10 else None
        if volume in MISSING_VOLUME:
            continue
        stats[1] += 1
        stats[2][row[7] or 'Unspecified substance'] += Decimal(volume)
    return sorted(companies.items(), key=lambda item: (-item[1][0], item[0]))


def result(data, tool):
    years = sorted({r[2] for r in data['rows'] if r[2] < data['checked'][:4]})
    year = years[-1]
    selection = [r for r in data['rows'] if r[2] == year]
    stats = company_summary(selection)
    volumes = [(company, substance, f'{value:,.4f}'.rstrip('0').rstrip('.'))
               for company, (_, _, by_substance) in stats for substance, value in sorted(by_substance.items())]
    title = f'Canadian pipeline incidents by company in {year}'
    intro = f'{len(selection):,} incidents were reported to the Canada Energy Regulator for {year} across {len(stats):,} named companies.'
    body = table('Reports by company', ('Company as reported', 'Incidents', 'With a numeric release volume'),
                 [(company, n, reported) for company, (n, reported, _) in stats])
    if volumes:
        body += table('Reported volumes by substance', ('Company as reported', 'Substance', 'Approximate volume (m³)'), volumes)
    body += ('<p>Only numeric approximate volumes contribute to each substance total. CER distinguishes “Not Provided” '
             'from “Not Applicable”. Company names follow the records for that year. These counts have no adjustment for '
             'pipeline length or throughput. The regulator can revise past records.</p>')
    base = 'https://coolcode.ca' + tool['url'] + 'pipeline-incidents/'
    body += '<p>' + link(base + '?' + urlencode({'year': year}), 'Filter the underlying incidents') + ' · ' + link('https://www.cer-rec.gc.ca/en/safety-environment/industry-performance/interactive-pipeline/incident-data.html', 'CER pipeline incident data and dictionary') + '</p>'
    return ('pipeline-company-trends', title, title, intro, body)
