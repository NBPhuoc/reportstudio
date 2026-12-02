#!/usr/bin/env python3
"""ReportStudio workspace readiness and approval gates. No remote calls or MCP writes."""
import argparse, datetime, hashlib, importlib.util, json, os, shutil, socket, subprocess, sys
from pathlib import Path
import reportstudio as core

TOOLS=Path(__file__).resolve().parent.parent
REQUIRED_ENV={'headless-mcp','source-reading','pdf-render','image-processing','vietnamese-font','scratch-export'}
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def dump(v): return (json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n').encode('utf-8')
def fingerprint(v): return hashlib.sha256(dump(v)).hexdigest()
def write(p,v): core.create_once(p,dump(v)); return p
def text(v): return isinstance(v,str) and bool(v.strip())
def project(root,c): return core.project_path(root,c['project_id'])
def candidate(root,src):
    c=core.read(src); core.validate_context(c); p=project(root,c)
    for d in ('incoming','sources','context','assets/original','assets/processed','bindings','working','checkpoints','previews','qa','exports','decisions'):
        core.safe_under(p,d).mkdir(parents=True,exist_ok=True)
    t=core.safe_under(p,'AGENTS.md')
    if not t.exists(): core.create_once(t,(TOOLS/'references/project-AGENTS.md').read_bytes())
    dest=core.safe_under(p,f'incoming/context-r{c["revision"]:04}-{core.sha(src)}.json'); core.create_once(dest,src.read_bytes()); return dest

def binding_file(p,cpath): return core.safe_under(p,'bindings/'+core.sha(cpath)+'.json')
def load_bindings(p,cpath):
    f=binding_file(p,cpath); return core.read(f) if f.exists() else {'context_sha256':core.sha(cpath),'files':{}}
def bind(root,cpath,kind,id_,rel):
    c=core.read(cpath); maps=core.validate_context(c); p=project(root,c); group='sources' if kind=='source' else 'assets'; core.require(id_ in maps[group],'Unknown '+kind+' ID')
    f=core.safe_under(p,rel); core.require(f.is_file(),'Input file missing: '+rel)
    prefix='sources/' if kind=='source' else 'assets/original/'
    core.require(rel.startswith(prefix),'Use '+prefix+' for immutable originals')
    if maps[group][id_].get('sha256'): core.require(core.sha(f)==maps[group][id_]['sha256'],'Input differs from Web hash')
    data=load_bindings(p,cpath); data['files'][kind+':'+id_]={'path':rel,'sha256':core.sha(f)}
    target=binding_file(p,cpath); target.parent.mkdir(parents=True,exist_ok=True)
    tmp=target.with_suffix('.tmp'); tmp.write_bytes(dump(data)); os.replace(tmp,target); return target

def audit(root,cpath,mode=None,full=False):
    c=core.read(cpath); maps=core.validate_context(c); p=project(root,c); mode=mode or c['mode']; issues=[]; files=load_bindings(p,cpath)
    def gap(code, owner, subject, message, action, spread=None):
        issues.append({'code':code,'owner':owner,'subject':subject,'spread_id':spread,'message':message,'action':action})
    def verify_file(kind,id_,sid,expected=None):
        k=kind+':'+id_; info=files.get('files',{}).get(k)
        if not info:
            gap('file-unbound','local',id_,'No local binding for '+kind,'Copy exact approved file and bind it.',sid); return
        try:
            f=core.safe_under(p,info['path']); prefix='sources/' if kind=='source' else 'assets/original/'
            core.require(info['path'].startswith(prefix),'Wrong input directory')
            actual=core.sha(f); core.require(actual==info['sha256'] and (not expected or actual==expected),'File hash mismatch')
        except (ValueError,OSError,KeyError,TypeError) as e: gap('file-invalid','local',id_,str(e),'Restore exact file or obtain approved revised context.',sid)
    scope=set(maps['spreads']) if full else set(c['change_scope']); core.require(mode in ('page-review','spread-review','batch'),'Unknown execution mode')
    if c['status']!='ready-for-local-review': gap('context-draft','web','context','Context is not ready for local review','Complete decisions in Web and re-export.')
    if not scope: gap('scope-empty','web','context','No target spreads','Specify scope.')
    d=c['design']
    if not d['palette'] or not all(text(d[k]) for k in ('page_format','typography','grid','art_direction')): gap('design-incomplete','web','design','Design system incomplete','Specify format, tokens, grid, typography and art direction.')
    if not any(x['status']=='approved' and x['scope']=='design' for x in c['decisions']): gap('design-unapproved','web','design','No approved global design decision','Record explicit user approval of design system.')
    for sid in sorted(scope):
        s=maps['spreads'][sid]
        if s['status']!='approved' or not any(x['status']=='approved' and x['scope']==sid for x in c['decisions']): gap('layout-unapproved','web',sid,'Layout not explicitly approved','Approve composition and acceptance criteria with user.',sid)
        if not text(s['composition']) or not all(text(x) for x in s['criteria']): gap('layout-incomplete','web',sid,'Composition or criteria empty','Specify concrete layout and measurable criteria.',sid)
        if not s['content_ids']: gap('content-unmapped','web',sid,'No mapped content','Map exact approved content even for cover/chapter opener.',sid)
        v=s.get('visual_plan')
        if not v or not text(v.get('instructions')): gap('visual-unsettled','web',sid,'No explicit visual plan','Specify photo/vector/mixed/text-only and placement instructions.',sid)
        elif v['mode'] in ('photo','mixed') and not s['asset_ids']: gap('visual-assets-missing','web',sid,'Approved visual plan needs assets','Select and approve exact assets.',sid)
        for cid in s['content_ids']:
            item=maps['content'][cid]
            if item['status']!='approved' or not text(item['text']): gap('content-incomplete','web',cid,'Full approved copy missing or not approved','Supply exact approved text with source locator.',sid)
            for srcid in item['source_ids']:
                src=maps['sources'][srcid]
                if src['status']!='verified': gap('source-unverified','web',srcid,'Source not verified','Resolve source evidence.',sid)
                if src['kind']=='user-source' or src['sha256']: verify_file('source',srcid,sid,src['sha256'])
        for rid in s.get('reference_ids',[]):
            ref=maps['sources'][rid]
            if ref['status']!='verified': gap('reference-unverified','web',rid,'Visual reference not verified','Provide exact visual reference.',sid)
            # Reference must be viewable locally; bind the actual preview/file.
            verify_file('source',rid,sid,ref['sha256'])
        for aid in s['asset_ids']:
            a=maps['assets'][aid]
            if a['rights'] not in ('approved','licensed') or a['authenticity']=='unverified': gap('asset-rights-authenticity','web',aid,'Asset rights or identity unresolved','Approve exact asset with provenance and rights evidence.',sid)
            if not text(a.get('license')) or not text(a.get('creator')) or not text(a['notes']): gap('asset-evidence-missing','web',aid,'Missing creator/license/permission evidence','Supply evidence in asset metadata; permission may be documented in notes.',sid)
            verify_file('asset',aid,sid,a.get('sha256'))
    for issue in c['issues']:
        if issue['severity']=='blocker' and issue['status']!='resolved' and (issue['spread_id'] is None or issue['spread_id'] in scope): gap('open-blocker','web',issue['id'],issue['evidence'],issue['action'],issue['spread_id'])
    envfile=core.safe_under(root,'environment/capabilities.json'); env=core.read(envfile) if envfile.exists() else {}
    required=REQUIRED_ENV|({'connected-mcp'} if mode!='batch' else set())
    for k in sorted(required):
        x=env.get(k,{})
        if x.get('result')!='pass' or not text(x.get('evidence')): gap('environment-unverified','local',k,'Environment capability not verified','Run actual smoke test and record evidence in capabilities.json.')
    # Check every registered binding again, even if outside this revision scope.
    for key, info in files.get('files',{}).items():
        try:
            kind, id_=key.split(':',1); core.require(kind in ('source','asset'),'Unknown binding kind'); core.require(id_ in maps['sources' if kind=='source' else 'assets'],'Unknown binding ID'); f=core.safe_under(p,info['path']); core.require(core.sha(f)==info['sha256'],'Bound file changed')
        except (OSError,ValueError,KeyError,TypeError) as e: gap('binding-stale','local',key,str(e),'Restore or rebind exact approved input and seek fresh approval.')
    core.require(files.get('context_sha256')==core.sha(cpath),'Binding/context hash mismatch')
    identity={'project_id':c['project_id'],'revision':c['revision'],'context_sha256':core.sha(cpath),'bindings_sha256':fingerprint(files),'environment_sha256':fingerprint(env),'mode':mode,'scope':sorted(scope)}
    return dict(identity,schema_version='1.0',status='blocked' if issues else 'machine-ready',issues=issues,notice='Machine checks only; semantic source/layout/visual review and actual user approval still required.')

def save_audit(root,cpath,mode=None):
    r=audit(root,cpath,mode); p=project(root,core.read(cpath)); dest=core.safe_under(p,'qa/readiness-'+fingerprint(r)+'.json'); write(dest,r); return r,dest

def approve(root,cpath,mode,instruction,semantic):
    r,_=save_audit(root,cpath,mode); core.require(r['status']=='machine-ready','Context blocked; inspect readiness report'); core.require(text(instruction) and text(semantic),'Actual user instruction and semantic review evidence required')
    p=project(root,core.read(cpath)); identity={k:r[k] for k in ('project_id','revision','context_sha256','bindings_sha256','environment_sha256','mode','scope')}
    record=dict(identity,user_instruction=instruction,semantic_review=semantic,recorded_at=now())
    return write(core.safe_under(p,'decisions/approval-'+fingerprint(identity)+'-'+str(datetime.datetime.now().timestamp()).replace('.','')+'.json'),record)

def gate(root,cpath,approval_path):
    a=core.read(approval_path); r,dest=save_audit(root,cpath,a['mode']); core.require(r['status']=='machine-ready','Blocked; see '+str(dest)); p=project(root,core.read(cpath))
    core.require(approval_path.resolve().is_relative_to((p/'decisions').resolve()),'Approval must be project decision record')
    for k in ('project_id','revision','context_sha256','bindings_sha256','environment_sha256','mode','scope'): core.require(a.get(k)==r[k],'Approval stale or mismatched: '+k)
    core.require(text(a.get('user_instruction')) and text(a.get('semantic_review')),'Approval evidence missing')
    return core.stage(root,cpath)

def doctor(root,port):
    checks={}
    for mod in ('jsonschema','fitz','PIL'):
        checks[mod]={'result':'pass' if importlib.util.find_spec(mod) else 'fail','evidence':'Python import discovery only'}
    for cmd in ('codex','git','gh'):
        path=shutil.which(cmd); checks[cmd]={'result':'pass' if path else 'not-verified','evidence':path or 'Not found in PATH'}
    try:
        with socket.create_connection(('127.0.0.1',port),timeout=1): pass
        checks['control-port']={'result':'pass','evidence':f'Loopback TCP {port} reachable; owner and MCP still unverified'}
    except OSError: checks['control-port']={'result':'not-verified','evidence':f'Loopback TCP {port} unavailable'}
    root.mkdir(parents=True,exist_ok=True); p=core.safe_under(root,'environment/doctor-'+str(datetime.datetime.now().timestamp()).replace('.','')+'.json'); write(p,checks); return p

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--workspace',type=Path,default=Path.cwd()); sp=ap.add_subparsers(dest='cmd',required=True)
    q=sp.add_parser('doctor'); q.add_argument('--port',type=int,default=7979)
    for cmd in ('prepare','audit','bind','approve','gate','make-review'):
        q=sp.add_parser(cmd);q.add_argument('context',type=Path)
        if cmd in ('audit','approve'):q.add_argument('--mode',choices=['page-review','spread-review','batch'])
        if cmd=='bind':q.add_argument('kind',choices=['source','asset']);q.add_argument('id');q.add_argument('path')
        if cmd=='approve':q.add_argument('--user-instruction',required=True);q.add_argument('--semantic-review',required=True)
        if cmd in ('gate','make-review'):q.add_argument('approval',type=Path)
        if cmd=='make-review':q.add_argument('pdf',type=Path);q.add_argument('spec',type=Path)
    a=ap.parse_args();root=a.workspace.resolve()
    try:
        if a.cmd=='doctor':print(doctor(root,a.port))
        elif a.cmd=='prepare':print(candidate(root,a.context))
        elif a.cmd=='bind':print(bind(root,a.context,a.kind,a.id,a.path))
        elif a.cmd=='audit':
            r,path=save_audit(root,a.context,a.mode);print(json.dumps(r,ensure_ascii=False,indent=2));print('Readiness:',path);return 2 if r['issues'] else 0
        elif a.cmd=='approve': print(approve(root,a.context,a.mode,a.user_instruction,a.semantic_review))
        elif a.cmd=='gate': print('Staged:',gate(root,a.context,a.approval))
        elif a.cmd=='make-review':
            staged=gate(root,a.context,a.approval)
            if core.read(a.spec)['status']=='production-candidate':
                full=audit(root,a.context,core.read(a.approval)['mode'],full=True)
                core.require(not full['issues'],'Full publication scope has unresolved readiness gaps: '+json.dumps(full['issues'],ensure_ascii=False))
            print(core.make_review(project(root,core.read(staged)),staged,a.pdf,a.spec))
    except (ValueError,OSError,KeyError,TypeError) as e: print('BLOCKED:',e,file=sys.stderr);return 1
    return 0
if __name__=='__main__':sys.exit(main())
