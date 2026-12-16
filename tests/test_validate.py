import copy, json, sys, unittest
from datetime import date
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from validate import validate
DATA=json.loads((Path(__file__).resolve().parents[1]/"data/jobs.json").read_text())
TODAY=date.fromisoformat(DATA["last_updated"])
class ValidateTests(unittest.TestCase):
 def test_current_data_valid(self): self.assertEqual(validate(DATA,TODAY),[])
 def test_unknown_referral_rejected(self):
  d=copy.deepcopy(DATA); j=next(x for x in d['listings'] if x['link_type']=='direct'); j['apply_url']+=('&' if '?' in j['apply_url'] else '?')+'ref=someoneelse'; self.assertTrue(validate(d,TODAY))
 def test_referral_must_be_sherif_micro1(self):
  d=copy.deepcopy(DATA); j=next(x for x in d['listings'] if x['link_type']=='referral'); j['apply_url']=j['apply_url'].replace('40f643d1','00000000'); self.assertTrue(validate(d,TODAY))
 def test_duplicate_url_rejected(self):
  d=copy.deepcopy(DATA); d['listings'][1]['apply_url']=d['listings'][0]['apply_url']; self.assertTrue(validate(d,TODAY))
 def test_stale_listing_rejected(self):
  d=copy.deepcopy(DATA); d['listings'][0]['checked_date']='2026-11-01'; self.assertTrue(validate(d,TODAY))
 def test_required_platforms_present(self):
  platforms={x['platform'] for x in DATA['listings']}; self.assertTrue({'Mercor','micro1','Turing','Begun'} <= platforms)
 def test_no_us_only_or_aggregator(self):
  self.assertTrue(all(x['eligibility_group']!='us_only' for x in DATA['listings']))
  self.assertTrue(all('expertwoka' not in x['apply_url'] for x in DATA['listings']))
if __name__=='__main__': unittest.main()
