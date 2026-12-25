"""Generate a Shadowrocket profile from local settings and reviewed rule types."""
from pathlib import Path
from urllib.request import urlopen
import ipaddress
import re
import sys

ROOT = Path(__file__).resolve().parent
URL = 'https://johnshall.github.io/Shadowrocket-ADBlock-Rules-Forever/sr_top500_banlist_ad.conf'
NEWS = 'RULE-SET,https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/Shadowrocket/AppleNews/AppleNews.list,PROXY'

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def read(name):
    return (ROOT / name).read_text(encoding='utf-8').strip()

def lines(section):
    return [l.strip() for l in section.splitlines() if l.strip() and not l.lstrip().startswith(('#',';'))]

def parse_personal(text):
    entries = lines(text)
    require(entries and entries[0]=='[Skip]' and entries.count('[Rule]')==1,
            'Expected [Skip] then [Rule] in personal.ini')
    split = entries.index('[Rule]')
    skip = entries[1:split]
    custom = {}
    for line in entries[split+1:]:
        parts = [x.strip() for x in line.split(',')]
        require(len(parts) in (3,4), 'Invalid rule: '+line)
        kind, value, policy = parts[0].upper(),parts[1].lower(),parts[2].upper()
        require(policy in ('DIRECT','PROXY','REJECT'), 'Invalid policy: '+line)
        if kind in ('IP-CIDR','IP-CIDR6'):
            network = ipaddress.ip_network(value)
            require(network.version == (4 if kind=='IP-CIDR' else 6), 'Wrong IP version: '+line)
            require(len(parts)==3 or parts[3].lower()=='no-resolve', 'Invalid option: '+line)
            value = str(network)
        else:
            require(kind in ('DOMAIN','DOMAIN-SUFFIX','DOMAIN-KEYWORD') and len(parts)==3
                    and re.fullmatch(r'[a-z0-9_.-]+',value), 'Invalid personal rule: '+line)
        key = (kind,value)
        normalized = ','.join([kind,value,policy]+(['no-resolve'] if len(parts)==4 else []))
        require(key not in custom or custom[key]==normalized, 'Conflicting rules: '+line)
        custom[key]=normalized
    return skip,list(custom.values())

def merge_skip(head, source, skip):
    pat=r'(?im)^skip-proxy[ \t]*=[ \t]*(.*)$'
    upstream=re.findall(pat,source.split('[Rule]')[0])
    require(len(upstream)==1 and head.count('{{skip}}')==1,'Check skip-proxy settings')
    hosts={}
    for raw in upstream[0].split(',')+skip:
        host=raw.strip().lower()
        if '/' in host or ':' in host:
            host=str(ipaddress.ip_network(host,strict=True)) if '/' in host else str(ipaddress.ip_address(host))
        else:
            require(re.fullmatch(r'(?:\*\.)?[a-z0-9_.-]+',host),'Invalid skip item: '+raw)
        hosts[host]=None
    return head.replace('{{skip}}',', '.join(hosts))

def generate(source):
    require(source.count('[Rule]') == 1 and source.count('[URL Rewrite]') == 1, 'Unexpected upstream sections')
    body = source.split('[Rule]')[1].split('[URL Rewrite]')[0]
    rules = lines(body)
    require(rules and rules[-1].upper() == 'FINAL,DIRECT', 'Missing direct fallback')
    require(rules.count(NEWS) == 1, 'Unexpected external list')
    for line in rules[:-1]:
        require(line == NEWS or re.fullmatch(r'(DOMAIN-SUFFIX|DOMAIN-KEYWORD|IP-CIDR),[^,\s]+,(PROXY|REJECT)',line,re.I), 'Unexpected rule: '+line[:80])
    for policy, minimum in [('PROXY',15000),('REJECT',30000)]:
        require(sum(l.upper().endswith(','+policy) for l in rules)>=minimum,'Unexpected drop in '+policy)
    skip, custom = parse_personal(read('personal.ini'))
    head = merge_skip(read('general.ini'),source,skip)
    credit=['# Adapted from Moshel and Johnshall, Shadowrocket-ADBlock-Rules-Forever', '# '+URL,
            '# CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/',
            '# Modified: local settings, skip-proxy and priority rules.']
    stamp=re.search(r'(?m)^# build time: UTC [0-9: -]+$',source)
    if stamp:credit.append(stamp[0])
    return '\n'.join(credit+['',head,'','[Rule]','# Personal']+custom+['','# Upstream',body.strip(),'',read('footer.ini'),''])

if __name__=='__main__':
    if len(sys.argv)==2:
        src=Path(sys.argv[1]).read_text(encoding='utf-8')
    else:
        with urlopen(URL,timeout=45) as response:
            src=response.read(12_000_000).decode('utf-8-sig')
    profile=generate(src)
    out=ROOT/'public'
    out.mkdir(exist_ok=True)
    tmp=out/'shadowrocket.conf.tmp'
    tmp.write_text(profile,encoding='utf-8')
    tmp.replace(out/'shadowrocket.conf')
    (out/'index.html').write_text('<meta charset="utf-8"><a href="shadowrocket.conf">Shadowrocket 配置</a>',encoding='utf-8')
    print('Generated public/shadowrocket.conf',len(profile.splitlines()),'lines')
