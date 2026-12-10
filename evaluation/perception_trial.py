#!/usr/bin/env python3
"""Offline ONNX functional test. CPU reference, not ROS/TensorRT parity proof."""
import argparse
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image
import cv2
import onnxruntime as ort
from evaluate import sha, save, verify_sources

LABELS = {'red', 'yellow', 'green', 'greenleft', 'redleft'}

def validate_cases(cases):
    # IDs declare the frozen scenario's day/night x five-state coverage.
    # Image content and ground truth still require the documented human review.
    expected = {}
    for light in ('daylight', 'night'):
        for state in ('red', 'yellow', 'green', 'greenleft', 'redleft'):
            expected['%02d-%s-%s' % (len(expected)+1, light, state)] = state
    actual = {c['id']: c['expected'] for c in cases}
    if len(cases) != 10 or actual != expected:
        raise ValueError('Exactly the ten declared day/night x five-state fixture IDs and labels are required')

def iou(box, boxes):
    b = np.asarray(boxes).reshape(-1, 4)
    inter = np.maximum(0, np.minimum(box[2:], b[:, 2:]) - np.maximum(box[:2], b[:, :2])).prod(1)
    return inter / np.maximum(1e-9, np.prod(box[2:] - box[:2]) + np.maximum(0, b[:, 2:] - b[:, :2]).prod(1) - inter)

def detect(session, rgb, window):
    x, y, right, bottom = window; crop = rgb[y:bottom, x:right]
    h, w = crop.shape[:2]; scale = min(416/w, 416/h)
    rw, rh = max(1, round(w*scale)), max(1, round(h*scale))
    padded = np.full((416, 416, 3), 114, np.uint8)
    padded[:rh, :rw] = cv2.resize(crop[:, :, ::-1], (rw, rh), interpolation=cv2.INTER_CUBIC)
    data = padded.transpose(2, 0, 1)[None].astype(np.float32)
    raw = session.run(None, {session.get_inputs()[0].name: data})[0]
    if raw.shape != (1, 3549, 8) or not np.isfinite(raw).all():
        raise ValueError('Detector output shape/finite check failed')
    raw = raw[0]; grids = []; strides = []
    for s in (8, 16, 32):
        yy, xx = np.meshgrid(np.arange(416//s), np.arange(416//s), indexing='ij')
        grids.append(np.stack((xx, yy), -1).reshape(-1, 2)); strides.extend([s]*xx.size)
    grid = np.concatenate(grids); stride = np.array(strides)[:, None]
    scores = raw[:, 4:5] * raw[:, 6:8]; anchor, cls = np.nonzero(scores > .3)
    if not len(anchor): return []
    center = (raw[anchor, :2] + grid[anchor]) * stride[anchor]
    size = np.exp(raw[anchor, 2:4]) * stride[anchor]
    boxes = np.concatenate((center-size/2, center+size/2), 1)
    if not np.isfinite(boxes).all(): raise ValueError('Nonfinite decoded boxes')
    values = scores[anchor, cls]; order = np.argsort(-values, kind='stable'); keep = []
    while len(order):
        k = int(order[0]); keep.append(k); rest = order[1:]
        order = rest[iou(boxes[k], boxes[rest]) <= .65]
    result = []
    for k in keep:
        b = boxes[k] / np.array([rw/w, rh/h, rw/w, rh/h]) + np.array([x, y, x, y])
        b = np.clip(b, [0, 0, 0, 0], [rgb.shape[1], rgb.shape[0], rgb.shape[1], rgb.shape[0]])
        result.append({'box': b.tolist(), 'score': float(values[k]), 'class_id': int(cls[k])+1})
    return result

def main():
    p = argparse.ArgumentParser(); p.add_argument('--repos', type=Path, required=True)
    p.add_argument('--models', type=Path, required=True); p.add_argument('--fixtures', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True); a = p.parse_args()
    verify_sources(a.repos)
    sys.path.insert(0, str(a.repos / 'universe/perception/autoware_korean_traffic_light_models'))
    from autoware_korean_traffic_light_models.adapter_core import ROI, classify, ELEMENTS, LABELS as ORDER
    from autoware_korean_traffic_light_models.onnx_backend import ONNXBackend
    from autoware_korean_traffic_light_models.model_io import model_record
    fixture = json.loads(a.fixtures.read_text()); cases = fixture['cases']
    validate_cases(cases)
    detpath = a.models / 'korean_tl_yolox_s_pilot_batch_1.onnx'
    model_record(detpath, 'detector')
    opts = ort.SessionOptions(); opts.intra_op_num_threads = 4; opts.inter_op_num_threads = 1
    detector = ort.InferenceSession(str(detpath), sess_options=opts, providers=['CPUExecutionProvider'])
    if detector.get_inputs()[0].shape != [1, 3, 416, 416]: raise ValueError('Detector input mismatch')
    classifier = ONNXBackend(a.models / 'candidate_c_batch_1.onnx')
    report = {'passed': False, 'backend': 'ONNX Runtime CPU', 'scope': 'Fixed ROI offline functional rehearsal; not population accuracy, ROS or TensorRT validation',
              'fixtures_sha256': sha(a.fixtures), 'models': {x.name: sha(x) for x in [detpath, a.models / 'candidate_c_batch_1.onnx']}, 'cases': []}
    for index, c in enumerate(cases):
        path = (a.fixtures.parent / c['file']).resolve()
        if a.fixtures.parent.resolve() not in path.parents or sha(path) != c['sha256']:
            raise ValueError('Fixture path/hash mismatch')
        rgb = np.array(Image.open(path).convert('RGB')); h, w = rgb.shape[:2]
        x, y, r, b = c['box']; window = c['search_window']
        if not (0 <= x < r <= w and 0 <= y < b <= h and 0 <= window[0] < window[2] <= w and 0 <= window[1] < window[3] <= h):
            raise ValueError('Invalid box/window')
        direct = classify(rgb, [ROI(index+1, 0, x, y, r-x, b-y)], classifier)[0]
        candidates = [d for d in detect(detector, rgb, window) if d['class_id'] == 1]
        # Selection does not use the expected state or GT IoU. Highest confidence vehicle housing.
        chosen = max(candidates, key=lambda z: z['score']) if candidates else None
        overlap = float(iou(np.array(c['box']), [chosen['box']])[0]) if chosen else 0.
        integrated = {'label': 'unknown', 'elements': [], 'reason': 'no_detection'}
        if chosen:
            xx, yy, rr, bb = np.round(chosen['box']).astype(int)
            integrated = classify(rgb, [ROI(index+1, 0, int(xx), int(yy), int(rr-xx), int(bb-yy))], classifier)[0]
        expected_elements = [list(x) for x in ELEMENTS[ORDER.index(c['expected'])]]
        def matches(out):
            return out['label'] == c['expected'] and [[e['color'], e['shape']] for e in out['elements']] == expected_elements and out['id'] == index+1
        direct_ok = matches(direct); pipeline_ok = overlap >= .5 and matches(integrated)
        report['cases'].append({'id': c['id'], 'expected': c['expected'], 'direct_classifier': direct,
                                'detector': chosen, 'iou': overlap, 'pipeline': integrated,
                                'classifier_passed': direct_ok, 'pipeline_passed': pipeline_ok,
                                'passed': direct_ok and pipeline_ok})
    # Deliberately invalid ROI checks fail-closed application behavior, not learned unknown accuracy.
    invalid = classify(np.zeros((20, 70, 3), np.uint8), [ROI(9999, 0, -1, 0, 10, 10)], classifier)[0]
    report['invalid_roi'] = invalid
    report['passed'] = all(c['passed'] for c in report['cases']) and invalid['label'] == 'unknown' and invalid['id'] == 9999
    save(a.output, report)
    return 0 if report['passed'] else 1

if __name__ == '__main__': raise SystemExit(main())
