"""Harness regression checks. These are NOT functional witness results."""
import copy
import unittest
from evaluate import summarize, sils_verdict

class Gates(unittest.TestCase):
    def setUp(self):
        self.report={'startup_passed':True,'shutdown_passed':True,'explicit_bounded_trial':{'passed':True,'collision_events':0,'max_physical_speed_mps':1.4}}
        self.drive={'passed':True,'stop_confirmed':True,'distance_completed':True,'engaged':True,'requested_distance_m':8,'cap_kmh':5,'distance_m':8.1}
    def test_complete(self): self.assertTrue(sils_verdict(self.report,self.drive))
    def test_absent(self): self.assertFalse(sils_verdict({},{}))
    def test_nan(self):
        self.drive['distance_m']=float('nan'); self.assertFalse(sils_verdict(self.report,self.drive))
    def test_collision(self):
        self.report['explicit_bounded_trial']['collision_events']=1; self.assertFalse(sils_verdict(self.report,self.drive))
    def test_not_stopped(self):
        self.drive['stop_confirmed']=False; self.assertFalse(sils_verdict(self.report,self.drive))
    def test_missing_log(self):
        self.report['report_copy_error']='missing'; self.assertFalse(sils_verdict(self.report,self.drive))
    def test_four_is_not_five(self):
        self.assertEqual(summarize([{'round':i,'status':'PASS'} for i in range(1,5)]),'NOT_PASS')
    def test_duplicate_round(self):
        self.assertEqual(summarize([{'round':1,'status':'PASS'}]*5),'NOT_PASS')
    def test_fail_is_retained(self):
        rows=[{'round':i,'status':'PASS'} for i in range(1,6)]; rows[2]['status']='FAIL'
        self.assertEqual(summarize(rows),'NOT_PASS')
    def test_all_five(self):
        self.assertEqual(summarize([{'round':i,'status':'PASS'} for i in range(1,6)]),'PASS')

if __name__=='__main__':unittest.main()
