#!/usr/bin/env python3
"""Offline static lint for mcpServers JSON. Never launches or contacts servers."""
import argparse
import json
import re
import sys
from urllib.parse import urlsplit

VERSION = '0.1.1-candidate'
MAX_BYTES = 262144
MAX_SERVERS = 128

class InvalidInput(ValueError):
    pass

def unique_object(pairs):
    obj = {}
    for k,v in pairs:
        if k in obj:
            raise InvalidInput('DUPLICATE_JSON_KEY')
        obj[k] = v
    return obj

def reject_constant(_):
    raise InvalidInput('NONFINITE_JSON_NUMBER')

def report(issues, count=0, input_ok=True):
    return {'version':VERSION, 'input_ok':input_ok, 'shape_ok':input_ok and not issues,
            'servers_checked':count, 'issues':issues,
            'scope':'Static mcpServers shape checks only; no connectivity, security, authorization or MCP protocol certification.'}

def scan(raw):
    if not isinstance(raw,bytes) or len(raw)>MAX_BYTES:
        return report([{'code':'INPUT_LIMIT'}],input_ok=False)
    try:
        data=json.loads(raw.decode('utf-8'),object_pairs_hook=unique_object,parse_constant=reject_constant)
    except InvalidInput as e:
        return report([{'code':str(e)}],input_ok=False)
    except (ValueError,RecursionError,UnicodeError):
        return report([{'code':'INVALID_JSON'}],input_ok=False)
    if not isinstance(data,dict) or not isinstance(data.get('mcpServers'),dict):
        return report([{'code':'UNSUPPORTED_CONFIG_SHAPE'}],input_ok=False)
    servers=data['mcpServers']
    if len(servers)>MAX_SERVERS:
        return report([{'code':'SERVER_LIMIT'}],input_ok=False)
    issues=[]
    for i,(name,cfg) in enumerate(servers.items(),1):
        def add(code): issues.append({'server_index':i,'code':code})
        if not name.strip(): add('EMPTY_SERVER_NAME')
        if not isinstance(cfg,dict):
            add('INVALID_SERVER_OBJECT'); continue
        command='command' in cfg; remote='url' in cfg
        if command==remote: add('EXACTLY_ONE_TRANSPORT_REQUIRED')
        if command and (not isinstance(cfg['command'],str) or not cfg['command'].strip() or '\x00' in cfg['command']):
            add('INVALID_COMMAND')
        if remote:
            u=cfg['url']
            try:
                if not isinstance(u,str) or any(c.isspace() or ord(c)<32 or ord(c)==127 for c in u): raise ValueError()
                if '\\' in u or re.search(r'%(?![0-9A-Fa-f]{2})', u): raise ValueError()
                parsed=urlsplit(u)
                if parsed.scheme not in ('http','https') or not parsed.hostname or parsed.username is not None or parsed.password is not None or parsed.fragment: raise ValueError()
                port=parsed.port
                if port is not None and port==0: raise ValueError()
            except (ValueError,TypeError,UnicodeError): add('INVALID_HTTP_URL')
        if 'args' in cfg:
            a=cfg['args']
            if not isinstance(a,list) or any(not isinstance(x,str) or '\x00' in x for x in a): add('INVALID_ARGS')
            if remote: add('ARGS_WITH_REMOTE_TRANSPORT')
        for key in ('env','headers'):
            if key in cfg and (not isinstance(cfg[key],dict) or any(not isinstance(v,str) for v in cfg[key].values())):
                add('INVALID_'+key.upper())
    return report(issues,len(servers))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('file',nargs='?',default='-',help='local JSON file, or - for stdin')
    p.add_argument('--version',action='version',version=VERSION)
    a=p.parse_args()
    try:
        if a.file=='-': raw=sys.stdin.buffer.read(MAX_BYTES+1)
        else:
            with open(a.file,'rb') as f: raw=f.read(MAX_BYTES+1)
        result=scan(raw)
    except OSError:
        result=report([{'code':'READ_ERROR'}],input_ok=False)
    print(json.dumps(result,separators=(',',':'),ensure_ascii=True))
    return 0 if result['shape_ok'] else 1 if result['input_ok'] else 2

if __name__=='__main__':
    sys.exit(main())
