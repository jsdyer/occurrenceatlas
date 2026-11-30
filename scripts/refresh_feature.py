"""Read one record per CER incident, preserving missing-volume reasons."""
import csv
from decimal import Decimal
from feature_io import refresh

FIELDS = ('Incident Number', 'Province', 'Year', 'Nearest Populated Centre', 'Company',
          'Incident Types', 'Status', 'Substance', 'Detailed what happened', 'Detailed why it happened',
          'Approximate Volume Released (m3)')


def collect(get, config):
    rows = []
    ids = set()
    with get('cer.csv', config['inputs'][0]).open(encoding='cp1252', newline='') as stream:
        reader = csv.DictReader(stream)
        if not set(FIELDS).issubset(reader.fieldnames or []):
            raise ValueError('CER required columns are missing')
        for record in reader:
            row = [record[key].strip() for key in FIELDS]
            incident, _, year = row[:3]
            if not incident or incident in ids or len(year) != 4 or not year.isdigit():
                raise ValueError(f'Invalid or duplicate CER incident {incident!r}')
            ids.add(incident)
            volume = row[-1]
            if volume not in ('Not Provided', 'Not Applicable', ''):
                amount = Decimal(volume)
                if not amount.is_finite() or amount < 0:
                    raise ValueError(f'Invalid CER volume for {incident}')
            rows.append(row)
    years = [r[2] for r in rows]
    return sorted(rows, key=lambda r: (r[2], r[0]), reverse=True), f'CER reporting years {min(years)}–{max(years)}'


if __name__ == '__main__':
    refresh(collect)
