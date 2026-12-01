import unittest, json
from mcp_lint import scan

# Synthetic fixtures, no historical or user configuration material.
CASES = [
 ('authority-backslash', 'https://example.invalid\\path', False),
 ('path-backslash', 'https://example.invalid/a\\b', False),
 ('bad-percent-escape', 'https://example.invalid/%ZZ', False),
 ('truncated-percent-escape', 'https://example.invalid/%2', False),
 ('encoded-backslash', 'https://example.invalid/%5C', True),
 ('encoded-space', 'https://example.invalid/%20', True),
 ('ordinary-path', 'https://example.invalid/mcp', True),
 ('query-escape', 'https://example.invalid/mcp?q=%2F', True),
 ('ipv6', 'https://[::1]:443/mcp', True),
 ('http', 'http://localhost:3000/mcp', True),
]
class FrontierTests(unittest.TestCase):
 def test_url_syntax(self):
  for name,url,expected in CASES:
   with self.subTest(name=name):
    raw=json.dumps({'mcpServers':{'test':{'url':url}}}).encode()
    self.assertEqual(scan(raw)['shape_ok'], expected)
