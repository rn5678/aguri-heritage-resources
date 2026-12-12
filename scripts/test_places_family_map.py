import hashlib
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
ASSET = 'assets/maps/burdwan-family-villages-complete.png'

class PlacesFamilyMapTests(unittest.TestCase):
    def test_exact_approved_image(self):
        self.assertEqual(hashlib.sha256((ROOT / ASSET).read_bytes()).hexdigest(),
                         '3190c7cb10483992fbef1db3e58f09b7d109903bf67b8cf7319ef316f569d919')

    def test_bilingual_accessible_map_and_existing_places(self):
        for lang in ('en', 'bn'):
            path = ROOT / 'content' / ('bn/geography.html' if lang == 'bn' else 'geography.html')
            page = path.read_text()
            self.assertEqual(page.count('id="family-villages-map"'), 1)
            self.assertIn(f'src="{ASSET}"', page)
            self.assertIn('width="5280" height="6380"', page)
            self.assertIn('loading="lazy"', page)
            family = page.split('id="family-villages-map"', 1)[1].split('</section>', 1)[0]
            self.assertIn('>Durgagram' if lang == 'en' else '>দুর্গাগ্রাম', family)
            self.assertIn('Hangeshwar Dutta' if lang == 'en' else 'হঙ্গেশ্বর দত্ত', family)
            self.assertIn('href="durgagram-datta-book-review.html"', family)
            for name in (('Rani Devi', 'Jagaddhatri Puja') if lang == 'en' else ('রানি দেবী', 'জগদ্ধাত্রীপুজো')):
                self.assertIn(name, family)
            self.assertEqual(page.count(f'href="{ASSET}"'), 2)
            self.assertIn('https://www.openstreetmap.org/copyright', page)
            self.assertNotIn('reading-old-place-names', page)
            for anchor in ('places-to-explore', 'water-landscape'):
                self.assertIn(f'id="{anchor}"', page)

if __name__ == '__main__':
    unittest.main()
