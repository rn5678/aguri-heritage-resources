import hashlib
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
ASSET = 'assets/maps/burdwan-family-villages-complete.png'

class PlacesFamilyMapTests(unittest.TestCase):
    def test_exact_approved_image(self):
        self.assertEqual(hashlib.sha256((ROOT / ASSET).read_bytes()).hexdigest(),
                         '449825444fb6ece7dd93d1dbe1602d4deb9c880c1c44b166e6c07571711bd769')

    def test_bilingual_accessible_map_and_existing_places(self):
        for lang in ('en', 'bn'):
            path = ROOT / 'content' / ('bn/geography.html' if lang == 'bn' else 'geography.html')
            page = path.read_text()
            self.assertEqual(page.count('id="family-villages-map"'), 1)
            self.assertIn(f'src="{ASSET}?v=449825444fb6"', page)
            self.assertIn('width="5280" height="6767"', page)
            self.assertIn('loading="lazy"', page)
            self.assertIn("খানো" if lang == "bn" else "Khano", page.split('alt="', 1)[1].split('"', 1)[0])
            family = page.split('id="family-villages-map"', 1)[1].split('</section>', 1)[0]
            caption = family.split('<figcaption>', 1)[1].split('</figcaption>', 1)[0]
            self.assertEqual(caption.count('<p>'), 1)
            self.assertIn('https://www.openstreetmap.org/copyright', caption)
            self.assertNotIn('durgagram-datta-book-review', caption)
            self.assertNotIn('bangsha-parichay-aguri-origins', caption)
            self.assertEqual(page.count(f'href="{ASSET}?v=449825444fb6"'), 2)
            self.assertIn('https://www.openstreetmap.org/copyright', page)
            self.assertNotIn('reading-old-place-names', page)
            for anchor in ('places-to-explore', 'water-landscape'):
                self.assertIn(f'id="{anchor}"', page)

if __name__ == '__main__':
    unittest.main()
