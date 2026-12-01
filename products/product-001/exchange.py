"""Replay a synthetic case without collecting actual config values."""
import argparse
import hashlib
import json
from pathlib import Path
from mcp_lint import scan

def replay(command, url, args, expected):
    cfg = {}
    if command != 'absent':
        cfg['command'] = 'example' if command == 'text' else ''
    if url != 'absent':
        cfg['url'] = 'https://example.invalid/mcp' if url == 'https' else ''
    if args != 'absent':
        cfg['args'] = ['example'] if args == 'list' else 'example'
    raw = json.dumps({'mcpServers':{'example':cfg}}).encode()
    result = scan(raw)
    return {'schema':1, 'lint_sha256':hashlib.sha256(Path(__file__).with_name('mcp_lint.py').read_bytes()).hexdigest(),
            'case':[command,url,args], 'expected':expected, 'observed':'pass' if result['shape_ok'] else 'issue',
            'issue_codes':[issue['code'] for issue in result['issues']]}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for field, choices in [('command',['absent','text','empty']),('url',['absent','https','empty']),
                           ('args',['absent','list','text']),('expected',['pass','issue'])]:
        parser.add_argument(field,choices=choices)
    print(json.dumps(replay(**vars(parser.parse_args())), indent=2))
