import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from contextlib import chdir
from unittest import TestCase
from unittest.mock import patch, Mock

import cloud_scan as c


class CloudTest(TestCase):
    def test_retry(self):
        with TemporaryDirectory() as tmp:
            for f in ('scan-state.json','visits.json','credits.html','visit-evidence.md','clubs.json'):
                shutil.copy(f,tmp)
            with chdir(tmp):
                self.check_retry()

    def check_retry(self):
        state=json.loads(c.STATE.read_text())
        state.update(cloudReady=True,pending=[])
        c.STATE.write_text(json.dumps(state))
        old=state['lastCheckResult']['latestVideoId']
        vid='test1234567'
        streams={vid:dict(videoId=vid,duration=135),old:{}}
        rows=['Erzurum sanal gezisine başladık. Google Maps açtım.',
              'Atatürk Caddesi boyunca ilerleyelim, burada bakalım.',
              'Şimdi Cumhuriyet Meydanı tarafına geçtik.', 'Bitirdik.']
        response=Mock(status_code=200,json=lambda:dict(lang='tr',content=[
            dict(text=s,offset=i*45000) for i,s in enumerate(rows)]))
        with patch.multiple(c, KEY='test',streams=lambda:streams,api_rows=lambda _:[],
                            subtitle_rows=lambda _:[],model=Mock(side_effect=KeyError),
                            get=Mock(side_effect=[TimeoutError,response])):
            c.scan()
            self.assertEqual(json.loads(c.STATE.read_text())['pending'][0]['videoId'],vid)
            c.scan()
            self.assertEqual(json.loads(c.STATE.read_text())['pending'],[])
            self.assertEqual(json.loads(c.VISITS.read_text())['visits'][-1]['videoUrl'],c.WATCH+vid)
            c.scan()
            self.assertEqual(Path('visit-evidence.md').read_text().count(vid),1)
