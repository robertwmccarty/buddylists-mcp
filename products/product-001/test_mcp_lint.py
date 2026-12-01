import json, unittest, subprocess, sys, socket
from pathlib import Path
from unittest.mock import patch
from mcp_lint import scan, MAX_BYTES, MAX_SERVERS

def cfg(c): return json.dumps({'mcpServers':{'test':c}}).encode()
class Tests(unittest.TestCase):
    def test_cases(self):
        cases=[({'command':'python','args':['-m','example']},True),({'url':'https://example.invalid/mcp'},True),({'command':'a','url':'https://example.invalid'},False),({},False),({'command':None},False),({'command':123},False),({'command':' '},False),({'command':'a\0'},False),({'command':'x','args':'arg'},False),({'command':'x','args':[1]},False),({'command':'x','args':['a\0']},False),({'url':'ftp://x'},False),({'url':'https://'},False),({'url':'https://a:b@x'},False),({'url':'https://x:99999'},False),({'url':'https://x:0'},False),({'url':'https://x/ bad'},False),({'url':'https://x/#x'},False),({'url':'https://x','args':[]},False),({'url':True},False),({'command':'x','env':{'K':42}},False),({'url':'https://x','headers':{'K':42}},False),({'url':'https://x','headers':{'K':'value'}},True)]
        for c,expected in cases:
            with self.subTest(c=c): self.assertEqual(scan(cfg(c))['shape_ok'],expected)
    def test_invalid(self):
        for raw in [b'{}',b'[]',b'{',b'\xff',b'{"mcpServers":{},"mcpServers":{}}',b'{"mcpServers":{"s":{"command":"a","command":"b"}}}',b'{"mcpServers":{},"x":NaN}',b'['*1500+b']'*1500,b' '* (MAX_BYTES+1),json.dumps({'mcpServers':{str(i):{} for i in range(MAX_SERVERS+1)}}).encode()]:
            with self.subTest(size=len(raw)): self.assertFalse(scan(raw)['input_ok'])
    def test_no_secrets(self):
        raw=b'{"mcpServers":{"SECRET_NAME":{"command":"SECRET_COMMAND","env":{"SECRET_KEY":42},"args":["SECRET_ARG"]}}}'
        self.assertNotIn('SECRET_',json.dumps(scan(raw)))
    def test_no_network_or_execution(self):
        with patch.object(socket,'socket',side_effect=AssertionError('network')),patch.object(subprocess,'Popen',side_effect=AssertionError('execution')):
            self.assertTrue(scan(cfg({'url':'https://example.invalid'}))['shape_ok'])
            self.assertTrue(scan(cfg({'command':'do-not-execute'}))['shape_ok'])
    def test_cli(self):
        p=Path(__file__).with_name('mcp_lint.py')
        for raw,code in [(cfg({'command':'x'}),0),(cfg({}),1),(b'{',2)]:
            r=subprocess.run([sys.executable,str(p),'-'],input=raw,capture_output=True,check=False)
            self.assertEqual(r.returncode,code); self.assertIsInstance(json.loads(r.stdout),dict)
    def test_determinism(self):
        raw=cfg({'command':'x','args':[3]})
        self.assertEqual(scan(raw),scan(raw))
    def test_empty(self): self.assertTrue(scan(b'{"mcpServers":{}}')['shape_ok'])
    def test_non_object(self): self.assertFalse(scan(b'{"mcpServers":{"s":null}}')['shape_ok'])
if __name__=='__main__': unittest.main()
