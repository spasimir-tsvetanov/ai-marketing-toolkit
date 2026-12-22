import sys,unittest,tempfile,csv,json
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import keyword_pipeline as p
T=Path(__file__).resolve().parents[1]/'templates'
class PipelineTests(unittest.TestCase):
 def test_normalization(self):
  self.assertEqual(p.norm('  Office\u200b  CHAIR '),'office chair');self.assertNotEqual(p.norm('cafe'),p.norm('café'))
 def test_matching(self):
  self.assertTrue(p.match_negative('office chair','chair for office','Negative broad'));self.assertFalse(p.match_negative('office chair','chair for office','Negative phrase'));self.assertFalse(p.match_negative('office chair','office chairs','Negative exact'))
 def test_plain(self):
  for x in ['[chair]','+chair','-chair','="x"','"chair"']:self.assertFalse(p.plain(x))
 def test_intake(self):
  with tempfile.TemporaryDirectory() as d:
   f=Path(d)/'input.csv';f.write_text('Keyword,Volume\nChair,10\n chair ,11\n,0\n',encoding='utf8');self.assertEqual(p.intake(SimpleNamespace(input=str(f),out=d,keyword_column=None,market='GB',language='en')),0);r=json.loads((Path(d)/'intake_report.json').read_text());self.assertEqual(r['dispositions'],{'Review':1,'Duplicate':1,'Reject':1})
 def test_editor(self):
  with tempfile.TemporaryDirectory() as d:
   a=SimpleNamespace(input=T/'master.csv',negatives=T/'negatives.csv',account_export=T/'demo_account_export.csv',out=d);self.assertEqual(p.editor(a),0);h,rs=p.read(Path(d)/'editor_positives.csv');self.assertTrue(rs);self.assertTrue(all(x['Status']=='Paused' for x in rs))
 def test_conflict_blocks(self):
  with tempfile.TemporaryDirectory() as d:
   h,rs=p.read(T/'negatives.csv');rs[0].update(keyword='chair',approved='Yes',match_type='Negative broad');f=Path(d)/'n.csv';p.write(f,h,rs,False);a=SimpleNamespace(input=T/'master.csv',negatives=f,account_export=None,out=d);self.assertEqual(p.editor(a),2);self.assertFalse((Path(d)/'editor_positives.csv').exists())
 def test_existing_blocks(self):
  with tempfile.TemporaryDirectory() as d:
   a=SimpleNamespace(input=T/'master.csv',negatives=T/'negatives.csv',account_export=None,out=d);self.assertEqual(p.editor(a),0);a.account_export=Path(d)/'existing.csv';a.account_export.write_bytes((Path(d)/'editor_positives.csv').read_bytes());self.assertEqual(p.editor(a),2);self.assertFalse((Path(d)/'editor_positives.csv').exists())
if __name__=='__main__':unittest.main()
