import copy
import unittest
from curated_trial import validate_fixture, verdict, STATES, LIGHTING

class Guards(unittest.TestCase):
    def setUp(self):
        self.f={'selection_uses_model_outputs':True,'independent_accuracy_evaluation':False,'cases':[]}
        for l in LIGHTING:
            for s in STATES:
                for _ in range(10):
                    i=len(self.f['cases'])+1
                    self.f['cases'].append(dict(id=f'C{i:03d}',lighting=l,expected=s,source_id=str(i),sha256=str(i)))
    def test_balanced_hundred(self):validate_fixture(self.f)
    def test_missing(self):
        self.f['cases'].pop()
        with self.assertRaises(ValueError):validate_fixture(self.f)
    def test_duplicate_image(self):
        self.f['cases'][1]['sha256']=self.f['cases'][0]['sha256']
        with self.assertRaises(ValueError):validate_fixture(self.f)
    def test_unbalanced(self):
        self.f['cases'][0]['expected']='yellow'
        with self.assertRaises(ValueError):validate_fixture(self.f)
    def test_disclosure(self):
        self.f['selection_uses_model_outputs']=False
        with self.assertRaises(ValueError):validate_fixture(self.f)
    def test_threshold(self):
        invalid={'label':'unknown','id':9999}
        self.assertTrue(verdict([{'passed':i<90} for i in range(100)],invalid))
        self.assertFalse(verdict([{'passed':i<89} for i in range(100)],invalid))
        self.assertFalse(verdict([{'passed':True} for i in range(99)],invalid))
        self.assertFalse(verdict([{'passed':True} for i in range(100)],{'label':'red','id':9999}))

if __name__=='__main__':unittest.main()
