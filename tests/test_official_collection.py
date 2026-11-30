import json
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]

class OfficialCollectionTests(unittest.TestCase):
    def test_capture_matches_published_columns_and_dates(self):
        cfg=json.loads((ROOT/'feature.json').read_text())
        target=ROOT/'web'/cfg['route']
        data=json.loads((target/'records.json').read_text())
        self.assertTrue(data['period'] and data['checked'] and data['rows'])
        self.assertEqual(data['columns'],cfg['columns'])
        self.assertTrue(all(len(row)==len(cfg['columns']) for row in data['rows']))
        self.assertIn('https://coolcode.ca/'+cfg['repo']+'/'+cfg['route']+'/',(target/'index.html').read_text())

    def test_volume_totals_keep_substances_and_source_missing_reasons_separate(self):
        import sys
        from decimal import Decimal
        sys.path.insert(0, str(ROOT/'scripts'))
        from pipeline_summary import company_summary
        def incident(substance, volume):
            return ['1','Ontario','2025','Town','A','Release','Closed',substance,'','',volume]
        rows = [incident('Water', '10.5000'), incident('Water', '0.0001'),
                incident('Gas', '0.0000'), incident('Water', 'Not Provided'),
                incident('Not Applicable', 'Not Applicable')]
        company, (count, known, volumes) = company_summary(rows)[0]
        self.assertEqual((company, count, known), ('A', 5, 3))
        self.assertEqual(dict(volumes), {'Water': Decimal('10.5001'), 'Gas': Decimal('0')})
