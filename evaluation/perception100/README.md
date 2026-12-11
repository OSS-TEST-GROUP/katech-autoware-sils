# 한국형 신호등 인지 SW: 100장 기능시험

**이 모듈의 독립 문서:** [신호등 100장 평가 PDF](manual.pdf). CARLA SILS 평가는 [별도 PDF](../sils_evaluation_manual.pdf)를 사용하세요.

고정 사진 **100장(주간 50·야간 50)**에서 검출·상태 분류를 수행하고 **5회 반복**합니다. 각 회차 **90/100 이상** 및 무효 ROI 처리 성공, 회차 간 동일 출력을 확인합니다.

- [시험 시나리오](SCENARIO.md)
- [설치·실행 매뉴얼 PDF](manual.pdf)
- [별첨 A: 입력 선정·실행 조건](METHODS.md) — 시나리오와 함께 확인
- [새 설치 재현 기록](../../validation/perception100-reproduction-20261211.json)

이 폴더가 **현재 100장 시나리오**입니다. 상위 `evaluation/`의 기존 10장 평가기와 혼용하지 마세요. SILS 주행 평가 절차는 [별도 통합 매뉴얼](../../docs/INTEGRATION_MANUAL.md)에 있습니다.

## 1. 준비

검증 환경은 **Ubuntu 22.04, x86-64, Python 3.10**입니다. 인터넷 연결과 Git, Python venv가 필요합니다. 이 사진 시험에는 Docker·ROS·CARLA 추가 설치가 필요하지 않습니다. 작업 공간은 3 GiB 이상을 권장합니다. AIHub 전체 데이터 용량은 별도입니다.

```bash
sudo apt update
sudo apt install -y git python3 python3-venv

git clone --depth 1 --branch main \
  https://github.com/OSS-TEST-GROUP/katech-autoware-sils.git
cd katech-autoware-sils/evaluation/perception100

export EVAL_WORK="$HOME/katech-perception100-run"
python3 run.py setup --work-dir "$EVAL_WORK"
```

`setup`은 새 가상환경에 버전 고정 라이브러리를 설치하고, 공개 저장소를 고정 커밋으로 복제한 뒤 공개 모델 4개를 다운로드합니다. 모델 크기와 SHA256을 검사합니다. 기존 Autoware 설치본은 필요하지 않습니다. `setup.json`, `installed-packages.txt`, `repos/clone-evidence.json`이 남습니다. 재실행 시 기존 소스·모델은 검사하며 임의 버전으로 교체하지 않습니다.

## 2. 시험 사진 준비 — A 또는 B 중 하나

**공개 Git에는 사진 원본이 포함되어 있지 않습니다.** 아래 두 방법 모두 `inputs.lock.json`에 지정된 동일한 100장만 사용합니다. 임의로 준비한 100장이나 다른 모델 출력으로 대체할 수 없습니다.

### A. 제공받은 평가 사진 폴더 사용

평가 담당자에게 `private-fixtures` 폴더가 들어 있는 **100장 입력 묶음**을 받으세요. 압축을 풀고 실제 사진 폴더를 지정합니다. 이전에 전달된 `100장_기능시험자료_PRIVATE_v3.zip`의 `private-fixtures` 폴더도 호환됩니다.

```bash
python3 run.py inputs --work-dir "$EVAL_WORK" \
  --fixtures-dir "/path/to/private-fixtures"
```

`/path/to/private-fixtures`를 실제 위치로 바꾸세요. 원본 폴더는 수정하지 않으며, 각 이미지의 크기·체크섬을 확인하고 작업 폴더에 복사합니다.

### B. 보유한 AIHub 원본에서 동일 사진 추출

[AIHub 188 데이터셋](https://aihub.or.kr/aihubdata/data/view.do?dataSetSn=188)의 이용 자격을 갖추고 Validation 원천데이터 TAR 파일을 준비하세요. 공개 메타데이터에 기록한 위치와 체크섬으로 동일 이미지를 추출합니다. ZIP 안에 TAR가 있다면 TAR 파일이 보이도록 먼저 ZIP을 해제하세요. TAR 내부 JPG는 별도로 전부 풀 필요가 없습니다.

```bash
python3 run.py inputs --work-dir "$EVAL_WORK" \
  --data-root "/path/to/AIHub-dataset"
```

폴더 아래를 재귀 검색합니다. 필요한 TAR 이름은 `inputs.lock.json`의 `archive_member.tar_basename`에 있습니다. TAR 버전이나 내용이 달라 체크섬이 맞지 않으면 중단합니다. 이 경우 A 방식의 고정 사진 묶음을 받으세요.

## 3. 확인 후 5회 실행

```bash
python3 run.py verify --work-dir "$EVAL_WORK"
python3 run.py run --work-dir "$EVAL_WORK" \
  --output "$EVAL_WORK/results-01"
```

각 회차는 새 프로세스에서 100장을 처리합니다. 같은 100장을 5회 반복하며, 입력·모델·도구 버전을 고정합니다. 결과 폴더가 있으면 덮어쓰지 않습니다. 다시 실행할 때는 `results-02`처럼 새 경로를 사용하세요. 중단은 `Ctrl+C`이며, 중단된 결과는 완료로 집계하지 않습니다.

## 4. 결과 확인

```bash
cat "$EVAL_WORK/results-01/summary.json"
cat "$EVAL_WORK/results-01/summary.csv"
```

정상 완료 시 `status`가 `PASS_CURATED_FUNCTIONAL_REHEARSAL`이고, 다섯 회차의 `correct >= 90`, `passed: true`, `identical_to_first: true`를 확인합니다. `round-01`~`round-05`의 `result.json`에는 사진별 박스·분류·판정, `console.txt`에는 실행 로그가 있습니다.

- 종료 코드 0: 절차 성공. `setup`과 `inputs`의 성공은 기능시험 통과를 뜻하지 않습니다.
- 시험 실행의 0: 다섯 회차 기능·반복 판정 통과.
- 0 이외: 실패 또는 환경/입력 오류. 로그를 확인하고 새 결과 폴더에서 재실행.
- 원본 라벨 검수와 공식 입회 서명은 평가자가 별도로 기록합니다. 공개 기록은 자체 리허설입니다.

## 5. 자주 생기는 문제

| 메시지/상황 | 조치 |
|---|---|
| Python 3.10 요구 | Ubuntu 22.04의 Python 3.10으로 실행 |
| `venv` 생성 실패 | `python3-venv` 설치 확인 |
| GitHub/PyPI 연결 실패 | 네트워크·프록시 확인 후 `setup` 재실행. 부분 복제 폴더가 남으면 새 작업 폴더 사용 |
| 입력 파일/체크섬 불일치 | 고정 사진 묶음 또는 대응하는 AIHub 원본 확보. 체크섬 검사를 제거하지 않음 |
| 고정 manifest와 다름 | `inputs` 명령으로 준비. 라벨·박스·파일 목록 수동 수정 금지 |
| 결과 폴더가 존재함 | 다른 `--output` 경로 지정 |
| 처리 시간이 오래 걸림 | PC 성능에 따라 다름. 이 절차에는 실시간 처리속도 합격 기준이 없음 |

## 6. 보관할 기록

`setup.json`, `installed-packages.txt`, `repos/clone-evidence.json`, `fixtures/fixtures.json`, 결과 폴더 전체와 사용한 Git 커밋을 보관하세요. 입회자·시험일·PC 사양·서명은 [시나리오의 기록표](SCENARIO.md#입회-기록표)에 기입합니다. 실제 시험 조건은 [별첨 A](METHODS.md)를 함께 전달하세요.
