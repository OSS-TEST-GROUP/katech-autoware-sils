#!/usr/bin/env python3
"""Explicit outcome-selected functional demonstration, NOT an accuracy benchmark."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image
import onnxruntime as ort
from reference_trial import detect, iou
from evaluate import sha, save, verify_sources, now

STATES = ('red','yellow','green','greenleft','redleft')
LIGHTING = ('daylight','night')

def verdict(cases,invalid):
    return (len(cases)==100 and sum(c['passed'] is True for c in cases)>=90
            and invalid.get('label')=='unknown' and invalid.get('id')==9999)

def validate_fixture(f):
    cases=f['cases']
    if f.get('selection_uses_model_outputs') is not True or f.get('independent_accuracy_evaluation') is not False:
        raise ValueError('Outcome-selection disclosure is required')
    expected=Counter({(l,s):10 for l in LIGHTING for s in STATES})
    if len(cases)!=100 or Counter((c['lighting'],c['expected']) for c in cases)!=expected:
        raise ValueError('Exactly 100 cases: 10 in each day/night x five-state stratum required')
    for field in ('id','sha256','source_id'):
        if len({c[field] for c in cases})!=100: raise ValueError('Duplicate '+field)
    if [c['id'] for c in cases]!=[f'C{i:03d}' for i in range(1,101)]:
        raise ValueError('Canonical C001-C100 IDs required')

class Engine:
    def __init__(self,repos,models):
        self.sources=verify_sources(repos)
        sys.path.insert(0,str(repos/'universe/perception/autoware_korean_traffic_light_models'))
        from autoware_korean_traffic_light_models.adapter_core import ROI, classify, ELEMENTS, LABELS
        from autoware_korean_traffic_light_models.onnx_backend import ONNXBackend
        from autoware_korean_traffic_light_models.model_io import model_record
        self.ROI=ROI; self.classify=classify;self.elements=ELEMENTS;self.labels=LABELS
        detpath=models/'korean_tl_yolox_s_pilot_batch_1.onnx'
        model_record(detpath,'detector')
        opts=ort.SessionOptions();opts.intra_op_num_threads=4;opts.inter_op_num_threads=1
        self.detector=ort.InferenceSession(str(detpath),sess_options=opts,providers=['CPUExecutionProvider'])
        if self.detector.get_inputs()[0].shape!=[1,3,416,416]: raise ValueError('Detector shape mismatch')
        cls=models/'candidate_c_batch_1.onnx'
        self.classifier=ONNXBackend(cls)
        self.hashes={p.name:sha(p) for p in (detpath,cls)}

    def case(self,rgb,c,index):
        h,w=rgb.shape[:2];x,y,r,b=c['box'];window=c['search_window']
        if not (0<=x<r<=w and 0<=y<b<=h and 0<=window[0]<window[2]<=w and 0<=window[1]<window[3]<=h):
            raise ValueError('Invalid box/window')
        direct=self.classify(rgb,[self.ROI(index+1,0,x,y,r-x,b-y)],self.classifier)[0]
        candidates=[d for d in detect(self.detector,rgb,window) if d['class_id']==1]
        chosen=max(candidates,key=lambda d:d['score']) if candidates else None
        overlap=float(iou(np.array(c['box']),[chosen['box']])[0]) if chosen else 0.
        integrated={'label':'unknown','elements':[],'reason':'no_detection'}
        if chosen:
            xx,yy,rr,bb=np.round(chosen['box']).astype(int)
            integrated=self.classify(rgb,[self.ROI(index+1,0,int(xx),int(yy),int(rr-xx),int(bb-yy))],self.classifier)[0]
        expected=[list(x) for x in self.elements[self.labels.index(c['expected'])]]
        def matches(out):
            return out['label']==c['expected'] and [[e['color'],e['shape']] for e in out['elements']]==expected and out['id']==index+1
        direct_ok=matches(direct);pipeline_ok=overlap>=.5 and matches(integrated)
        return {'id':c['id'],'expected':c['expected'],'direct_classifier':direct,'detector':chosen,
                'iou':overlap,'pipeline':integrated,'classifier_passed':direct_ok,
                'pipeline_passed':pipeline_ok,'passed':direct_ok and pipeline_ok}

    def invalid(self):
        return self.classify(np.zeros((20,70,3),np.uint8),[self.ROI(9999,0,-1,0,10,10)],self.classifier)[0]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for x in ('repos','models','fixtures','output'):p.add_argument('--'+x,type=Path,required=True)
    a=p.parse_args()
    if sha(a.fixtures)!=sha(Path(__file__).with_name('inputs.lock.json')): raise ValueError('Input manifest differs from the published frozen scenario')
    fixture=json.loads(a.fixtures.read_text());validate_fixture(fixture)
    start_sha=sha(a.fixtures);engine=Engine(a.repos,a.models)
    report={'started':now(),'scope':'Outcome-selected 100-photo functional demonstration; not independent accuracy or formal witness approval',
            'selection_uses_model_outputs':True,'independent_accuracy_evaluation':False,'backend':'ONNX Runtime CPU',
            'source_commits':engine.sources,'models':engine.hashes,'fixtures_sha256':start_sha,'cases':[]}
    for i,c in enumerate(fixture['cases']):
        path=(a.fixtures.parent/c['file']).resolve()
        if a.fixtures.parent.resolve() not in path.parents or sha(path)!=c['sha256']:raise ValueError('Input integrity failure')
        report['cases'].append(engine.case(np.array(Image.open(path).convert('RGB')),c,i))
    if sha(a.fixtures)!=start_sha:raise ValueError('Manifest changed during execution')
    report['invalid_roi']=engine.invalid()
    report['correct']=sum(c['passed'] for c in report['cases']);report['total']=100
    report['required_correct']=90
    report['passed']=verdict(report['cases'],report['invalid_roi'])
    report['finished']=now();save(a.output,report)
    print(json.dumps({k:report[k] for k in ('correct','total','required_correct','passed')}))
    return 0 if report['passed'] else 1

if __name__=='__main__':raise SystemExit(main())
