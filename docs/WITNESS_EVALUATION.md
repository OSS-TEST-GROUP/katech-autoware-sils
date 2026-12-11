# 공개 SW 모듈별 기능평가 안내

**현재 기준: CARLA SILS S-01 + 한국형 신호등 KTL-FUNC-100-v1.**

- **[CARLA SILS 평가 PDF (8쪽)](../evaluation/sils_evaluation_manual.pdf)** · [텍스트](../evaluation/sils_evaluation_manual.txt)
- **[한국형 신호등 100장 평가 PDF (6쪽)](../evaluation/perception100/manual.pdf)**
- [실행 도구 선택 안내](../evaluation/README.txt)
- [신호등 설치·실행 도구](../evaluation/perception100/README.md)
- [SILS 설치·운영 상세](INTEGRATION_MANUAL.md)

## 시나리오와 실제 결과

| 모듈 | 현재 시나리오 | 자체 리허설 결과 |
|---|---|---|
| CARLA SILS | 새 기동·경로 생성 → 요청 상한 5km/h의 8m 제한 주행 → STOP·정상 종료, 5회 | 신규 빌드 5/5회 PASS, 충돌 0, 거리 8.09~8.15m |
| 신호등 인지 | 주·야간 × 5개 상태별 10장씩 총 100장, 회차별 90개 이상 통과 및 무효 ROI 처리, 5회 동일 출력 | 공개본 재복제 후 매회 100/100, 출력 동일 |

[신규 빌드·SILS 기록](../validation/clean-build-20261210.json)과 [100장 재현 기록](../validation/perception100-reproduction-20261211.json)을 근거로 작성했습니다. 같은 PC의 별도 환경에서 수행한 자체 리허설이며 공식 입회 서명은 미실시입니다. 입력 선정·실행 조건은 신호등 평가 매뉴얼 별첨 A 및 [상세 조건](../evaluation/perception100/METHODS.md)을 함께 적용합니다.

## 실행 도구 구분

- 신호등 100장: `evaluation/perception100/run.py`의 `setup → inputs → verify → run`.
- SILS: 호스트·자산·이미지·엔진·세션 준비 후 `evaluation/evaluate.py preflight` 및 `sils`.
- 기존 `evaluation/evaluate.py perception`은 과거 10장 시험용입니다. 현재 100장 시험에 사용하지 않습니다.

SILS는 NVIDIA 드라이버·Docker/Toolkit·Lanelet2·CARLA Python 등 호스트 준비가 전제됩니다. 빈 Ubuntu의 모든 호스트 설치를 자동화한 상태라고 해석하지 않습니다. 필요한 준비 항목은 SILS 평가 매뉴얼 2쪽에 있습니다. 사진과 C-Track 자산은 공개 Git에 없으며 평가자에게 권한 있는 입력을 별도 제공해야 합니다.

## 버전과 기록

SILS 제품 기준은 `5a714216df86c9d99761e107605c43c92cda1191`, 사진 인지 상위 소스는 `b371b2dd39383b79209fd41532f5c87aad3a5aaf`, 하위 소스는 `b35f857da26577811eb37a85fd29436acedf34bf`입니다. 평가 키트 자체 Git 커밋도 별도로 기록합니다. 원본 `v0.1.0` 태그와 사용자 제공 원본 결과보고서는 변경하지 않았습니다.

원본 보고서의 조회 불가 인지 커밋 `c54ccc…`에 대한 정정 후보는 위 상위·하위 두 커밋입니다. 공식 입회 전 버전 표기와 입력·기준을 확정하고 실제 관찰자/일시/환경/서명을 기록합니다.

## 과거 10장 시험 이력

2026-12-10 원래 세트는 매회 6/10, 보충 세트는 매회 8/10으로 각각 5회 NOT_PASS였습니다. 현재 100장 결과로 과거 판정을 변경하지 않습니다. [과거 PDF 고정본](https://github.com/OSS-TEST-GROUP/katech-autoware-sils/blob/7579257012b21faeaa24b4e7618d24705eae44e3/evaluation/evaluation_manual.pdf)과 원래 회차 기록을 보존합니다. 현재 실행 안내는 위 모듈별 매뉴얼을 사용하세요.

이전 11쪽 통합 PDF는 과거 편집본으로 보존합니다. 현재 평가자에게 전달할 문서는 상단의 독립 PDF 두 개입니다.
