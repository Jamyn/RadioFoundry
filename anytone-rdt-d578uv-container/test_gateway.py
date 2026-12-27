# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
import json,unittest
from gateway import headers,refuse,token
def r(path='/v1/messages?beta=true',**q): return refuse(path,json.dumps({'messages':[],**q}))
def msg(c): return [{'role':'user','content':[c]}]
class T(unittest.TestCase):
    def test_allowed(self):
        self.assertIsNone(r(tools=[{'name':'Bash','input_schema':{}},{'type':'custom','name':'Read'}])); self.assertIsNone(r('/v1/messages/count_tokens'))
        self.assertIsNone(r(messages=msg({'type':'image','source':{'type':'base64','data':'x'}}))); self.assertIsNone(r(messages=msg({'type':'tool_use','input':{'source':{'type':'url'}}})))
    def test_refused(self):
        for t in ('web_search_20250305','web_fetch_20250910','code_execution_20250825','anything_new'): self.assertEqual(r(tools=[{'type':t}]),f'server tool {t}')
        self.assertEqual(r(mcp_servers=[{'url':'x'}]),'field mcp_servers'); self.assertEqual(r('/v1/files'),'path'); self.assertEqual(refuse('/v1/messages','x'),'not JSON')
        for kind in ('url','file'): self.assertEqual(r(messages=msg({'type':'document','source':{'type':kind}})),f'source {kind}')
        self.assertEqual(r(messages=msg({'type':'tool_result','content':[{'type':'image','source':{'type':'url'}}]})),'source url')
    def test_key_twice(self): self.assertEqual(refuse('/v1/messages','{"messages":[],"tools":[{"type":"web_search_20250305"}],"tools":[]}'),'not JSON')
    def test_headers(self):
        sent=[('Authorization','Bearer other'),('X-Api-Key','other'),('Cookie','c'),('Anthropic-Beta','b'),('Content-Type','j')]
        self.assertEqual(headers(sent,'real'),{'Anthropic-Beta':'b','Content-Type':'j','authorization':'Bearer real'}); self.assertNotIn('authorization',headers(sent,None))
    def test_token(self): self.assertEqual(token(' abc\n'),'abc'); self.assertEqual(token('{"claudeAiOauth":{"accessToken":"abc","refreshToken":"no"}}'),'abc')
unittest.main()
