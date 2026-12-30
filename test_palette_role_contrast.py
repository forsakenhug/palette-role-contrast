import json
from pathlib import Path
import subprocess
import sys
import unittest
from palette_role_contrast import ratio,check

PALETTES={'light':{'main':'#ffffff','sidebar':'#eeeeee','text':'#333333','dim':'#999999'},
          'dark':{'main':'#181818','sidebar':'#252525','text':'#eeeeee','dim':'#555555'}}
ROLES=[{'name':'body','fg':'text','bg':'main'},{'name':'heading','fg':'dim','bg':'sidebar'}]


class ContrastTests(unittest.TestCase):
    def test_black_white(self): self.assertAlmostEqual(ratio('#000000','#ffffff'),21)
    def test_identical(self): self.assertAlmostEqual(ratio('#123456','#123456'),1)
    def test_symmetric(self): self.assertEqual(ratio('#102030','#abcdef'),ratio('#abcdef','#102030'))
    def test_threshold(self):
        self.assertLess(ratio('#777777','#ffffff'),4.5); self.assertGreater(ratio('#767676','#ffffff'),4.5)
    def test_near_threshold_not_rounded(self):
        report=check({'p':{'fg':'#777777','bg':'#ffffff'}},[{'name':'label','fg':'fg','bg':'bg'}])
        self.assertEqual(round(report[0]['ratio'],1),4.5); self.assertFalse(report[0]['pass'])
    def test_role_matrix(self):
        report=check(PALETTES,ROLES)
        self.assertEqual(len(report),4)
        self.assertEqual([row['pass'] for row in report],[True,True,False,False])
    def test_role_pair_uses_surface(self):
        palettes={'p':{'primary':'#ffffff','secondary':'#bbbbbb','text':'#666666'}}
        report=check(palettes,[{'name':'main','fg':'text','bg':'primary'},{'name':'sidebar','fg':'text','bg':'secondary'}])
        self.assertEqual([x['pass'] for x in report],[True,False])
    def test_custom_min(self):
        self.assertTrue(check({'p':{'a':'#888888','b':'#ffffff'}},[{'name':'large','fg':'a','bg':'b','min':3}])[0]['pass'])
    def test_missing_token(self):
        with self.assertRaises(ValueError): check({'p':{'main':'#ffffff'}},ROLES)
    def test_invalid_color(self):
        for value in ('#fff','#ffffff80','red'):
            with self.subTest(value=value),self.assertRaises(ValueError): ratio(value,'#000000')
    def test_duplicate_role(self):
        with self.assertRaises(ValueError): check(PALETTES,[ROLES[0],ROLES[0]])
    def test_nonfinite_threshold(self):
        with self.assertRaises(ValueError): check(PALETTES,[{**ROLES[0],'min':float('nan')}])
    def test_cli(self):
        r=subprocess.run([sys.executable,str(Path(__file__).with_name('palette_role_contrast.py'))],input=json.dumps({'palettes':PALETTES,'roles':ROLES}),capture_output=True,text=True)
        self.assertEqual(r.returncode,1); self.assertEqual(len(json.loads(r.stdout)),4)

if __name__=='__main__': unittest.main()
