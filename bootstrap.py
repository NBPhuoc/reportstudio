#!/usr/bin/env python3
"""Install a versioned ReportStudio workspace; dry-run unless --apply."""
import argparse, hashlib, json, shutil, sys, time
from pathlib import Path
KIT=Path(__file__).resolve().parent
VERSION='0.2.1'
START='<!-- BEGIN REPORTSTUDIO MANAGED -->'
END='<!-- END REPORTSTUDIO MANAGED -->'
def sha(b): return hashlib.sha256(b).hexdigest()
def under(root, rel):
    p=(root/rel).resolve()
    if not p.is_relative_to(root): raise ValueError('Path escapes workspace: '+rel)
    return p
def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('workspace',type=Path); ap.add_argument('--apply',action='store_true'); ap.add_argument('--upgrade',action='store_true',help='Back up and update known ReportStudio files'); ap.add_argument('--merge-agents',action='store_true',help='Explicitly append managed instructions to existing AGENTS.md'); a=ap.parse_args()
    root=a.workspace.resolve(); plan={}; conflicts=[]
    for p in (KIT/'skills').rglob('*'):
        if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc': plan['.agents/'+p.relative_to(KIT).as_posix()]=p.read_bytes()
    for d in ('scripts','references'):
        for p in (KIT/'skills/reportstudio-produce'/d).rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc': plan['tools/reportstudio/'+p.relative_to(KIT/'skills/reportstudio-produce').as_posix()]=p.read_bytes()
    for p in (KIT/'templates').glob('*.md'): plan['tools/reportstudio/templates/'+p.name]=p.read_bytes()
    plan['tools/reportstudio/requirements.txt']=(KIT/'requirements.txt').read_bytes()
    plan['tools/reportstudio/probe.ps1']=(KIT/'skills/reportstudio-setup/scripts/probe.ps1').read_bytes()
    target=under(root,'AGENTS.md'); old=target.read_text(encoding='utf-8-sig') if target.exists() else ''
    block=START+'\n'+(KIT/'templates/AGENTS.md').read_text().strip()+'\n'+END+'\n'
    if START in old or END in old:
        if old.count(START)!=1 or old.count(END)!=1 or old.index(START)>old.index(END): raise ValueError('Malformed AGENTS.md managed block')
        before,rest=old.split(START,1); _,after=rest.split(END,1); new=before+block.rstrip('\n')+after
        if new!=old and not a.upgrade: conflicts.append('AGENTS.md managed block differs; use --upgrade')
    elif old:
        if not a.merge_agents: conflicts.append('Existing AGENTS.md: review for conflicts and explicitly use --merge-agents')
        new=old.rstrip()+'\n\n'+block
    else: new=block
    plan['AGENTS.md']=new.encode('utf-8')
    manifest=under(root,'.reportstudio/install.json'); prior=json.loads(manifest.read_text()) if manifest.exists() else {'files':{}}
    changes=[]
    for rel,data in sorted(plan.items()):
        p=under(root,rel)
        if p.exists() and not p.is_file(): conflicts.append(rel+' is not a file'); continue
        if p.exists() and p.read_bytes()==data: continue
        if p.exists() and rel!='AGENTS.md' and not a.upgrade: conflicts.append(rel+' differs; review and use --upgrade')
        if p.exists() and rel in prior.get('files',{}) and sha(p.read_bytes())!=prior['files'][rel] and not a.upgrade: conflicts.append(rel+' locally modified')
        changes.append((rel,data,p.exists()))
    print('Workspace:',root,'Version:',VERSION)
    for rel,_,exists in changes: print('BACKUP+UPDATE' if exists else 'CREATE',rel)
    for msg in conflicts: print('BLOCKED:',msg,file=sys.stderr)
    if conflicts: return 1
    if not a.apply: print('Dry run only. Re-run with --apply after reviewing plan.'); return 0
    backup='.reportstudio/backups/'+str(time.time_ns())
    for rel,data,exists in changes:
        p=under(root,rel); p.parent.mkdir(parents=True,exist_ok=True)
        if exists:
            b=under(root,backup+'/'+rel); b.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(p,b)
        p.write_bytes(data)
    for rel in ('projects','inbox','environment','.reportstudio'):
        under(root,rel).mkdir(parents=True,exist_ok=True)
    manifest.write_text(json.dumps({'version':VERSION,'files':{rel:sha(data) for rel,data in plan.items()}},indent=2)+'\n',encoding='utf-8')
    print('Installed. No dependencies installed, no MCP config changed, no project edited. Restart/reload agent at workspace root; run doctor and actual MCP smoke tests.')
    return 0
if __name__=='__main__':
    try: sys.exit(main())
    except (OSError,ValueError,KeyError) as e: print('BLOCKED:',e,file=sys.stderr);sys.exit(1)
