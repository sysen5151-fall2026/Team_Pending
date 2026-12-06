"""New tests for model 795; independent of the historical VT.8/VT.9 counts."""
import copy, json, shutil, subprocess
from pathlib import Path
import pytest
from brm.guardrails import check_release

ROOT=Path(__file__).resolve().parents[1]

@pytest.fixture
def candidate():
    p={'k':.3,'z':2.5,'threats':{t:{'weight':w,'max_distance_km':2,'decay':'linear'} for t,w in [('road',.4),('urban',.4),('agriculture',.2)]},'habitat_suitability':{'Forest':1},'sensitivity':{'Forest':{'road':.7,'urban':.9,'agriculture':.6}},'risk_classes':[{'name':n,'min':m} for n,m in [('Very high',.8),('High',.6),('Moderate',.4),('Low',.2),('Very low',0)]]}
    cells=[{'cell_id':str(i),'land_cover':'Forest','habitat_suitability':1,'degradation':.5,'habitat_quality':q,'risk_score':r,'risk_class':c} for i,(q,r,c) in enumerate([(.9,.1,'Very low'),(.7,.3,'Low'),(.5,.5,'Moderate'),(.3,.7,'High'),(.1,.9,'Very high')])]
    return p,{'cells':cells}

def test_default_pass(candidate):
    p,r=candidate; assert check_release(p,r,r)['status']=='PASS'

@pytest.mark.parametrize('key,value,gate',[('k',.9,'G3'),('k',3,'G1'),('z',6,'G1')])
def test_parameters_block(candidate,key,value,gate):
    p,r=candidate; p[key]=value; a=check_release(p,r,r); assert a['status']=='BLOCK' and not a['checks'][gate]

@pytest.mark.parametrize('threat,field,value',[('urban','max_distance_km',30),('road','weight',4)])
def test_threat_bounds(candidate,threat,field,value):
    p,r=candidate; p['threats'][threat][field]=value; assert not check_release(p,r,r)['checks']['G1']

def test_tamper_and_duplicate(candidate):
    p,r=candidate; r['cells'][0]['risk_score']=.2; assert not check_release(p,r)['checks']['G2']; r['cells'][0]['cell_id']=r['cells'][1]['cell_id']; assert not check_release(p,r)['checks']['G2']

def test_collapse(candidate):
    p,r=candidate
    for c in r['cells']: c.update(habitat_quality=.9,risk_score=.1,risk_class='Very low')
    assert not check_release(p,r)['checks']['G4']

def test_drift_requires_ack(candidate):
    p,old=candidate; r=copy.deepcopy(old)
    r['cells'][0].update(habitat_quality=.7,risk_score=.3,risk_class='Low'); r['cells'][1].update(habitat_quality=.5,risk_score=.5,risk_class='Moderate')
    assert not check_release(p,r,old)['checks']['G5']; assert check_release(p,r,old,acknowledged=True)['status']=='PASS'
    p['k']=.9; assert check_release(p,r,old,acknowledged=True)['status']=='BLOCK'

def test_missing_cell_cannot_be_acknowledged(candidate):
    p,r=candidate; old=copy.deepcopy(r); r['cells'].pop(); assert not check_release(p,r,old,acknowledged=True)['checks']['G5']

@pytest.mark.skipif(shutil.which('node') is None,reason='Node not installed')
def test_python_browser_release_parity(candidate):
    p,r=candidate; cases=[(p,r,r,False)]
    for k in [.9,3,.3]:
        q=copy.deepcopy(p); q['k']=k; cases.append((q,r,r,True))
    tampered=copy.deepcopy(r); tampered['cells'][0]['risk_score']=.2; cases.append((p,tampered,r,False))
    js="const fs=require('fs'); const {checkRelease}=require(process.argv[1]); const c=JSON.parse(fs.readFileSync(0,'utf8')); console.log(JSON.stringify(c.map(([p,r,o,a])=>checkRelease(p,r,o,{acknowledged:a}))));"
    got=json.loads(subprocess.check_output(['node','-e',js,str(ROOT/'dist/release-guardrail.js')],input=json.dumps(cases),text=True))
    assert got==[check_release(p,r,o,acknowledged=a) for p,r,o,a in cases]
