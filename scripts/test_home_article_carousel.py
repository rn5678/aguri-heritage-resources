from pathlib import Path
import sys
import unittest
from html.parser import HTMLParser
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from home_article_carousel import articles,render,render_spotlight,spotlight_article,spotlight_articles,article_link,teasers,ROOT
from build import PAGES
class CarouselTests(unittest.TestCase):
 def test_all_editorial_articles_and_profiles_in_both_editions(self):
  en,bn=articles('en',PAGES),articles('bn',PAGES)
  self.assertEqual([x[0] for x in en],[x[0] for x in bn])
  self.assertEqual(len(en),len({x[0] for x in en}))
  self.assertTrue({'origins','person-sandip-nandy','translation-electricity','translation-journal-autobiography','translation-prabasi-book-review'} <= {x[0] for x in en})
  for lang in ('en','bn'):
   for key,title,image in articles(lang,PAGES):
    self.assertTrue(title);self.assertTrue((ROOT/image).is_file())
   out=render(lang,PAGES)
   featured={x[0] for x in spotlight_articles(articles(lang,PAGES))}
   self.assertEqual(out.count('data-home-article-slide'),len(en)-len(featured))
   self.assertEqual(out.count(' hidden'),len(en)-len(featured)-2) # three visible cards, plus controls
   for key in featured:self.assertNotIn(f'data-article-id="{key}"',out)
   self.assertNotIn('story-text',out)
   for restored in ('story-grid home-article-track','class="story-body"','class="story-link"','carousel-controls home-article-controls'):
    self.assertIn(restored,out)
   for control in ('data-home-prev','data-home-next','data-home-pause'):self.assertIn(control,out)
 def test_one_carousel_and_unrelated_content_preserved(self):
  for lang in ('en','bn'):
   s=(ROOT/'content'/('bn' if lang=='bn' else '')/'index.html').read_text()
   self.assertEqual(s.count('<!-- home-article-carousel -->'),1)
   self.assertNotIn('data-story-carousel',s)
   for section in ('quick-links','welcome','resources','invitation'):self.assertIn('class="'+section+'"',s)
 def test_curated_artwork_replaces_dense_charts_and_reading_scans(self):
  expected={'origins':'assets/page-artworks/origins-armoured.webp',
   'military-settlers-bengal':'assets/military-settlers/header.webp',
   'chaitanyapur':'assets/places/chaitanyapur-connections.svg'}
  for slug in ('journal-autobiography','electricity','prabasi-book-review'):
   expected['translation-'+slug]='assets/page-artworks/translation-'+slug+'.webp'
  for lang in ('en','bn'):
   images={k:image for k,_,image in articles(lang,PAGES)}
   for key,image in expected.items():
    if key=='chaitanyapur' and lang=='bn':image=image.replace('.svg','-bn.svg')
    self.assertEqual(images[key],image)
   self.assertEqual(images['person-sandip-nandy'],'assets/people/sandip-nandy.jpg')
 def test_bilingual_teasers_and_localized_future_fallback(self):
  import json
  from unittest.mock import patch
  curated=json.loads((ROOT/'content/home-carousel-teasers.json').read_text())
  for lang in ('en','bn'):
   rows=articles(lang,PAGES);lines=teasers(lang,PAGES)
   for key,_,_ in rows:
    self.assertTrue(lines[key].strip())
    self.assertNotIn('\n',lines[key])
    self.assertEqual(lines[key],curated[key][lang])
   self.assertEqual(render(lang,PAGES).count('class="home-article-teaser"'),len(rows)-len(spotlight_articles(rows)))
  fake={'pages':[{'id':'future-story','en':{'description':'A new story'},'bn':{'description':'একটি নতুন গল্প'}}]}
  with patch('home_article_carousel.load_registry',return_value=fake):
   self.assertEqual(teasers('bn',PAGES)['future-story'],'একটি নতুন গল্প')
  css=(ROOT/'assets/homepage-hero-carousel.css').read_text()
  for rule in ('white-space:nowrap','text-overflow:ellipsis','font-size:13px'):self.assertIn(rule,css)
 def test_fixed_spotlight_uses_publication_not_recent_edit(self):
  rows=articles('en',PAGES)
  import json
  history=json.loads((ROOT/'content/page-history.json').read_text())['pages']
  config=json.loads((ROOT/'content/home-spotlight.json').read_text())
  expected=config.get('article_id') or max((history.get('en/'+key,{}).get('baseline',{}).get('date',''),key) for key,_,_ in rows)[1]
  self.assertEqual(spotlight_article(rows)[0],expected)
  for lang in ('en','bn'):
   hero=render_spotlight(lang,PAGES)
   self.assertEqual(hero.count('data-home-spotlight'),1)
   self.assertNotIn('data-home-article-carousel',hero)
   selected=spotlight_articles(articles(lang,PAGES))
   self.assertEqual(hero.count('data-spotlight-slide'),len(selected))
   self.assertEqual(hero.count(' hidden inert'),len(selected)-1)
   self.assertIn('data-home-controls hidden',hero)
   for key in ('origins','durgagram-datta-book-review','burdwan-fever'):
    self.assertIn(f'data-article-id="{key}"',hero)
    self.assertNotIn(f'data-article-id="{key}"',render(lang,PAGES))
   title=next(row[1] for row in articles(lang,PAGES) if row[0]=='origins')
   self.assertIn(title,hero)
  sample=[('old','Old','x'),('new','New','y')]
  history={'en/old':{'baseline':{'date':'2025-01-01'},'updated':'2027-01-01'},'en/new':{'baseline':{'date':'2026-01-01'}}}
  self.assertEqual(spotlight_article(sample,history,{'article_id':None})[0],'new')
  self.assertEqual(spotlight_article(sample,history,{'article_id':'old'})[0],'old')
  with self.assertRaises(ValueError):spotlight_article(sample,history,{'article_id':'invalid'})
  self.assertEqual(spotlight_articles(sample,history,{'article_id':'old','additional_article_ids':['new','old','new']}),sample)
  with self.assertRaises(ValueError):spotlight_articles(sample,history,{'article_id':'old','additional_article_ids':['invalid']})
 def test_chaitanyapur_spotlight_uses_credited_illustration(self):
  from unittest.mock import patch
  with patch('home_article_carousel.spotlight_article',return_value=('chaitanyapur','Chaitanyapur','assets/places/chaitanyapur-connections.svg')):
   for lang,credit in (('en','Illustration'),('bn','চিত্রায়ণ')):
    markup=render_spotlight(lang,PAGES)
    self.assertIn('assets/places/chaitanyapur-spotlight.webp',markup)
    self.assertIn(credit,markup)
    self.assertNotIn('connections.svg',markup)
  self.assertTrue((ROOT/'assets/places/chaitanyapur-spotlight.webp').is_file())
 def test_durgagram_spotlight_fills_crop_without_changing_other_articles(self):
  from unittest.mock import patch
  with patch('home_article_carousel.spotlight_article',return_value=('durgagram-datta-book-review','Durgagram','assets/places/durgagram/chandra-pukur.webp')):
   for lang in ('en','bn'):
    self.assertIn('data-article-id="durgagram-datta-book-review"',render_spotlight(lang,PAGES))
  css=(ROOT/'assets/homepage-hero-carousel.css').read_text()
  self.assertIn('data-article-id="durgagram-datta-book-review"] img{object-fit:cover;object-position:50% 82%}',css)
  self.assertIn('object-fit:contain;background:#f4f1e9',css)
 def test_english_only_reading_targets_are_explicit_in_bengali(self):
  self.assertEqual(article_link('translation-electricity','bn'),('../translation-electricity.html',' hreflang="en"'))
 def test_responsive_cards_and_original_spotlight_frame_ratio(self):
  css=(ROOT/'assets/homepage-hero-carousel.css').read_text()
  for rule in ('aspect-ratio:4/3','repeat(3,minmax(0,1fr))','max-width:899px','max-width:599px',':focus-within'):
   self.assertIn(rule,css)

 def test_burdwan_fever_uses_focal_cover_in_both_carousels(self):
  from history_hero import IMAGES
  image = IMAGES['burdwan-fever']
  self.assertEqual((image['width'], image['height'], image['image_fit']), (1600, 630, 'cover'))
  self.assertEqual(image['file'], 'assets/burdwan-fever/railway-embankment.jpg')
  home_css = (ROOT/'assets/homepage-hero-carousel.css').read_text()
  hist_css = (ROOT/'assets/history-hero.css').read_text()
  self.assertIn('[data-article-id="burdwan-fever"] img{object-fit:cover;object-position:70% 50%}',home_css)
  self.assertIn('[href="burdwan-fever.html"] .history-hero-media--cover img { object-position: 70% 50%; }',hist_css)
  for lang in ('en','bn'):
   self.assertIn('data-article-id="burdwan-fever" href="burdwan-fever.html"',render_spotlight(lang,PAGES))
if __name__=='__main__':unittest.main()
