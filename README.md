# KATECH Autoware SILS

CARLA 0.9.15와 K-Autoware의 설치·빌드를 한 곳에서 관리하기 위한 공개 저장소입니다.
공식 CARLA·공개 모델·비공개 C-Track을 별도로 다운로드하고, 고정 소스로 새 컨테이너를 빌드해 연결합니다. 검증 대상은 **같은 PC의 별도 설치, 선택한 headless 저속 구간 및 일반 호스트 Docker의 GUI 기본 실행·제한 주행**입니다. 전체 도로·고속·HIL·실차 안전성 인증이 아닙니다.

[통합 설치·검증 매뉴얼](docs/INTEGRATION_MANUAL.md)에 다운로드·빌드·GPU 엔진 생성·세션 준비·실행·종료 명령과 실제 검증 범위를 설명합니다. 기계 판독용 결과는 [validation.json](validation.json)에 기록합니다. 모델 수치 비교와 실제 주행 결과는 구분합니다.

### 모듈별 평가 매뉴얼

평가 문서는 **두 개의 독립 PDF**로 제공합니다.

- **[CARLA SILS 평가 매뉴얼](evaluation/sils_evaluation_manual.pdf)**: 준비 조건·빌드·세션·8m 제한 주행 5회·결과·입회 기록표.
- **[한국형 신호등 100장 평가 매뉴얼](evaluation/perception100/manual.pdf)**: 사진 준비·설치·100장 5회·판정·결과·입회 기록표.

[실행 도구 선택 안내](evaluation/README.txt)를 참고하세요. 이전 통합 PDF는 과거 문서로 보존합니다.

### 2026-12-11 신호등 인지 100장 기능시험 배포

**다른 PC에서 따라 할 절차:** [설치·실행 안내](evaluation/perception100/README.md) · [시험 시나리오](evaluation/perception100/SCENARIO.md) · [PDF 매뉴얼](evaluation/perception100/manual.pdf).

주·야간 및 5개 신호 상태로 구성한 고정 사진 100장을 5회 반복합니다. 새 가상환경에서 공개 소스·모델을 받아 실행한 자체 리허설은 매회 **100/100**, 출력 동일로 90개 이상 기준을 충족했습니다. 사진은 담당자 제공 폴더 또는 사용자가 보유한 AIHub 원본에서 같은 파일을 추출해 준비합니다. [입력 선정·실행 조건](evaluation/perception100/METHODS.md)과 [재현 기록](validation/perception100-reproduction-20261211.json)을 함께 확인하세요. SILS 주행 시험과는 별도입니다.

### 2026-12-10 신규 빌드 및 5회 SILS 사전시험 완료

고정 커밋 `5a714216df86c9d99761e107605c43c92cda1191`을 공개 Git에서 새로 복제하고, 기존 이미지·빌드 캐시가 없는 전용 Docker에서 인지·판단·제어 및 추론 실행 이미지를 빌드했습니다. CARLA·모델·허가된 비공개 자산도 새로 다운로드했습니다. 재시도에서는 **이번 작업에서 만든 중간 계층만** 재사용했습니다.

Ubuntu 22.04 amd64 / RTX 4080의 새 세션에서 **기동·경로 생성 → 8m 제한 주행 → STOP → 정상 종료를 5회 모두 통과**했습니다. 이동 거리 8.09~8.15m, 최대 실제 속도 4.52~4.86km/h, 충돌 0건입니다. 요청 상한은 5km/h입니다. 분류 TensorRT batch 1·6 수치 비교와 각 500회 반복 검사, CenterPoint tiny 엔진 생성도 확인했습니다. [신규 빌드·회차별 결과](validation/clean-build-20261210.json)를 참고하세요.

**2026-12-10의 기존 10장 신호등 사진 시험 이력은 NOT_PASS입니다.** 최초 고정 입력은 매회 6/10, 일반 크기 보충 입력은 매회 8/10으로 각각 5회 반복됐습니다. 작은 고정 세트의 일치 수이며 모델의 일반화 정확도 60%/80%를 뜻하지 않습니다. 실패 사진을 삭제하거나 정답·임계값을 바꾸지 않았습니다. [입회평가 안내](docs/WITNESS_EVALUATION.md), [실행 키트](evaluation/README.txt), [평가 매뉴얼](evaluation/evaluation_manual.pdf)에 시나리오·명령·실패 사례와 제한을 구분했습니다. **공식 입회평가는 아직 실시하지 않았습니다.**

현재 문서가 포함된 main과 실제 빌드·주행 기준 커밋은 구분합니다. 평가 키트는 위 `5a71421…` 및 인지 소스의 고정 커밋을 복제합니다. 기존 `v0.1.0` 태그는 변경하지 않았습니다.

#### 신규 빌드에서 보완한 사항

캐시가 없는 새 Docker에서 빌드하던 중 AutonomouStuff 패키지 서버가 HTTP 403을 반환하여 기반 이미지 설치가 실패했습니다. 수정 브랜치는 [공식 pacmod3_msgs 소스](https://github.com/astuff/pacmod3_msgs)를 `f16e787d5e3d32d0958c0346363501f0be449b2f`로 고정해 함께 빌드합니다. 기존 PACMOD 인터페이스 소스는 유지하며, SILS에서 사용하는 설치 절차에 접근 불가능한 바이너리 저장소를 등록하지 않습니다.

`sources.lock.json`에는 설치 절차 보완 패치의 SHA256을 기록하고, `prepare.py sources`가 새 복제본에만 적용합니다. 기존 소스 폴더의 준비 기록을 수정하지 말고 새 소스 폴더를 만드세요.

추가로, rootless Docker에서 이미지 정리 중 `/proc/tty/driver` 접근 거부로 중단되는 문제를 보완했습니다. 정리 검색을 이미지의 루트 파일시스템으로 제한해 `/proc`·`/sys`·다른 마운트를 탐색하지 않습니다. 최종 인지·판단·제어 이미지의 빌드와 새 호스트 실행을 확인했습니다.

## 2026-12-10 업데이트: 한 SSD에서 실행

현재 main은 **일반 호스트 Docker에서 자산과 로그를 같은 ext4 파일시스템에 두는 실행 방식**을 지원합니다. 새 세션을 준비할 때 `tools/session.py init`의 필수 인자와 함께 `--storage-layout shared`를 지정하세요. 기본값 `independent`는 기존처럼 서로 다른 파일시스템을 요구합니다.

- 공유형은 **170 GiB 이상의 여유 공간**을 요구하며, 실행 중에도 마운트 동일성·쓰기 가능 여부·파일시스템 오류·여유 공간을 검사합니다.
- 회차별 로그는 CARLA 서버 로그를 포함해 **1.5 GiB 상한**으로 감시합니다. 기존 세션 설정을 직접 고치지 말고 새 세션을 만드세요.
- RTX 4080에서 **기동 → 약 8m 제한 주행 → 정지 → 정상 종료를 5회 모두 통과**했습니다. 요청 속도 상한 5km/h, 실제 거리 8.01~8.18m, 충돌 0회입니다.
- 위 8.01~8.18m 수치는 **기존 자산·이미지를 재사용한 선행 시험**입니다. 이후 수행한 신규 다운로드·전체 빌드의 5회 시험은 위의 신규 빌드 결과에 별도로 기록했습니다. 서로 다른 시험 결과를 합산하지 않습니다.

[회차별 시험 결과](validation/shared-filesystem-20261210.json)와 [세션 준비 방법](docs/INTEGRATION_MANUAL.md#52-새-세션-준비)을 확인하세요. 공유형은 저장장치 장애 격리나 디스크 공간 예약을 제공하지 않습니다. 큰 빌드·다운로드와 주행 시험을 동시에 실행하지 않는 편이 좋습니다.

현재 소스와 문서를 받으려면 새 폴더에 main을 복제하고 실제 커밋을 기록합니다. **기존 `v0.1.0` 태그에는 한 SSD 옵션이 없습니다.** 입회평가 재현에는 `evaluation/evaluate.py clone`으로 고정 커밋을 받으세요.

```bash
git clone --branch main --single-branch https://github.com/OSS-TEST-GROUP/katech-autoware-sils.git katech-autoware-sils-new
cd katech-autoware-sils-new
git rev-parse HEAD
```

이후 통합 매뉴얼의 다운로드·빌드·엔진 생성·세션 준비 절차를 따르세요. 새 폴더를 사용하는 것만으로 신규 빌드 재현 검증이 되는 것은 아닙니다. 해당 검증에서는 기존 SILS 이미지·빌드 캐시·설치 경로의 재사용을 통제하고, 고정 커밋에서 새로 만든 환경의 5회 시험을 별도로 기록해야 합니다.

## 기존 v0.1.0 배포 및 검증 범위

2026-10~11월의 별도 새 설치 시험에서 저속 직진 약 40.6m와 좌회전 약 38.1m의 native ARRIVED·정지·종료를 확인했습니다. 좌회전 차량은 녹색 직진 신호에서 대기하고 녹색+좌회전 신호에서 통과했습니다. 별도 시험에서는 적색+좌회전에 좌회전 통과를 확인했습니다. **카메라 인지에는 Epic 렌더링을 사용해야 하며**, Low 품질에서는 램프 색상 근거가 사라져 안전 정지 대기가 발생했습니다.

**배포 버전: [v0.1.0](https://github.com/OSS-TEST-GROUP/katech-autoware-sils/releases/tag/v0.1.0) — 알려진 제한사항을 포함한 SILS 소스 배포.** 2026-11-02 소유자의 배포 승인에 따라 현재 검증된 범위로 버전을 고정했습니다. S 코스의 실제 연석 간섭과 경사로 요청 속도 초과는 해결되지 않았습니다. S 코스 및 경사로의 정확한 속도 추종은 검증 통과 범위에서 제외하며, 실패한 지도·제어 후보는 포함하지 않습니다. 전체 도로·50km/h·다른 PC·HIL·실차 검증 완료나 안전성 인증이 아닙니다. 상세 결과와 제한은 매뉴얼 6.1절을 확인하세요.

설치는 `git clone --branch v0.1.0 --single-branch https://github.com/OSS-TEST-GROUP/katech-autoware-sils.git`으로 고정 소스를 받거나 위 Release의 **Source code**를 다운로드해 시작합니다. 완성된 대용량 Docker 묶음이 아니라, 고정 소스에서 빌드하고 CARLA·모델·허가된 비공개 지도를 별도로 받는 구성입니다. 배포 범위와 의존 자산은 `release.json`에 기록합니다.

## 구성

2026-11-01에는 같은 PC의 별도 호스트 Docker에서 표준 NVIDIA GPU 연결, CARLA·RViz 실제 창 표시, 위치·목표 입력 토픽 연동, 8.02m 제한 주행·STOP·정상 종료를 추가 확인했습니다. `session.py init --gui`는 차량 중심 지도와 **원본** Camera6 영상을 표시합니다. 마우스로 모든 버튼을 직접 조작한 시험이나 다른 PC 검증으로 확대 해석하지 마세요.

- `sources.lock.json`, `autoware.repos`: 기존 K-Autoware와 하위 저장소 33개의 고정 커밋.
- `patches/`: 별도 로컬 커밋으로만 존재하던 CARLA 센서 기본 설정. 기존 저장소에는 적용하지 않습니다.
- `reference_runtime/`: SILS의 신호 제어, 위치추정 감시, 조향·화면 추적, 브리지, 계획 보정 코드. 개별 파일 대신 세션 실행기를 사용하세요.
- `tools/session.py`: 새 세션 준비·감시·실행·종료. 명시적 포트·ROS domain·이미지 ID·전용 볼륨을 사용하며 기본 시작은 STOP입니다.
- `aihub188_mobilenetv2/`, `ctrack_perception_v2/`: 학습 모델 전처리·후처리·신호 분류 및 투영 코드.
- `models/manifest.json`: 공개 ONNX 파일의 버전·크기·SHA256·입출력 규약.
- `carla.lock.json`: 공식 CARLA 패키지 URL·고정 체크섬. CARLA 본체를 이 Git 저장소에 복사하지 않습니다.
- `map_selection/`: 지도 선택·계획·기본 자산 다운로드 준비 도구. **실행 런처가 아닙니다.**
- `tools/private_assets.py`, `tools/install_assets.py`: 인증된 C-Track 자산·실행 프로필 다운로드, 안전한 새 폴더 설치, 실행 프로필에 맞는 NDT PCD 선택.
- `tools/generate_movements.py`, `tools/overlay_sources.py`: 비공개 지도에서 방향별 차로 연결 생성, 새 소스 트리에 SILS 판단·종료 보정 적용. 생성 결과와 해당 판단 이미지는 비공개 지도 정보를 포함하므로 공개 push하면 안 됩니다.

## 공개 모델

[models-korean-tl-20261030 Release](https://github.com/OSS-TEST-GROUP/katech-autoware-sils/releases/tag/models-korean-tl-20261030)에서 ONNX 4개를 제공합니다. 총 89,468,762 bytes(약 89.47 MB)입니다.

| 모델 | 배치 | 용도 |
|---|---|---|
| YOLOX-S `scale_02` | 1 / 6 | 차량용·보행자용 신호등 검출 |
| MobileNetV2 후보 C | 1 / 6 | 적색·황색·녹색·녹색+좌회전·적색+좌회전·거부 클래스 |

YOLOX의 기존 `car`, `pedestrian` 라벨은 **차량/보행자 객체가 아니라 차량용/보행자용 신호등**을 뜻합니다. 전처리와 출력 해석은 반드시 모델 명세 및 제공 코드를 따르세요.

소유자의 공개 배포 요청에 따라 모델을 게시합니다. 학습 사진·라벨·개인정보·데이터셋 및 이 PC에서 생성한 TensorRT `.engine`은 포함하지 않습니다. ONNX로부터 대상 GPU에서 엔진을 생성하고 수치·판단 결과를 검증해야 합니다. 모델 다운로드가 곧 실차/HIL 사용 승인이나 안전성 보증을 의미하지 않습니다.

## 사용 준비 도구

Ubuntu 22.04 / amd64를 첫 번째 대상 환경으로 합니다. Python 3, PyYAML, Git, vcstool이 필요합니다. 빌드에는 기존 K-Autoware 빌드 문서에 명시된 Docker Buildx 및 NVIDIA 환경 등이 추가로 필요합니다.

```bash
python3 tools/prepare.py plan
python3 tools/prepare.py fetch-models --destination /원하는/새모델폴더
python3 tools/prepare.py fetch-carla --destination /원하는/새CARLA캐시
python3 tools/prepare.py sources --destination /원하는/새빌드작업공간
python3 tools/prepare.py build-base --destination /위에서/준비한빌드작업공간
```

`fetch-*`는 다운로드와 SHA256 검증까지만 수행합니다. CARLA 압축 해제·지도 설치·Autoware 모델 배치·실행은 하지 않습니다. `sources`는 새 폴더만 사용하고 기존 작업 트리를 덮어쓰지 않습니다. `build-base`는 고정 소스로 기본 3개 파티션 이미지를 빌드하는 명령이며, **아래의 SILS 전용 모듈 통합을 완료한 최종 이미지 빌드가 아닙니다.** Docker 이미지는 자동 push하지 않습니다.

CARLA 소스 빌드는 기본값이 아닙니다. 개발자가 필요할 때 Unreal Engine 접근 권한을 준비한 뒤 추가할 선택 기능이며 아직 자동화하지 않았습니다.

## 별도 설치 검증 절차

아래는 준비 절차 요약입니다. 실행은 통합 매뉴얼 5절을 따르세요. 기존 작업 폴더와 다른 새 경로를 사용하세요. CARLA 설치에는 최소 60 GiB 여유 공간을 요구하며, 소스 컨테이너 빌드 공간은 별도로 필요합니다. 기본 실행 방식은 별도 파일시스템의 로그 경로와 자산 150 GiB·로그 20 GiB 여유를 요구합니다. 이 수정 브랜치에서는 일반 호스트 Docker에 `init --storage-layout shared`를 명시하면 한 ext4 파일시스템에서도 합산 170 GiB 여유 및 동일한 오류 감시 조건으로 실행할 수 있습니다. 소스 폴더만 SSD에 놓아도 Docker 이미지가 자동으로 그 SSD에 저장되는 것은 아닙니다.

`DOWNLOADS`와 `INSTALL`은 사용자가 선택한 새 다운로드·설치 경로입니다. C-Track 다운로드는 GitHub 자격 증명 도우미 또는 `GH_TOKEN`/`GITHUB_TOKEN` 환경의 기존 읽기 권한을 사용합니다. 토큰을 명령 인자나 설정 파일에 직접 적지 마세요. C-Track 저장소가 비공개인지 확인하며 자산 서버로 인증 토큰을 전달하지 않습니다.

```bash
python3 tools/prepare.py fetch-carla --destination "$DOWNLOADS/carla"
python3 tools/prepare.py fetch-models --destination "$DOWNLOADS/models"
python3 tools/private_assets.py --map ctrack --cache "$DOWNLOADS/private"
python3 tools/install_assets.py --map ctrack --downloads "$DOWNLOADS" --destination "$INSTALL"
python3 tools/check_models.py --models "$DOWNLOADS/models" --output "$INSTALL/models-check.json"
```

설치에는 `zstd`와 보안 업데이트된 Python의 `tarfile.data_filter`가 필요합니다. 모델 검사에는 `requirements-inference.txt`의 Python 의존성이 필요합니다. 크기·SHA256이 다르거나 기존 설치 폴더가 있으면 덮어쓰지 않고 중단합니다. 실패한 부분 설치도 자동 삭제하지 않습니다.

NDT에는 보충 프로필의 `sils_map_config/ndt/pointcloud_map.pcd`를 사용합니다. 기본 자산의 이전 PCD와 섞지 않습니다. `assets-installation.json`의 `runtime_ready: false`는 **자산 설치만으로 세션이 기동되지 않았음**을 뜻합니다. 세션 준비·실행 결과는 별도의 `session.json`, `last-run.json`에서 확인합니다.

지도별 계획 소스 준비에는 Native Lanelet2 Python 바인딩과 NumPy가 필요합니다. `SILS_SOURCE`는 `prepare.py sources`로 준비한 새 소스 트리이며 기존 빌드 중인 트리를 사용하지 마세요.

```bash
python3 tools/generate_movements.py --installation "$INSTALL"
python3 tools/overlay_sources.py apply --destination "$SILS_SOURCE" --installation "$INSTALL"
python3 tools/overlay_sources.py verify --destination "$SILS_SOURCE"
python3 tools/prepare.py build-sils --destination "$SILS_SOURCE"
```

일반 Lanelet2에서 지원하지 않는 `speed_bump` 경고는 방향 연결 생성 용도로만 구분해 기록합니다. 다른 해석 오류, 누락된 차로·신호 규칙은 거부합니다. 지도 원본에서 과속방지턱을 삭제하지 않으며 Autoware용 지도는 그대로 유지합니다.

`build-sils`는 준비한 네이티브 소스를 빌드하는 명령입니다. 런처·GPU 엔진·런타임 설정 연결까지 완료했다는 의미는 아닙니다. 빌드 결과는 자동 업로드하지 않습니다.

2026-10-30 별도 설치에서 다운로드 무결성, 모델 4개의 CPU 기본 추론, 지도별 연결 재생성, CARLA 자산 기동, 새 SILS 빌드와 제한 주행을 확인했습니다. 다른 PC의 설치 성공을 보장하지 않으며 상세 결과는 `validation.json`을 참고하세요.

## 비공개 지도와 분리

C-Track 지도, PCD, 신호등·지주 3D 자산, 실제 배치 좌표와 지도별 실행 설정은 [별도 비공개 저장소](https://github.com/OSS-TEST-GROUP/katech-C-Track-Carla-map)에만 보관합니다. 이 공개 저장소에는 해당 파일을 넣지 않습니다. 권한 있는 사용자는 다운로드·설치 후 `tools/session.py init --map ctrack`으로 연결합니다. 지도별로 생성한 판단 이미지도 공개하지 마세요.

Town을 선택해도 대응하는 Autoware Lanelet2/PCD/좌표 설정이 있어야 합니다. C-Track 설정을 다른 지도에 대신 적용하지 않습니다.

## 지원 범위와 제한

1. 10월 30일의 선택 구간·신호 시험은 RAID 전용 중첩 Docker에서, 11월 1일의 GUI·8m 시험은 별도 일반 호스트 NVIDIA Docker에서 수행했습니다. 같은 PC 시험이며 다른 PC는 미검증입니다.
2. 차량 위치추정은 NDT·EKF입니다. 신호등 ROI 투영에는 시뮬레이터 GT 위치 가정이 남아 있지만 신호 상태는 카메라 모델로 추론합니다.
3. 추가 시험에서 선택한 우회전 1개와 분산 일반 도로 7개 구간의 도착·정지 및 차체 도로 영역 검사를 통과했습니다. 모든 우회전·전체 도로·S 코스·고속·일반 날씨/거리 인식 정확도·전체 GUI 마우스 조작 절차·HIL·실차 검증은 아닙니다. 설정별 결과와 실제 속도는 매뉴얼 6.1절을 확인하세요.
4. 현재 실행 프로필은 C-Track만 지원합니다. 다른 Town에는 대응하는 지도·PCD·차량·신호 프로필이 필요합니다.

`reference_runtime`는 명시적 실행 설정과 고정 컨테이너 내부 경로(`/code`, `/results` 등)를 사용합니다. `tools/container_command.py`는 파티션 실행 명령을 구성하고 `tools/session.py`가 소유권·파일시스템·공간·로그 예산과 종료를 감시합니다. 기본 시작은 STOP이며 제한 자율주행 시험은 `--trial`을 명시할 때만 수행합니다.

SILS 변경은 기존 `katech-autoware`의 HIL·실차 배포에 자동 병합하지 않습니다. 공개 여부와 별개로 실차/HIL 검증은 별도입니다.
