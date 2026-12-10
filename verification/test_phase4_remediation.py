"""Regression for stable hypothesis IDs and mathematical evidence identity."""
import copy,json,unittest
from verification.phase4_observations import build,hypothesis,bind_counterexamples,hypothesis_index
from verification.phase4_hypothesis_checker import check

class HypothesisRemediation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.ledger=build()[0]
    def test_semantic_evidence(self):self.assertEqual(check(self.ledger)['performance_examples'],2)
    def test_unknown_id(self):
        with self.assertRaises(ValueError):hypothesis(self.ledger['hypotheses'],'H999')
    def test_duplicate_id(self):
        items=copy.deepcopy(self.ledger['hypotheses']);items.append(copy.deepcopy(items[0]))
        with self.assertRaises(ValueError):hypothesis_index(items)
    def test_order_and_addition(self):
        items=list(reversed(copy.deepcopy(self.ledger['hypotheses'])));items.insert(0,{'id':'H413','counterexamples':[]})
        bind_counterexamples(items,'H409',[{'sentinel':'performance'}])
        self.assertEqual(hypothesis(items,'H409')['counterexamples'],[{'sentinel':'performance'}]);self.assertEqual(hypothesis(items,'H411')['counterexamples'],[])
    def test_semantic_mutation(self):
        bad=copy.deepcopy(self.ledger);items=bad['hypotheses'];a,b=hypothesis(items,'H409'),hypothesis(items,'H411');a['counterexamples'],b['counterexamples']=b['counterexamples'],a['counterexamples']
        with self.assertRaises(ValueError):check(bad)
    def test_record_and_subject_mutations(self):
        for field,value in [('record_ids',['P4-cost-validation-999999']),('n',64),('H',5)]:
            bad=copy.deepcopy(self.ledger);hypothesis(bad['hypotheses'],'H409')['counterexamples'][0][field]=value
            with self.assertRaises(ValueError):check(bad)
        bad=copy.deepcopy(self.ledger);hypothesis(bad['hypotheses'],'H409')['discovery_data'][0]['dataset_sha256']='f'*64
        with self.assertRaises(ValueError):check(bad)

if __name__=='__main__':unittest.main()
