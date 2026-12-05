"""Build IKB plaintext feeds; standard library only. Run in GitHub Actions."""
import urllib.parse, ipaddress, concurrent.futures, hashlib, json, os, pathlib, re, urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE='https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/'
LABEL=re.compile(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?')
def parse(text, allow_empty=False):
    out=set()
    for line in text.splitlines():
        s=line.split('#',1)[0].strip().lower()
        if not s: continue
        if s.startswith('+.'): s=s[2:]
        if len(s)>253 or not all(LABEL.fullmatch(x) for x in s.split('.')):
            raise ValueError('Unsupported rule syntax: '+repr(s))
        out.add(s)
    if not out and not allow_empty: raise ValueError('Empty feed')
    return out
def covered(domain,owners):
    # IKB matches explicit hostnames; parents do not cover children.
    return domain in owners
def parse_ips(text):
    nets=[]
    for line in text.splitlines():
        line=line.split('#',1)[0].strip()
        if line: nets.append(ipaddress.ip_network(line,strict=True))
    if not nets: raise ValueError('Empty IP source')
    return {v:list(ipaddress.collapse_addresses(n for n in nets if n.version==v)) for v in (4,6)}
def parse_trackers(text):
    domains=set(); addresses=set()
    for line in text.splitlines():
        line=line.strip()
        if not line or line.startswith('#'): continue
        u=urllib.parse.urlsplit(line)
        if u.scheme not in {'http','https','udp','ws','wss'} or not u.hostname or u.username or u.password:
            raise ValueError('Invalid tracker entry')
        host=u.hostname.lower(); port=u.port
        try: addresses.add(str(ipaddress.ip_address(host)))
        except ValueError: domains.update(parse(host))
    if not domains: raise ValueError('Empty tracker domain feed')
    return domains,addresses
def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'ikb-service-rules'}),timeout=60) as r:
        raw=r.read(8_000_001)
    if len(raw)>8_000_000: raise ValueError('Oversize source')
    return raw
def build():
    # Resolve branch once: every category comes from the same upstream commit.
    meta=json.loads(fetch('https://api.github.com/repos/MetaCubeX/meta-rules-dat/commits/meta'))
    commit=meta['sha']
    names=['google','microsoft','apple','apple-cn','geolocation-!cn']
    audit_names=['spotify','telegram','category-ai-!cn','category-games','category-entertainment','youtube']
    names+=audit_names
    urls={n:BASE+commit+'/geo/geosite/'+n+'.list' for n in names}
    urls.update({'ip-'+n:BASE+commit+'/geo/geoip/'+n+'.list' for n in ['cn','google','telegram']})
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        raw=dict(zip(urls,pool.map(fetch,urls.values())))
    sets={n:parse(raw[n].decode('utf-8')) for n in names}
    sets['apple'].update(sets['apple-cn'])
    services=['google','microsoft','apple']
    owners=set().union(*(sets[n] for n in services))
    base_other=set(sets['geolocation-!cn'])
    audit={}
    for n in audit_names:
        missing={d for d in sets[n] if not covered(d,base_other|owners)}
        audit[n]={'source_domains':len(sets[n]),'missing_from_base':len(missing),'added_examples':sorted(missing)[:20]}
        audit[n]['merged_into_other']=n not in ['category-games','category-entertainment']
        if audit[n]['merged_into_other']: base_other.update(sets[n])
    sets['other']={d for d in base_other if not covered(d,owners)}
    firmware_filtered={n:sorted(d for d in sets[n] if '.' not in d) for n in services+['other']}
    for n in services+['other']: sets[n]={d for d in sets[n] if '.' in d}
    baseline=parse((ROOT/'baseline/proxy.txt').read_text())
    direct=set().union(*(parse((ROOT/'overrides'/name).read_text(),allow_empty=True) for name in ['mirrors-direct.txt','trackers-direct.txt']))
    tracker_url='https://cf.trackerslist.com/all.txt'
    tracker_raw=fetch(tracker_url)
    tracker_domains,tracker_ips=parse_trackers(tracker_raw.decode())
    direct.update(tracker_domains)
    before=set().union(*(sets[n] for n in services+['other']))
    additions=baseline-before
    sets['other'].update(additions)
    for n in services+['other']: sets[n].difference_update(direct)
    sets['direct']=direct
    missing=baseline-(set().union(*(sets[n] for n in services+['other']))|direct)
    if missing: raise ValueError('Legacy coverage regression: '+repr(sorted(missing)))
    output=ROOT/'rules'; output.mkdir(exist_ok=True)
    records={}
    for n in services+['other','direct']:
        data=''.join(x+'\n' for x in sorted(sets[n])).encode()
        if not data and n!='direct': raise ValueError('Empty output '+n)
        old=output/(n+'.txt')
        if old.exists():
            oldcount=len(old.read_text().splitlines())
            if oldcount and len(sets[n])<oldcount*0.7:
                raise ValueError('Feed shrank >30%; manual review required: '+n)
        records[n]={'domains':len(sets[n]),'sha256':hashlib.sha256(data).hexdigest(),'expected_chunks_3000':(len(sets[n])+2999)//3000}
    manifest={'upstream_commit':commit,'sources':{n:{'url':urls[n],'sha256':hashlib.sha256(raw[n]).hexdigest()} for n in urls},'outputs':records,'coverage_audit':audit,'legacy_baseline':{'total':len(baseline),'added_to_other':len(additions),'missing':sorted(missing),'explicit_direct':len(baseline&direct)},'tracker_source':{'url':tracker_url,'sha256':hashlib.sha256(tracker_raw).hexdigest(),'domains':len(tracker_domains),'literal_ips':sorted(tracker_ips)},'direct_policy':{'domains':len(direct),'match':'exact','precedence':'removed from every proxy group'},'firmware_filtered_single_labels':firmware_filtered,'domain_match_mode':'exact','source_semantics':{n:{'exact_rows':sum(1 for line in raw[n].decode().splitlines() if line.strip() and not line.strip().startswith(('#','+.'))),'suffix_rows_degraded':sum(1 for line in raw[n].decode().splitlines() if line.strip().startswith('+.'))} for n in names},'note':'Bare domain conversion; exact/suffix distinctions flattened. Validate firmware matching semantics. Exact-host deduplication only; suffix rules emit their base hostname without enumerating subdomains.'}
    ipdir=output/'ip'; ipdir.mkdir(exist_ok=True)
    ipsets={n:parse_ips(raw['ip-'+n].decode()) for n in ['cn','google','telegram']}
    # Validate every family before publishing any IP file. Empty IPv6 is explicit.
    for n,families in ipsets.items():
        for v,nets in families.items():
            target=ipdir/(n+'-v'+str(v)+'.txt')
            oldcount=len(target.read_text().splitlines()) if target.exists() else 0
            if oldcount and len(nets)<oldcount*.7: raise ValueError('IP shrink >30% '+str(target))
    # Validate all inputs before replacing any output. Only a successful workflow commits.
    for n in services+['other','direct']:
        path=output/(n+'.txt'); temp=output/(n+'.txt.new')
        temp.write_text(''.join(x+chr(10) for x in sorted(sets[n]))); os.replace(temp,path)
    manifest['ip_outputs']={}
    for n,families in ipsets.items():
        for v,nets in families.items():
            data=''.join(str(x)+'\n' for x in nets)
            target=ipdir/(n+'-v'+str(v)+'.txt'); target.write_text(data)
            manifest['ip_outputs'][target.name]={'cidrs':len(nets),'sha256':hashlib.sha256(data.encode()).hexdigest(),'empty_family':not bool(nets)}
    manifest['ip_overlap']={}
    for v in (4,6):
        for a,b in [('cn','google'),('cn','telegram'),('google','telegram')]:
            overlaps=sum(any(x.overlaps(y) for y in ipsets[b][v]) for x in ipsets[a][v])
            manifest['ip_overlap'][a+'-'+b+'-v'+str(v)]=overlaps
    (output/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(manifest,ensure_ascii=False,indent=2))
if __name__=='__main__': build()
