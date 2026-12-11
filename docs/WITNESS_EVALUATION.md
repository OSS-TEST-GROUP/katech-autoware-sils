# 공개 SW 기능평가 준비 및 사전시험 결과

## 현재 신호등 인지 시험: 고정 100장

2026-12-11 배포한 **KTL-FUNC-100-v1**은 [시나리오](../evaluation/perception100/SCENARIO.md), [실행 방법](../evaluation/perception100/README.md), [PDF](../evaluation/perception100/manual.pdf), [시험 조건 별첨](../evaluation/perception100/METHODS.md)을 함께 사용합니다. 새 환경의 다섯 회차에서 각각 100/100, 동일 출력을 확인했습니다. [재현 기록](../validation/perception100-reproduction-20261211.json)을 참고하세요. 아래의 10장 시험 자료는 이전 결과를 보존한 기록입니다. SILS 주행 절차는 기존 절차를 유지합니다.

## 2026-12-10 시험 이력 및 SILS 절차

대상은 **K-Autoware SILS**와 **한국형 신호등 인지 SW** 두 모듈입니다. 공개 소스를 새로 복제하고 동일 시나리오를 모듈별 5회 반복하는 절차를 제공합니다. 공식 입회·서명은 수행하지 않았습니다. 원본 결과보고서의 6.1절 보완 문안과 서명 기록표는 아래 매뉴얼에 있습니다.

- [실행 명령과 환경 준비](../evaluation/README.txt)
- [12쪽 평가 매뉴얼](../evaluation/evaluation_manual.pdf) / [텍스트](../evaluation/evaluation_manual.txt)
- [소스 버전 고정표](../evaluation/targets.lock.json)
- [신규 빌드·5회 주행 기록](../validation/clean-build-20261210.json)
- [최종 상태](../evaluation/rehearsal-status.json) / [공개 모델 동일성 검사](../evaluation/model-identity-check.json)

| 모듈 | 기능 시나리오와 조건 | 사전시험 결과 |
|---|---|---|
| SILS | 새 CARLA·native 인지/판단/제어 기동, NDT/EKF와 새 경로, 요청 상한 5km/h의 8m 제한 주행, 충돌 0, STOP·정상 종료 | 5/5회 PASS. 이동 8.09~8.15m, 실제 최고 속도 4.52~4.86km/h |
| 신호등 인지 | 주·야간 × 적색/황색/녹색/녹색+좌회전/적색+좌회전 10장, 검출 IoU ≥0.5 및 분류·신호 요소 일치, 무효 ROI의 UNKNOWN | 최초 입력 매회 6/10, 일반 크기 보충 입력 매회 8/10, 각각 5회 NOT_PASS |

인지 결과는 작은 고정 세트의 기능 일치 개수입니다. 일반화 정확도 60%/80%나 종전 정확도 수치를 대체하는 값이 아닙니다. 실패 표본을 삭제하거나 정답·추론 임계값을 바꾸지 않았습니다. 최종 검수에서 10장의 선언된 상태·주야간 구성이 누락·중복·변경되면 실행을 거부하도록 강화한 뒤 다시 5회씩 시험했고, 이전 예측과 동일함을 확인했습니다. 정답과 ROI에 대한 검토가 남아 있습니다.

## 버전과 실행 경로

SILS 빌드·주행 소스는 `5a714216df86c9d99761e107605c43c92cda1191`, 내부 Autoware 소스는 해당 lock이 고정한 `3033d4a5bd50018fcc20545e0d8d73835e4f001d` 및 33개 하위 저장소입니다. 현재 main의 문서·평가 도구 추가와 실제 실행 커밋을 구분합니다. `v0.1.0` 태그를 옮기거나 새 버전으로 간주하지 않습니다.

사진 시험은 별도 인지 배포 소스의 상위 `b371b2dd39383b79209fd41532f5c87aad3a5aaf`, 하위 universe `b35f857da26577811eb37a85fd29436acedf34bf`를 사용합니다. 원본 보고서의 `c54ccc93f04f6642603506b3943002eddcbb0b5e`는 조회되지 않아 이 두 커밋을 정정 후보로 제시했습니다. 원본 PDF를 수정하거나 입회자 확인을 대신하지 않았습니다.

SILS의 신호 경로는 YOLOX ONNX Runtime CPU + MobileNetV2 TensorRT GPU입니다. 사진 기준 시험은 두 모델 모두 ONNX Runtime CPU로 수행합니다. native YOLOX TensorRT 패키지의 컴파일과 실제 SILS에서 GPU YOLOX를 실행했다는 주장은 구분합니다. 모델 4개의 파일 해시는 SILS 공개 모델과 인지 배포 manifest가 일치합니다.

## 평가 자료와 범위

공개 키트는 소스 복제·버전 확인·입력 검사·5회 수행·결과 수집 도구를 포함합니다. 기존 결과 폴더를 덮어쓰지 않으며 누락 로그나 종료 실패를 PASS로 처리하지 않습니다. 매뉴얼의 기준은 입회 전 확정할 제안안입니다.

C-Track/PCD/3D 자산은 권한 있는 평가자가 비공개 저장소에서 확보해야 합니다. AIHub 원본 사진·검수 PDF·실행 화면·세션 설정과 원본 로그도 별도 비공개 자료입니다. 이 공개 저장소에는 해당 자료나 지도별 판단 이미지, TensorRT 엔진을 넣지 않습니다.

이번 8m 시험은 전체 교차로·좌우회전·장애물 회피·50km/h·S 코스·다른 PC·ARM/HIL·실차 시험이 아닙니다. 차량 위치추정은 NDT/EKF이고, 신호 ROI 투영에는 CARLA GT 위치를 사용합니다. 사진 기준 어댑터의 결과를 native ROS/CUDA 동등성이나 실제 도로의 인식 정확도 인증으로 해석하지 않습니다.

공식 입회 전에는 버전 정정안, 사진과 정답, 제안 판정 기준 및 실제 평가 PC를 확정하고 새 결과 폴더에서 동일 절차를 수행해야 합니다. Decision AP·Radar4VoxMap은 이 두 모듈의 시험 범위에 포함하지 않았습니다.
