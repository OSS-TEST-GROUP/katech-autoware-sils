현재 신호등 인지 100장 시험: perception100/README.md
시나리오: perception100/SCENARIO.md / PDF: perception100/manual.pdf
입력 선정·실행 조건: perception100/METHODS.md (함께 제공)
100장에는 perception100/run.py를 사용합니다. 아래의 기존 10장 평가기와 혼용하지 마세요.
SILS 시험은 아래 기존 절차를 따릅니다.

---------------- 2026-12-10 기존 시험 이력/절차 ----------------

공개 SW 입회평가 실행 키트 / 2026-12-10

대상: K-Autoware SILS, 한국형 신호등 인지 SW (2개 모듈)
공식 입회 결과가 아닌 재현 가능한 시험 절차와 사전시험 자료입니다.
최신 결과: rehearsal-status.json / evaluation_manual.pdf
원본 결과보고서 6.1절 보완 문안과 입회자 서명표는 매뉴얼 끝부분에 있습니다.

1. 버전과 권한
targets.lock.json의 전체 커밋을 기준으로 평가합니다. SILS의 기존 v0.1.0
태그에는 이번 저장장치·빌드 보정이 없으므로 태그만 복제하지 않습니다.
인지 상위 b371b2dd… 및 하위 b35f857d…는 기존 보고서의 조회 불가 커밋을
대체할 후보입니다. 원본 PDF는 보존하며 입회 전 버전 표기를 확정합니다.
공개 키트에는 C-Track/PCD/3D 자산과 AIHub 사진을 포함하지 않습니다.
권한 있는 담당자가 비공개 자료를 별도 제공해야 합니다.

2. 새 평가 폴더와 공개 소스 복제 (키트 폴더에서 실행)
  export EVAL_ROOT="$HOME/witness-evaluation-new"
  mkdir -p "$EVAL_ROOT"
  /usr/bin/python3 -m venv "$EVAL_ROOT/venv"
  env -u PYTHONPATH "$EVAL_ROOT/venv/bin/python" -m pip install -r requirements.txt
  /usr/bin/python3 evaluate.py clone --destination "$EVAL_ROOT/repos"
clone은 자격 증명 없는 공개 HTTPS 복제 및 커밋/소스 상태 검사를 수행합니다.
기존 clone/result 폴더를 덮어쓰지 않습니다. clone-evidence.json을 보존합니다.

3. 공개 모델 확보
  export PKG="$EVAL_ROOT/repos/universe/perception/autoware_korean_traffic_light_models"
  PYTHONPATH="$PKG" "$EVAL_ROOT/venv/bin/python" -m \
    autoware_korean_traffic_light_models.model_io download --directory "$EVAL_ROOT/models"
모델 4개의 크기/SHA256을 확인합니다. 사진 시험은 batch 1 모델 2개를 실행합니다.

4. 인지 기능 5회 시험
담당자가 승인한 private-fixtures 폴더를 EVAL_ROOT에 두고 원본 사진과
review.png, fixtures.json의 라벨/박스/체크섬을 확인합니다.
입력은 준비 도구가 생성하는 01-daylight-red부터 10-night-redleft까지의
10개 식별자와 해당 상태를 갖춰야 하며 누락·중복·추가는 거부합니다.
  env -u PYTHONPATH "$EVAL_ROOT/venv/bin/python" evaluate.py perception \
    --repos "$EVAL_ROOT/repos" --models "$EVAL_ROOT/models" \
    --fixtures "$EVAL_ROOT/private-fixtures/fixtures.json" \
    --out "$EVAL_ROOT/perception-rehearsal-01"
모든 사진의 검출 IoU >= 0.5, 정답 crop 및 검출 crop의 분류/신호 요소 일치,
잘못된 ROI의 UNKNOWN 처리를 5회 모두 만족해야 PASS입니다.
종료 코드 0=5회 통과, 1=실패/미완료. 동일 오답이 5회 반복돼도 합격이 아닙니다.
이 수치와 입력은 제안안이며 입회 전 승인해야 합니다. 변경 시 새 버전으로
5회 전체를 재수행합니다. 실패 표본 제거·결과 파일 덮어쓰기를 하지 않습니다.
기존 최초 입력은 매회 6/10, 별도 일반 크기 입력은 매회 8/10, 모두 NOT_PASS입니다.
이는 작은 고정 세트의 일치 수이며 일반화 정확도를 뜻하지 않습니다.

5. SILS 신규 설치/빌드
evaluation_manual.pdf와 고정 소스의 docs/INTEGRATION_MANUAL.md를 함께 읽으세요.
공식 CARLA 0.9.15, 비공개 C-Track 프로필/PCD, ONNX/CenterPoint,
인지·판단·제어의 native 이미지, 해당 GPU에서 검증한 분류 엔진이 필요합니다.
실행은 일반 호스트 NVIDIA Docker를 사용합니다. rootless 빌드 환경은
별도 선택 사항이며 기존 이미지를 가져와 신규 빌드처럼 보고하면 안 됩니다.
공개 HTTPS 빌드에 불필요한 SSH 전달이 생기면 해당 실행에서 SSH_AUTH_SOCK을
해제하세요. 다른 사용자의 Docker/SSH 설정을 변경하지 않습니다.
호스트 실행 Python에는 CARLA 0.9.15, PyYAML, Lanelet2 등이 필요합니다.

기본 independent 모드는 서로 다른 파일시스템을 요구합니다.
동일 파일시스템은 init과 preflight에 --storage-layout shared를 명시하고
170GiB 이상의 합산 여유 공간 및 파일시스템 상태 검사를 통과해야 합니다.
이는 실행 여유 기준이며 전체 소스/빌드 공간은 추가로 필요합니다.

새 세션 준비는 매뉴얼의 init 명령을 사용하세요. 이전 session.json을
경로만 바꾸어 재사용하지 마세요. 새 태그를 --perception/--decision/--control로
지정할 수 있습니다. 생성된 session.json은 이미지 ID와 모델/지도 해시를 고정합니다.
최초 실행 전 native-engine-preparation.txt의 명령으로 해당 세션의 CenterPoint
엔진을 준비하세요. 정상 호스트 Docker용이며, 소유한 데이터 볼륨만 사용합니다.
분류 엔진과 별도로 필요한 과정입니다. 종료 코드 0과 엔진 생성 완료 로그를
보존한 뒤 정지 상태의 기동 점검으로 넘어갑니다.

6. 준비 점검 및 SILS 5회 시험 (키트 폴더에서 실행)
  export SILS_PYTHON=/absolute/path/to/host-venv/bin/python
  "$SILS_PYTHON" evaluate.py preflight --repos "$EVAL_ROOT/repos" \
    --installation "$SILS_INSTALL" --runtime "$SILS_LOG_PARENT" \
    --storage-layout shared --output "$EVAL_ROOT/preflight.json"
  "$SILS_PYTHON" "$EVAL_ROOT/repos/sils/tools/session.py" run \
    --session "$SILS_SESSION/session.json" --check-route --check-only --seconds 500
  "$SILS_PYTHON" evaluate.py sils --repos "$EVAL_ROOT/repos" \
    --session "$SILS_SESSION/session.json" --sils-python "$SILS_PYTHON" \
    --out "$EVAL_ROOT/sils-rehearsal-01"
서로 다른 파일시스템이면 shared 대신 independent를 사용합니다.
각 회차에서 기동/새 경로/5km/h 요청 상한의 8m 제한 주행/STOP/종료를 수행합니다.
요청 속도와 별도로 기존 실행기의 물리 속도 감시 한계 2.2m/s를 적용합니다.
충돌 0, 실제 거리 >=8m, 정지 확인, 3개 파티션 정상 종료 및 새 로그가 필요합니다.
전체 교차로/장애물 회피/50km/h/실차 안전 인증 시험이 아닙니다.

정상 중단 (다른 터미널)
  "$SILS_PYTHON" "$EVAL_ROOT/repos/sils/tools/session.py" shutdown \
    --session "$SILS_SESSION/session.json"
환경 오류/정리 실패/시간 초과는 자동 다음 회차를 막습니다. 원인 보완 후
새 결과 폴더로 재시험합니다. 모든 컨테이너를 일괄 강제 종료하지 마세요.

7. 증거 및 범위
summary.json/CSV, 각 round의 result/console/bounded-drive, 원본 runtime_evidence,
clone-evidence, lock/manifest, 설치/이미지/엔진 기록, 화면과 서명을 함께 보관합니다.
평가 스크립트/입력/모델 변경 전후 해시를 보존합니다. mode=rehearsal은 유지하고
입회자 서명 기록표로 공식 평가 여부를 별도 확정합니다.
현재 SILS 신호 경로: YOLOX ONNX Runtime CPU + MobileNetV2 TensorRT GPU.
사진 평가: 두 모델 ONNX Runtime CPU 기준 어댑터. native CUDA/ROS 동등성,
실시간 지연/정확도 인증, ARM/HIL 실보드 검증을 대신하지 않습니다.
차량 위치추정은 NDT/EKF이며 신호 ROI 투영에는 시뮬레이터 GT 위치가 사용됩니다.
CenterPoint GPU 검증과 YOLOX GPU 검증을 혼동하지 마세요.

도구 검사
  /usr/bin/python3 -m unittest test_evaluator.py
이 회귀 검사는 판정 도구 확인이며 제품 기능평가 5회 실적으로 합산하지 않습니다.
