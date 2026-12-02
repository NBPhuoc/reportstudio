#!/usr/bin/env python3
"""ReportStudio immutable context and review receipt helper. No MCP or network calls."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse
try:
    from jsonschema import Draft202012Validator
except ImportError:
    sys.exit('Missing jsonschema. Install in a user-approved Python environment: python -m pip install jsonschema')

REF = Path(__file__).resolve().parent.parent / 'references'
MANDATORY = {'source-completeness','content-accuracy','approval-scope','asset-rights','asset-authenticity','image-ppi','typography-glyphs','overflow-overlap','visual-review','page-map-reading-order','trim-bleed','checkpoint-reopen'}


def require(test, message):
    if not test:
        raise ValueError(message)


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()


def reject_duplicate_pairs(pairs):
    out = {}
    for k,v in pairs:
        require(k not in out, f'Duplicate JSON key: {k}')
        out[k] = v
    return out


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'), object_pairs_hook=reject_duplicate_pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(f'Invalid JSON constant: {value}')))


def schema_validate(data, name):
    schema = read(REF / (name+'.schema.json'))
    validator = Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(data), key=lambda e: str(list(e.path)))
    require(not errors, '\n'.join(f'{list(e.path)}: {e.message}' for e in errors))


def id_map(items, label):
    result = {x['id']: x for x in items}
    require(len(items)==len(result), 'Duplicate ID in '+label)
    return result


def rel_safe(value):
    if value is None:
        return True
    return bool(value) and '\\' not in value and ':' not in value and not value.startswith('/') and all(x not in ('','..','.') for x in value.split('/'))


def validate_context(c):
    schema_validate(c,'context')
    maps = {k:id_map(c[k],k) for k in ('sources','content','assets','spreads','decisions','issues')}
    if c['revision']==1:
        require(c['parent_context_sha256'] is None and c['base_review_pdf_sha256'] is None, 'Revision 1 must have null lineage')
        require(set(c['change_scope'])==set(maps['spreads']), 'Initial scope must include all spreads')
    else:
        require(c['parent_context_sha256'] and c['base_review_pdf_sha256'], 'Revision requires exact parent and proof hashes')
    require(len(set(c['change_scope']))==len(c['change_scope']), 'Duplicate change_scope ID')
    require(set(c['change_scope'])<=set(maps['spreads']), 'Unknown change_scope ID')
    for x in c['content']:
        require(x['source_ids'] and set(x['source_ids'])<=set(maps['sources']), f'Unknown/missing source: {x["id"]}')
        if x['status']=='approved':
            require(all(maps['sources'][s]['status']=='verified' for s in x['source_ids']), f'Approved content with unverified source: {x["id"]}')
    for x in c['spreads']:
        for key, dest in [('content_ids','content'),('asset_ids','assets'),('reference_ids','sources')]:
            require(set(x.get(key,[]))<=set(maps[dest]), f'Unknown {key} in {x["id"]}')
        require(x['criteria'], f'No acceptance criteria: {x["id"]}')
    for x in c['issues']:
        require(x['spread_id'] is None or x['spread_id'] in maps['spreads'], f'Unknown issue spread: {x["id"]}')
        require(x['acceptance'], f'No issue acceptance test: {x["id"]}')
    for x in c['assets']:
        require(rel_safe(x['local_hint']), f'Unsafe local_hint: {x["id"]}')
        if x['source_url']:
            u=urlparse(x['source_url']); require(u.scheme in ('http','https') and u.netloc and not u.username and not u.password, f'Invalid asset URL: {x["id"]}')
    return maps


def validate_review(r,c):
    schema_validate(r,'review')
    require(r['project_id']==c['project_id'] and r['context_revision']==c['revision'], 'Receipt project/revision mismatch')
    require(rel_safe(r['pdf_file']) and r['pdf_file'].startswith('exports/'), 'PDF path must be project-relative exports/...')
    spread_ids={x['id'] for x in c['spreads']}
    pages=[]; seen=set()
    for entry in r['page_map']:
        sid=entry['spread_id']; require(sid in spread_ids and sid not in seen, 'Unknown or repeated spread in page_map: '+sid)
        seen.add(sid); require(entry['pages'], 'Empty page mapping: '+sid); pages.extend(entry['pages'])
    require(sorted(pages)==list(range(1,r['page_count']+1)), 'Page map must cover each actual exported page once')
    checks={x['check']:x for x in r['qa']}; require(len(checks)==len(r['qa']), 'Duplicate QA check')
    if r['status']=='production-candidate':
        require(not r['blockers'], 'Production candidate has blockers')
        require(seen==spread_ids, 'Production candidate must cover every planned spread')
        require(MANDATORY<=set(checks) and all(x['result']=='pass' for x in checks.values()), 'Mandatory QA missing or not passed')
        require(c['status']=='ready-for-local-review', 'Context remains draft')
        require(not any(x['severity']=='blocker' and x['status']!='resolved' for x in c['issues']), 'Unresolved context blocker')
        active_assets={a for s in c['spreads'] if s['id'] in seen for a in s['asset_ids']}
        require(all(a['rights'] in ('approved','licensed') for a in c['assets'] if a['id'] in active_assets), 'Unresolved used asset rights')
        active_content={a for s in c['spreads'] if s['id'] in seen for a in s['content_ids']}
        require(all(a['status']=='approved' for a in c['content'] if a['id'] in active_content), 'Used content is not approved')


def safe_under(root,rel):
    require(rel_safe(rel),'Unsafe relative path: '+str(rel))
    root=Path(root).resolve(); p=(root/rel).resolve()
    require(p.is_relative_to(root),'Path escapes project: '+str(p)); return p


def create_once(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():
        require(path.read_bytes()==raw,'Refusing overwrite of '+str(path)); return
    with path.open('xb') as f:
        f.write(raw)


def init(root):
    root.mkdir(parents=True,exist_ok=True)
    for x in ('projects','tools','inbox','environment'):
        safe_under(root,x).mkdir(exist_ok=True)


def project_path(root,project_id):
    require(re.fullmatch('[a-z0-9][a-z0-9-]{0,63}',project_id),'Invalid project ID')
    # Avoid Windows device names even on Linux.
    require(not re.fullmatch(r'con|prn|aux|nul|com[1-9]|lpt[1-9]',project_id),'Reserved Windows project ID')
    return safe_under(root,'projects/'+project_id)


def stage(root,src):
    c=read(src); maps=validate_context(c); raw=src.read_bytes()
    p=project_path(root,c['project_id']); dest=safe_under(p,f'context/context-r{c["revision"]:04}.json')
    prior=sorted((p/'context').glob('context-r*.json'))
    if dest.exists():
        require(dest.read_bytes()==raw,'Conflicting snapshot for existing revision')
        require(all(int(x.stem.split('r')[-1])<=c['revision'] for x in prior),'A newer context exists')
        return dest
    if c['revision']>1:
        previous=safe_under(p,f'context/context-r{c["revision"]-1:04}.json')
        require(previous.exists() and sha(previous)==c['parent_context_sha256'],'Stale/missing parent context')
        require(prior and all(int(x.stem.split('r')[-1])<c['revision'] for x in prior),'A newer context exists')
        old=read(previous); oldmaps=validate_context(old)
        require(old['project_id']==c['project_id'],'Cross-project revision')
        receipts=list((p/'qa').glob('review-*.json')); matched=False
        for f in receipts:
            r=read(f)
            if r.get('context_sha256')==c['parent_context_sha256'] and r.get('pdf_sha256')==c['base_review_pdf_sha256']:
                validate_review(r,old)
                pdf=safe_under(p,r['pdf_file']); matched=pdf.exists() and sha(pdf)==r['pdf_sha256']
                if matched: break
        require(matched,'Missing/stale base review receipt or PDF')
        scope=set(c['change_scope'])
        require(set(oldmaps['spreads'])<=set(maps['spreads']),'Removing spread IDs requires explicit replan outside this MVP')
        for sid, entry in maps['spreads'].items():
            if sid not in scope:
                require(sid in oldmaps['spreads'] and entry==oldmaps['spreads'][sid],f'Changed spread outside scope: {sid}')
                for key,dst in [('content_ids','content'),('asset_ids','assets'),('reference_ids','sources')]:
                    for item in entry.get(key,[]):
                        require(maps[dst][item]==oldmaps[dst][item],f'Changed {dst} {item} outside scope ({sid})')
                        if dst=='content':
                            for source_id in maps[dst][item]['source_ids']:
                                require(maps['sources'][source_id]==oldmaps['sources'][source_id],f'Changed content source outside scope: {source_id}')
        require(old['design']==c['design'] or scope==set(maps['spreads']),'Global design change must scope all spreads')
        require(set(oldmaps['decisions'])<=set(maps['decisions']),'Decision history removed')
        require(set(oldmaps['issues'])<=set(maps['issues']),'Issue history removed')
        require(set(oldmaps['content'])<=set(maps['content']),'Content history removed')
    else:
        require(not prior,'Project already has context history')
    init(root)
    for d in ('sources','context','assets/original','assets/processed','working','checkpoints','previews','qa','exports','decisions'):
        safe_under(p,d).mkdir(parents=True,exist_ok=True)
    create_once(dest,raw)
    return dest


def make_review(project, context_path, pdf, spec_path):
    c=read(context_path); validate_context(c)
    project=project.resolve(); pdf=pdf.resolve(); context_path=context_path.resolve()
    require(project.name==c['project_id'],'Wrong project directory')
    expected=safe_under(project,f'context/context-r{c["revision"]:04}.json')
    require(expected==context_path,'Use staged immutable context')
    rel=pdf.relative_to(project).as_posix(); require(rel.startswith('exports/'),'PDF must be in project exports/')
    require(pdf.is_file(),'PDF not found')
    spec=read(spec_path)
    require(set(spec)=={'page_count','page_map','qa','blockers','asset_notes','status'},'Invalid review spec fields')
    # Read physical page count, not a claim supplied in the spec.
    try:
        import fitz
    except ImportError:
        raise ValueError('PyMuPDF required for receipt page-count verification; install with consent')
    with fitz.open(pdf) as doc:
        require(doc.is_pdf and doc.page_count==spec['page_count'],'PDF page count mismatch')
    r=dict(spec,schema_version='1.0',project_id=c['project_id'],context_revision=c['revision'],context_sha256=sha(context_path),pdf_sha256=sha(pdf),pdf_file=rel)
    validate_review(r,c)
    dest=safe_under(project,f'qa/review-r{c["revision"]:04}-{r["pdf_sha256"][:16]}.json')
    create_once(dest,(json.dumps(r,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
    return dest


def main():
    ap=argparse.ArgumentParser(description=__doc__); sub=ap.add_subparsers(dest='cmd',required=True)
    a=sub.add_parser('init'); a.add_argument('workspace',type=Path)
    a=sub.add_parser('validate'); a.add_argument('context',type=Path)
    a=sub.add_parser('stage'); a.add_argument('workspace',type=Path); a.add_argument('context',type=Path)
    a=sub.add_parser('make-review'); a.add_argument('project',type=Path); a.add_argument('context',type=Path); a.add_argument('pdf',type=Path); a.add_argument('spec',type=Path)
    args=ap.parse_args()
    try:
        if args.cmd=='init': init(args.workspace); print('Workspace structure ready; no MCP verification performed.')
        elif args.cmd=='validate': validate_context(read(args.context)); print('Schema and cross-reference PASS. SHA256:',sha(args.context),'Not a production approval.')
        elif args.cmd=='stage': print('Candidate staged:',stage(args.workspace,args.context),'Not a production approval.')
        elif args.cmd=='make-review': print('Review receipt:',make_review(args.project,args.context,args.pdf,args.spec),'QA evidence supplied by agent; not independently certified.')
    except (ValueError,OSError,KeyError,TypeError) as e:
        print('BLOCKED:',e,file=sys.stderr); return 1
    return 0


if __name__=='__main__':
    sys.exit(main())
