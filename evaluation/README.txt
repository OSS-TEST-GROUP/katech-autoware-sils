공개 SW 통합 기능평가 키트 / 2026-12-11 / 통합본 v2

최신 매뉴얼: evaluation_manual.pdf (11쪽), evaluation_manual.txt
범위: CARLA SILS S-01 + 한국형 신호등 KTL-FUNC-100-v1
입력 선정·실행 조건은 통합 매뉴얼 별첨 A와 함께 적용합니다.

1. 공통 준비
공개 Git 저장소를 복제하고 저장소 루트에서 실행합니다.
  export KIT_ROOT="$PWD/evaluation"
  export EVAL_ROOT="$HOME/katech-evaluation-work"
  python3 "$KIT_ROOT/perception100/run.py" setup --work-dir "$EVAL_ROOT"
Ubuntu 22.04 amd64, Python 3.10, git 및 python3-venv가 필요합니다.
이 명령은 사진 평가 가상환경·고정 소스·모델을 준비합니다.
SILS의 드라이버·Docker/Toolkit·CARLA Python·Lanelet2를 자동 설치하지 않습니다.

2. 신호등 100장
담당자가 제공한 사진 폴더 또는 대응 AIHub 원본 TAR에서 같은 100장을 준비합니다.
  python3 "$KIT_ROOT/perception100/run.py" inputs --work-dir "$EVAL_ROOT" \
    --fixtures-dir "/path/to/private-fixtures"
  python3 "$KIT_ROOT/perception100/run.py" verify --work-dir "$EVAL_ROOT"
  python3 "$KIT_ROOT/perception100/run.py" run --work-dir "$EVAL_ROOT" \
    --output "$EVAL_ROOT/perception-results-01"
AIHub TAR 추출 대안 및 설치/오류 대응: perception100/README.md
회차별 100개 전부 수행, 90개 이상 통과와 무효 ROI 처리 성공이 필요합니다.
5회 동일 출력 확인 후 PASS_CURATED_FUNCTIONAL_REHEARSAL로 기록합니다.
현재 100장에는 기존 evaluate.py perception 명령을 사용하지 않습니다.

3. CARLA SILS
통합 매뉴얼 2쪽의 호스트 준비를 완료한 뒤 6~8쪽을 순서대로 수행합니다.
- 고정 CARLA·모델·비공개 C-Track 다운로드
- 소스와 native 인지·판단·제어 이미지 및 실행 이미지 빌드
- 현재 GPU의 분류 엔진 준비·검증
- 새 세션 init 및 CenterPoint 최초 엔진 준비
- 정지 상태 점검, preflight, evaluate.py sils로 5회 제한 주행
- STOP·정상 종료 및 원본 회차 로그 확인

명령에서 SILS_PYTHON은 CARLA·지도 의존성을 준비한 호스트 Python입니다.
  "$SILS_PYTHON" "$KIT_ROOT/evaluate.py" sils \
    --repos "$EVAL_ROOT/repos" --session "$SILS_SESSION/session.json" \
    --sils-python "$SILS_PYTHON" --out "$EVAL_ROOT/sils-results-01"
독립된 자산·로그 파일시스템은 independent, 같은 파일시스템은
init과 preflight에 모두 --storage-layout shared를 사용합니다.
통합 매뉴얼은 일반 호스트 Docker의 기본 socket을 기준으로 작성했습니다.

4. 결과와 입회
신호등 100장: 새 공개 복제·환경에서 매회 100/100, 동일 출력.
SILS: 신규 빌드의 8m 제한 주행 5/5회, 충돌 0, STOP·정상 종료 확인.
두 결과 모두 같은 PC의 별도 환경에서 수행한 자체 리허설입니다.
공식 입회 시 새 결과 폴더에서 실행하고 통합본 10쪽의 기록표에 서명합니다.
소스·입력·모델·도구의 버전/체크섬, 각 회차 로그를 함께 보관합니다.

5. 과거 자료
기존 10장 평가기는 과거 결과 재현용으로 보존합니다.
원래 6/10, 보충 8/10의 NOT_PASS를 현재 결과로 소급 변경하지 않습니다.
과거 PDF는 Git 커밋 7579257…의 evaluation/evaluation_manual.pdf입니다.
최신 통합본에서는 별첨 A에 과거 이력을 구분했습니다.
