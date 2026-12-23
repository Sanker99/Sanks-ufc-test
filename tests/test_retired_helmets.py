import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from tools import build_lab_experience, stage_test_site

class RetiredHelmets(unittest.TestCase):
    def test_news_refresh_never_requests_helmet_sources(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            (root/'data').mkdir()
            snapshot=root/'data/lab-experience.json'
            snapshot.write_text(json.dumps({'helmets':{'NFL:KC':{'path':'assets/helmets/kc.png'}},'news':{}}))
            response=json.dumps({'articles':[{'headline':'News','published':'2026-12-01','links':{'web':{'href':'https://www.espn.com/story/id/1'}}}]}).encode()
            with patch.object(build_lab_experience,'ROOT',root),patch.object(build_lab_experience,'fetch',return_value=response) as fetch:
                result=build_lab_experience.main()
            self.assertEqual(set(result['news']),{'NFL','NCAA','UFC'})
            self.assertNotIn('helmets',result)
            self.assertEqual(fetch.call_count,3)
            self.assertTrue(all('site.api.espn.com' in call.args[0] for call in fetch.call_args_list))
            self.assertFalse((root/'assets/helmets').exists())

    def test_stage_excludes_legacy_helmet_files_and_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            for subdir in ['assets/helmets','assets/photos','data','work/site/assets/helmets']:
                (root/subdir).mkdir(parents=True)
            (root/'assets/helmets/old.png').write_bytes(b'old')
            (root/'work/site/assets/helmets/old.png').write_bytes(b'old')
            (root/'assets/photos/player.png').write_bytes(b'player')
            (root/'data/athlete-photos.json').write_text('{"photos":{}}')
            (root/'data/lab-experience.json').write_text('{"schema_version":1,"news":{},"helmets":{},"helmet_policy":"legacy","issues":[]}')
            code=['index.html','assets/v5.js','assets/ncaa.js','assets/weather.js','assets/team-identities.js','assets/lab.js','assets/v5.css','assets/lab.css','assets/experience.js','assets/experience.css','assets/live-scores.js','assets/live-scores.css','assets/research-upgrades.js','assets/research-upgrades.css']
            for path in code:(root/path).write_text('')
            with patch.object(stage_test_site,'ROOT',root),patch.object(stage_test_site.subprocess,'check_output',return_value='revision'),patch.object(stage_test_site.urllib.request,'urlopen',side_effect=AssertionError('Unexpected download')):
                stage_test_site.main()
            self.assertFalse((root/'work/site/assets/helmets').exists())
            self.assertTrue((root/'work/site/assets/photos/player.png').exists())
            self.assertEqual(json.loads((root/'work/site/data/lab-experience.json').read_text()),{'schema_version':1,'news':{}})
