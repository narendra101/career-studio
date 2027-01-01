import unittest
from unittest.mock import patch
import server
from hybrid_search import fts_query, fuse
from field_format import adapt

class DemoTests(unittest.TestCase):
    def test_retrieval(self):
        self.assertIn('platform', [x['id'] for x in server.retrieve('Python analytics React PostgreSQL')])
    def test_no_remote_model_by_default(self):
        with patch.dict('os.environ', {'CAREER_DEMO_MODEL':''}):
            result=server.answer('financial pipelines')
        self.assertIn('pipelines',result['draft'])
        self.assertEqual(result['mode'],'retrieved facts · review required')
    def test_query_is_escaped(self):
        self.assertNotIn('*',fts_query('test OR *'))
    def test_fusion_and_format(self):
        self.assertEqual(fuse([1,0],[(0)],limit=1),[0])
        r=adapt('Notice period (days)',{'answers':['1 month']})
        self.assertEqual(r['answers'],[])
        self.assertEqual(r['choice_kind'],'format_confirmation')

if __name__=='__main__':unittest.main()
