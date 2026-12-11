#!/usr/bin/env python3
"""Run five new processes on the already frozen curated functional input set."""
import argparse
import csv
import json
from pathlib import Path
import subprocess
import sys
from curated_trial import validate_fixture, verdict
from evaluate import now, sha, save

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('repos','models','fixtures','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    if sha(a.fixtures)!=sha(Path(__file__).with_name('inputs.lock.json')): raise ValueError('Input manifest differs from the published frozen scenario')
    validate_fixture(json.loads(a.fixtures.read_text()))
    fixture_hash=sha(a.fixtures);kit=Path(__file__).resolve().parent
    kit_hashes={f.name:sha(f) for f in kit.iterdir() if f.is_file() and f.suffix in ('.py','.json')}
    summary={'started':now(),'selection_uses_model_outputs':True,'independent_accuracy_evaluation':False,
             'scope':'Curated 100-photo functional rehearsal, not formal witnessed acceptance',
             'fixtures_sha256':fixture_hash,'kit_sha256':kit_hashes,'rounds':[],'status':'INCOMPLETE'}
    baseline=None
    for i in range(1,6):
        if sha(a.fixtures)!=fixture_hash or any(sha(kit/n)!=h for n,h in kit_hashes.items()):
            raise RuntimeError('Frozen input or evaluator changed')
        dest=a.output/f'round-{i:02d}';dest.mkdir()
        args=[sys.executable,str(kit/'curated_trial.py'),'--repos',str(a.repos.resolve()),'--models',str(a.models.resolve()),'--fixtures',str(a.fixtures.resolve()),'--output',str(dest/'result.json')]
        with (dest/'console.txt').open('w') as stream:
            proc=subprocess.run(args,stdout=stream,stderr=subprocess.STDOUT,timeout=600)
        result=json.loads((dest/'result.json').read_text()) if (dest/'result.json').exists() else {}
        if proc.returncode not in (0,1) or not result:raise RuntimeError('Worker failed; inspect console')
        count=sum(c['passed'] is True for c in result['cases'])
        if count!=result['correct'] or result['fixtures_sha256']!=fixture_hash:raise RuntimeError('Result integrity failure')
        if baseline is None:baseline=result
        identical=(result['cases']==baseline['cases'] and result['models']==baseline['models'] and result['invalid_roi']==baseline['invalid_roi'])
        passed=proc.returncode==0 and result['passed'] is True and verdict(result['cases'],result['invalid_roi'])
        summary['rounds'].append({'round':i,'correct':count,'total':100,'passed':passed,'identical_to_first':identical,'result_sha256':sha(dest/'result.json')})
        save(a.output/'summary.json',summary);print(i,count,passed,identical,flush=True)
    summary['finished']=now()
    summary['status']='PASS_CURATED_FUNCTIONAL_REHEARSAL' if len(summary['rounds'])==5 and all(r['passed'] and r['identical_to_first'] for r in summary['rounds']) else 'NOT_PASS'
    save(a.output/'summary.json',summary)
    with (a.output/'summary.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(summary['rounds'][0]));writer.writeheader();writer.writerows(summary['rounds'])
    return 0 if summary['status']=='PASS_CURATED_FUNCTIONAL_REHEARSAL' else 1

if __name__=='__main__':raise SystemExit(main())
