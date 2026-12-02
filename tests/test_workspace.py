import copy, json, subprocess, sys, tempfile, unittest
from pathlib import Path
KIT=Path(__file__).resolve().parents[1]
SCRIPTS=KIT/'skills/reportstudio-produce/scripts'
sys.path.insert(0,str(SCRIPTS))
import workspace as w
import reportstudio as core
import fitz

def write_json(p,x): p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8');return p

class WorkspaceTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)/'workspace';self.ctx=core.read(KIT/'protocol/context-example.json');self.cpath=Path(self.tmp.name)/'context.json'
    def make_ready(self,photo=False):
        c=self.ctx;c['status']='ready-for-local-review';c['issues']=[];c['sources'][0]['status']='verified';c['sources'][0]['sha256']=None
        for x in c['content']:x['text']='Approved exact test copy for '+x['id'];x['status']='approved'
        s=c['spreads'][0];s['status']='approved';s['composition']='Approved two-page composition with body copy below title and exact visual plan';s['visual_plan']={'mode':'photo' if photo else 'text-only','instructions':'Use the approved exact test photo in hero frame' if photo else 'Text-only by deliberate editorial decision'}
        c['decisions']=[{'id':'decision-design','scope':'design','decision':'Use exact style tokens','status':'approved','evidence':'Synthetic fixture approval'},{'id':'decision-spread','scope':s['id'],'decision':'Use exact layout and visual plan','status':'approved','evidence':'Synthetic fixture approval'}]
        if photo:
            c['assets']=[{'id':'test-photo','subject':'Fixture image','source_url':None,'local_hint':'assets/original/test.png','rights':'licensed','authenticity':'illustrative','notes':'Synthetic test fixture','creator':'Fixture author','license':'Test fixture license'}];s['asset_ids']=['test-photo']
        cp=w.candidate(self.root,write_json(self.cpath,c));p=w.project(self.root,c)
        source=p/'sources'/'source.txt';source.write_text('Synthetic source fixture',encoding='utf-8');w.bind(self.root,cp,'source','word-source','sources/source.txt')
        if photo:
            from PIL import Image
            Image.new('RGB',(100,100),'white').save(p/'assets/original/test.png');w.bind(self.root,cp,'asset','test-photo','assets/original/test.png')
        write_json(self.root/'environment/capabilities.json',{k:{'result':'pass','evidence':'SYNTHETIC TEST ONLY'} for k in w.REQUIRED_ENV|{'connected-mcp'}})
        return cp,p
    def approval(self,cp,mode=None):return w.approve(self.root,cp,mode,'Synthetic approval','Synthetic semantic review')
    def test_bootstrap_dry_run_apply_idempotent(self):
        base=[sys.executable,str(KIT/'bootstrap.py'),str(self.root)]
        subprocess.run(base,check=True,capture_output=True);self.assertFalse(self.root.exists())
        subprocess.run(base+['--apply'],check=True,capture_output=True);self.assertTrue((self.root/'AGENTS.md').exists())
        original=(self.root/'AGENTS.md').read_bytes();subprocess.run(base+['--apply'],check=True,capture_output=True);self.assertEqual(original,(self.root/'AGENTS.md').read_bytes())
        self.assertTrue((self.root/'tools/reportstudio/scripts/workspace.py').exists())
    def test_existing_agents_protected(self):
        self.root.mkdir();f=self.root/'AGENTS.md';f.write_text('# Existing user rules\n',encoding='utf-8');base=[sys.executable,str(KIT/'bootstrap.py'),str(self.root),'--apply'];self.assertNotEqual(subprocess.run(base,capture_output=True).returncode,0);self.assertEqual(f.read_text(),'# Existing user rules\n');subprocess.run(base+['--merge-agents'],check=True,capture_output=True);self.assertIn('# Existing user rules',f.read_text());self.assertTrue(list((self.root/'.reportstudio/backups').rglob('AGENTS.md')))
    def test_draft_gaps(self):
        cp=w.candidate(self.root,write_json(self.cpath,self.ctx));r,path=w.save_audit(self.root,cp);codes={x['code'] for x in r['issues']};self.assertTrue({'context-draft','content-incomplete','layout-unapproved','visual-unsettled','environment-unverified','file-unbound','open-blocker'}<=codes);self.assertTrue(path.exists());self.assertFalse(list((w.project(self.root,self.ctx)/'context').glob('*.json')));self.assertRaises(ValueError,self.approval,cp)
    def test_approved_gate_stages(self):
        cp,p=self.make_ready();self.assertEqual(w.audit(self.root,cp)['status'],'machine-ready');a=self.approval(cp);staged=w.gate(self.root,cp,a);self.assertEqual(cp.read_bytes(),staged.read_bytes());self.assertEqual(w.gate(self.root,cp,a),staged)
    def test_missing_visual_photo_blocks(self):
        cp,p=self.make_ready(True);(p/'assets/original/test.png').unlink();self.assertEqual(w.audit(self.root,cp)['status'],'blocked')
    def test_changed_asset_invalidates_approval(self):
        cp,p=self.make_ready(True);a=self.approval(cp);f=p/'assets/original/test.png';f.write_bytes(b'changed');self.assertRaises(ValueError,w.gate,self.root,cp,a);w.bind(self.root,cp,'asset','test-photo','assets/original/test.png');self.assertRaises(ValueError,w.gate,self.root,cp,a)
    def test_changed_context_cannot_use_approval(self):
        cp,p=self.make_ready();a=self.approval(cp);c=core.read(cp);c['title']='New draft';cp2=w.candidate(self.root,write_json(self.cpath,c));self.assertRaises(ValueError,w.gate,self.root,cp2,a)
    def test_batch_connected_optional(self):
        cp,p=self.make_ready();f=self.root/'environment/capabilities.json';env=core.read(f);del env['connected-mcp'];write_json(f,env);self.assertEqual(w.audit(self.root,cp,'batch')['status'],'machine-ready');self.assertEqual(w.audit(self.root,cp,'spread-review')['status'],'blocked')
    def test_source_hash_mismatch(self):
        cp,p=self.make_ready();c=core.read(cp);c['sources'][0]['sha256']='0'*64;cp2=w.candidate(self.root,write_json(self.cpath,c));self.assertRaises(ValueError,w.bind,self.root,cp2,'source','word-source','sources/source.txt')
    def test_path_traversal_refused(self):
        cp,p=self.make_ready();self.assertRaises(ValueError,w.bind,self.root,cp,'source','word-source','../outside.txt')
    def test_environment_change_invalidates(self):
        cp,p=self.make_ready();a=self.approval(cp);f=self.root/'environment/capabilities.json';env=core.read(f);env['headless-mcp']['evidence']='Different synthetic environment';write_json(f,env);self.assertRaises(ValueError,w.gate,self.root,cp,a)
    def test_missing_approved_visual_decision(self):
        cp,p=self.make_ready();c=core.read(cp);c['spreads'][0]['visual_plan']={'mode':'photo','instructions':'Photo required'};cp2=w.candidate(self.root,write_json(self.cpath,c));self.assertIn('visual-assets-missing',{x['code'] for x in w.audit(self.root,cp2)['issues']})
    def test_real_pdf_receipt_and_next_revision(self):
        cp,p=self.make_ready();a=self.approval(cp);staged=w.gate(self.root,cp,a);pdf=p/'exports/proof.pdf';doc=fitz.open();doc.new_page();doc.new_page();doc.save(pdf);doc.close();spec=write_json(p/'qa/spec.json',{'page_count':2,'page_map':[{'spread_id':'sustainability','pages':[1,2]}],'qa':[],'blockers':[],'asset_notes':[],'status':'review-only'});receipt=core.make_review(p,staged,pdf,spec);r=core.read(receipt);self.assertEqual(r['pdf_sha256'],core.sha(pdf));c=core.read(cp);c['revision']=2;c['parent_context_sha256']=r['context_sha256'];c['base_review_pdf_sha256']=r['pdf_sha256'];cp2=w.candidate(self.root,write_json(self.cpath,c));w.bind(self.root,cp2,'source','word-source','sources/source.txt');a2=self.approval(cp2);self.assertEqual(w.gate(self.root,cp2,a2).name,'context-r0002.json');self.assertRaises(ValueError,w.gate,self.root,cp,a)
    def test_stale_base_pdf_refused(self):
        cp,p=self.make_ready();a=self.approval(cp);staged=w.gate(self.root,cp,a);c=core.read(cp);c['revision']=2;c['parent_context_sha256']=core.sha(staged);c['base_review_pdf_sha256']='0'*64;cp2=w.candidate(self.root,write_json(self.cpath,c));w.bind(self.root,cp2,'source','word-source','sources/source.txt');a2=self.approval(cp2);self.assertRaises(ValueError,w.gate,self.root,cp2,a2)

if __name__=='__main__': unittest.main()
