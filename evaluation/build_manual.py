"""Build an independent evaluation manual; never changes the source report."""
from pathlib import Path
import json
from xml.sax.saxutils import escape
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Preformatted
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT=Path(__file__).resolve().parent
STATUS=json.loads((ROOT/'rehearsal-status.json').read_text())
pdfmetrics.registerFont(TTFont('Korean','/usr/share/fonts/truetype/nanum/NanumBarunGothic.ttf'))
pdfmetrics.registerFont(TTFont('KoreanBold','/usr/share/fonts/truetype/nanum/NanumBarunGothicBold.ttf'))
pdfmetrics.registerFont(TTFont('Code','/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'))
NAVY=colors.HexColor('#17364D'); TEAL=colors.HexColor('#087F8C')
styles={
 'title':ParagraphStyle('title',fontName='KoreanBold',fontSize=21,leading=29,textColor=NAVY,spaceAfter=16,wordWrap='CJK'),
 'h':ParagraphStyle('h',fontName='KoreanBold',fontSize=13,leading=19,textColor=TEAL,spaceBefore=10,spaceAfter=8,wordWrap='CJK'),
 'p':ParagraphStyle('p',fontName='Korean',fontSize=10,leading=15,spaceAfter=9,wordWrap='CJK'),
 'cell':ParagraphStyle('cell',fontName='Korean',fontSize=9,leading=13,wordWrap='CJK'),
 'code':ParagraphStyle('code',fontName='Code',fontSize=7.4,leading=11,backColor=colors.HexColor('#F1F5F8'),borderPadding=8,spaceAfter=9),
}
story=[]; plain=[]
def p(text,style='p'):
    story.append(Paragraph(escape(text).replace('\n','<br/>'),styles[style]));plain.append(text+'\n')
def code(text):
    text=text.replace('# 다른 터미널에서 정상 종료 요청','# Request a normal stop from another terminal')
    if any(pdfmetrics.stringWidth(line,'Code',7.4)>490 for line in text.splitlines()):
        raise ValueError('Code line too wide')
    story.append(Preformatted(text,styles['code']));plain.append(text+'\n')
def page(title):
    if story:story.append(PageBreak())
    p(title,'title')
def table(headers,rows,widths):
    data=[[Paragraph(escape(str(v)).replace('\n','<br/>'),styles['cell']) for v in row] for row in [headers]+rows]
    t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#DCE9EF')),('VALIGN',(0,0),(-1,-1),'TOP'),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#BCCAD2')),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8)]))
    story.append(t);story.append(Spacer(1,10));plain.append('\n'.join(' | '.join(map(str,row)) for row in [headers]+rows)+'\n')

page('공개 SW 기능평가\n시나리오 및 실행 매뉴얼')
p('K-Autoware SILS / 한국형 신호등 인지 SW','h')
p('작성일 2026-12-10  |  입회평가 절차·자료 최종 정리본\n대상 소스는 고정하고, 사전시험 결과와 공식 입회 판정을 분리합니다.')
table(['구분','준비 상태'],[
 ['소스와 모델','공개 소스 3개 커밋 확인, 공개 ONNX 4개 다운로드 및 해시 검사 완료'],
 ['인지 사전시험','최초 입력 매회 6/10, 일반 크기 보충 입력 매회 8/10. 각 5회 반복, 모두 종합 NOT_PASS'],
 ['신규 빌드·SILS',STATUS['sils_summary']],
 ['입회평가','미실시. 사진·라벨·시험 기준·버전 정정안을 입회 전 확정 필요']
],[105,400])
p('1. 적용 범위','h')
p('원본 「결과보고서(2026)_자율주행 소프트웨어 성능 및 공개 여부 입회평가__수정중」의 6.1절(6~7쪽)을 보완하는 별도 절차서입니다. 20쪽의 공개 SW 평가 방법에 따라 공개 소스 확보와 목표 기능 5회 반복 수행을 함께 확인합니다. Git 복제만 5회 반복하는 방식은 사용하지 않습니다.')
p('이 문서는 전체 4개 공개 SW 가운데 위 2개 SW만 다룹니다. Decision AP, Radar4VoxMap 및 별도 판단 성능 시험의 8Hz·100ms·궤적 오차 지표는 본 판정에 합산하지 않습니다.')
p('공개 소스·모델과 비공개 C-Track·PCD·3D 자산·AIHub 사진을 구분합니다. 평가자에게 필요한 자료를 적법하게 제공하되 비공개 자료를 공개 Git에 올리지 않습니다.')
p('판정 원칙','h')
p('동일한 입력·버전·조건으로 각 모듈을 5회 실행합니다. 실패와 중단도 모두 보존합니다. 5회 모두 목표 기능을 충족한 경우에만 최종 합격 후보로 기재하고 입회자의 서명으로 확정합니다. 이 문서의 합격 기준은 제안안이며 원본 보고서에 이미 확정된 수치 기준처럼 표현하지 않습니다.')

page('평가 대상 버전과 정정안')
lock=json.loads((ROOT/'targets.lock.json').read_text())
for name,title in [('sils','K-Autoware SILS'),('autoware','한국형 신호등 인지 상위 저장소'),('universe','실제 인지 패키지 하위 저장소')]:
    p(title,'h');p(lock[name]['url']);p('참조: '+lock[name]['ref']+'\n고정 커밋: '+lock[name]['commit'])
p('보고서 9쪽의 인지 커밋 정정 제안','h')
p('기존 표기 c54ccc93f04f6642603506b3943002eddcbb0b5e는 조회되지 않았습니다. 상위 저장소 b371b2dd…와 해당 autoware.repos가 고정한 하위 저장소 b35f857d…를 후보로 준비하는 데 사용자 동의를 받았습니다. 원본 PDF는 수정하지 않았으며 입회 전 두 커밋을 함께 표기하도록 확정해야 합니다.')
p('인지 패키지 경로: universe 저장소의 perception/autoware_korean_traffic_light_models. v0.3.0은 배포 버전 표기이며 동일 이름의 Git 태그 존재를 가정하지 않습니다. SILS의 기존 v0.1.0 태그는 유지하고, 본 평가에서는 위 보정 커밋을 별도로 고정합니다. 기존 태그만 복제하면 이번 보정이 포함되지 않습니다.')
p('모델 및 보조 자료의 고정','h')
p('공개 Release models-korean-tl-20261030의 YOLOX-S scale_02 및 MobileNetV2 Candidate C를 사용합니다. Batch 1·6 모델 4개의 전체 SHA256은 공개 manifest.json에 있고, 사진 시험에서는 batch 1 두 파일을 실제 실행합니다. batch 6 파일을 다운로드했다는 사실만으로 batch 6 기능 검증을 주장하지 않습니다.')
p('targets.lock.json, 사진 fixtures.json, 모델 manifest.json, 새 세션 session.json, 평가 스크립트 체크섬을 함께 보관합니다. 소스·모델·라벨·ROI·임계값 변경 시 새 시험 버전과 변경 사유를 기록하고 5회 전체를 재수행합니다.')

page('SILS 기능평가 시나리오')
p('S-01 | 새 세션의 제한 자율주행과 정상 종료','h')
p('목표 기능: CARLA 0.9.15와 native K-Autoware 인지·판단·제어의 연결, 위치추정과 경로 생성, 차량 이동 및 STOP·정상 종료를 확인합니다. 1회는 아래 전 과정을 뜻하며 총 5회 반복합니다.')
table(['순서','조작 / 입력','확인할 출력'],[
 ['1','고정된 C-Track 프로필과 신규 평가 세션으로 기동','CARLA 및 native 3개 파티션 정상 기동, 초기 모드 STOP'],
 ['2','실행기가 프로필의 초기 위치와 시험 goal 적용','새 NDT pose, kinematic_state, trajectory 및 제어 명령 수신'],
 ['3','명시적 --trial 요청','5km/h 요청 상한으로 약 8m 제한 자율주행'],
 ['4','지정 거리 도달 후 STOP','주행 기록의 stop_confirmed=true, 물리 속도 정지 확인'],
 ['5','세션 소유 프로세스만 종료','shutdown_passed=true, 3개 파티션 정상 종료, 충돌 없음']
],[35,230,240])
p('회차 합격 기준안','h')
p('새 result.json의 startup_passed, shutdown_passed, explicit_bounded_trial.passed가 모두 true이고 충돌 수가 0이어야 합니다. bounded-drive.json의 engaged, distance_completed, stop_confirmed, passed가 true이고 실제 누적 이동 거리 ≥8m여야 합니다. 요청 상한은 5km/h로 고정합니다.')
p('기존 실행기의 물리 속도 감시 한계 2.2m/s를 그대로 적용합니다. 이는 5km/h 속도 추종 오차의 인증 기준이 아닙니다. 로그 누락, 이전 회차 결과 재사용, 비정상 종료, 시간 초과는 합격으로 처리하지 않습니다.')
p('기능 범위의 한계','h')
p('이 기본 시나리오는 전체 목표 지점 도착·모든 교차로·좌우회전·장애물 회피 시험이 아닙니다. 기존 S 코스 연석 간섭·경사로 속도 추종 문제의 해결을 뜻하지 않습니다. 차량 위치추정은 NDT/EKF이나 신호 ROI 투영에는 시뮬레이터 GT 위치 가정이 남아 있습니다. 별도 기능을 요구하면 해당 경로·판정·입력을 추가로 고정해야 합니다.')

page('신호등 인지 기능평가 시나리오')
p('P-01 | 고정 사진의 검출·분류·신호 출력','h')
p('평가 단위는 하나의 한국형 신호등 인지 SW입니다. YOLOX와 MobileNet을 별개 공개 SW 2건으로 중복 산정하지 않습니다. 각 회차에서 모든 사진과 무효 ROI를 시험하고 총 5회 새 프로세스로 반복합니다.')
table(['입력 / 조건','기대 출력'],[
 ['주간·야간 × 적색','차량 신호 검출, red / 원형 적색'],
 ['주간·야간 × 황색','차량 신호 검출, yellow / 원형 황색'],
 ['주간·야간 × 녹색','차량 신호 검출, green / 원형 녹색'],
 ['주간·야간 × 녹색+좌회전','greenleft / 녹색 원형 + 녹색 좌회전'],
 ['주간·야간 × 적색+좌회전','redleft / 적색 원형 + 녹색 좌회전'],
 ['이미지 밖 무효 ROI','unknown, 동일 식별자 유지. 정지 신호가 통과 신호로 대체되지 않음']
],[230,275])
p('회차 합격 기준안','h')
p('10장 각각에서 정답 crop의 분류가 기대값과 일치하고, 검색 ROI 내 YOLOX 차량 신호 검출 박스 IoU가 정답 박스 대비 0.5 이상이며, 검출 crop의 상태·색상·화살표·식별자가 기대값과 일치해야 합니다. 무효 ROI는 UNKNOWN이어야 합니다. 모든 항목을 충족한 회차 5개가 필요합니다.')
p('입력 선정과 설정','h')
p('기존 AIHub Validation 인덱스에서 주·야간/신호 5종 각 최소 rank 1장을 선택했습니다. 성공 여부로 골라내지 않았습니다. 사진과 정답, 검색 ROI는 추론 전에 체크섬으로 고정했습니다. 재사용 자료로서 독립 정확도 평가 표본은 아니며, 입회 전 원본 확대 사진과 라벨 검수가 필요합니다.')
p('보충 입력은 별도 고정 절차로 선정했습니다. 폭 64px·높이 20px 이상과 영상 밝기/채도에 따른 점등 관측 조건을 적용하고 기존 rank 순서로 선택했습니다. 점등 조건은 추론 전에 어두운 후보를 확인한 뒤 고정했으며, 결과 확인 후 입력을 교체하지 않았습니다. 최초 세트의 실패 기록을 대체하지 않습니다.')
p('검출은 416×416 BGR, 0~255, cubic letterbox/padding 114, 점수 >0.3, NMS IoU 0.65를 사용합니다. 분류는 RGB/PIL bicubic 70×20, CHW/255, 신뢰도 0.8·점수 차이 0.2입니다. 검출 후 가장 높은 점수의 차량 신호 박스를 선택합니다. 정답 IoU로 가장 유리한 박스를 고르지 않습니다.')
p('CPU ONNX 기준 시험이며 native CUDA/TensorRT 후처리·지도 연관·ROS 동기와의 동등성 검증은 아닙니다. 무효 ROI 검사는 입력 방어 기능이며, 학습된 거부 클래스 전체 성능이나 보행자 검출 성능을 입증하지 않습니다. 현재 고정 SILS 신호 인식 경로는 YOLOX ONNX Runtime CPU와 MobileNetV2 TensorRT GPU이며, 이 사진 평가에서는 두 모델 모두 CPU로 실행합니다.')

page('공개 복제와 인지 실행환경 준비')
p('새 Ubuntu 22.04 amd64 평가 PC 기준. Git, Python 3.10 및 venv가 필요합니다. 아래 명령은 키트 폴더에서 실행합니다. EVAL_ROOT는 아직 사용하지 않은 새 평가 경로입니다.')
code('export EVAL_ROOT="$HOME/witness-evaluation-new"\nmkdir -p "$EVAL_ROOT"\n/usr/bin/python3 -m venv "$EVAL_ROOT/venv"\nenv -u PYTHONPATH "$EVAL_ROOT/venv/bin/python" -m pip install \\\n  -r requirements.txt\n/usr/bin/python3 evaluate.py clone \\\n  --destination "$EVAL_ROOT/repos"')
p('clone은 로그인 자격 증명 없이 공개 HTTPS 저장소를 복제하고 고정 커밋으로 전환합니다. 기존 폴더를 덮어쓰지 않습니다. clone-evidence.json과 커밋 확인 결과를 증거로 보관합니다. 브랜치 최신값만으로 평가 버전을 대체하지 않습니다.')
code('export PKG="$EVAL_ROOT/repos/universe/perception/"\nexport PKG="${PKG}autoware_korean_traffic_light_models"\nPYTHONPATH="$PKG" "$EVAL_ROOT/venv/bin/python" -m \\\n  autoware_korean_traffic_light_models.model_io download \\\n  --directory "$EVAL_ROOT/models"')
p('ONNX 4개를 공개 Release에서 받아 파일 크기와 SHA256을 확인합니다. 모델 공개 여부와 시험 사진의 이용 권한은 별개입니다. private-fixtures는 권한 있는 담당자가 평가자에게 제공하고 EVAL_ROOT 아래 둡니다. 공개 ZIP에는 사진 원본을 포함하지 않습니다.')
code('env -u PYTHONPATH "$EVAL_ROOT/venv/bin/python" evaluate.py perception \\\n  --repos "$EVAL_ROOT/repos" --models "$EVAL_ROOT/models" \\\n  --fixtures "$EVAL_ROOT/private-fixtures/fixtures.json" \\\n  --out "$EVAL_ROOT/perception-rehearsal-01"')
p('결과 폴더 이름은 매 시험마다 새로 지정합니다. 종료 코드 0은 전체 5회 통과, 1은 실패 또는 미완료입니다. summary.json에서 회차 수와 상태를 함께 확인합니다. 4회 통과 후 중단된 경우는 5회 통과가 아닙니다.')
p('환경 독립성을 위해 사진 추론 자식 프로세스는 상속된 PYTHONPATH를 제거하고 고정 인지 패키지만 불러옵니다. 실제 실행 Python, 패키지 버전, ONNX 해시를 보관합니다. CPU 결과를 GPU 처리 속도 결과로 기재하지 않습니다.')

page('SILS 신규 설치 준비')
p('새 설치는 고정 SILS 저장소의 docs/INTEGRATION_MANUAL.md 2~5절을 기준으로 수행합니다. 준비 완료된 장비를 사용하더라도 자산·소스·이미지·GPU 엔진의 동일성을 확인하고 새 세션을 만듭니다.')
p('호스트 조건: Ubuntu 22.04 amd64, UID 1000, NVIDIA GPU/드라이버 및 Container Toolkit, Docker/Buildx, Git, Python, PyYAML, vcstool, zstd, 보안 업데이트된 tarfile, 지도 처리를 위한 Lanelet2 바인딩. 호스트 실행 Python에는 carla==0.9.15가 필요합니다.')
code('export SILS_DOWNLOADS=/your/bulk-volume/sils-downloads\nexport SILS_INSTALL=/your/bulk-volume/sils-install\nexport SILS_SOURCE=/your/bulk-volume/sils-source\nexport SILS_LOG_PARENT=/your/independent-volume/sils-evaluation\ncd "$EVAL_ROOT/repos/sils"\npython3 tools/prepare.py fetch-carla --destination "$SILS_DOWNLOADS/carla"\npython3 tools/prepare.py fetch-models --destination "$SILS_DOWNLOADS/models"\npython3 tools/fetch_centerpoint.py --destination "$SILS_DOWNLOADS/centerpoint"\npython3 tools/private_assets.py --map ctrack --cache "$SILS_DOWNLOADS/private"\npython3 tools/install_assets.py --map ctrack \\\n  --downloads "$SILS_DOWNLOADS" --destination "$SILS_INSTALL"\npython3 tools/prepare.py sources --destination "$SILS_SOURCE"\npython3 tools/generate_movements.py --installation "$SILS_INSTALL"\npython3 tools/overlay_sources.py apply \\\n  --destination "$SILS_SOURCE" --installation "$SILS_INSTALL"\npython3 tools/overlay_sources.py verify --destination "$SILS_SOURCE"\npython3 tools/prepare.py build-sils --destination "$SILS_SOURCE"')
p('위 /your/…는 실제 경로로 교체합니다. 기본 independent 모드는 자산·로그의 서로 다른 파일시스템과 각각 150GiB·20GiB 여유를 요구합니다. 이번 보정판은 같은 파일시스템의 일반 호스트 Docker에서 명시적 shared 모드를 지원하며 합산 170GiB 여유 및 상태 감시를 적용합니다. 같은 디스크의 폴더를 다른 볼륨으로 가장하지 않습니다. 컴파일 공간과 Docker 저장 공간은 추가로 확보해야 합니다.')
code('python3 tools/check_models.py --models "$SILS_DOWNLOADS/models" \\\n+  --output "$SILS_INSTALL/models-check.json"')
p('C-Track 비공개 저장소 읽기 권한은 기존 자격 증명으로 제공하고 토큰을 명령이나 보고서에 적지 않습니다. CenterPoint 모델 및 PCD도 필요합니다. 판단·제어 컨테이너는 native SILS 버전이며 decision-ap를 평가 대상으로 바꾸지 않습니다.')
p('빌드 성공 후 이미지 이름·ID와 소스 버전을 보관합니다. 이번 신규 설치는 초기 이미지·캐시가 비어 있는 전용 rootless Docker에서 시작했으며, 수정 재시도 간 이번 작업이 생성한 중간 계층만 재사용했습니다. 빌드 이미지를 일반 호스트 Docker의 새 태그로 옮겨 실행하며 이미지 ID를 비교합니다. 기존 SILS 이미지를 빌드 환경으로 가져오지 않습니다.')
p('환경 보정 내용: 접근 불가한 AutonomouStuff 패키지 저장소 대신 공식 PACMOD 메시지 소스를 커밋 고정하여 빌드합니다. 이미지 정리 단계는 find -xdev로 이미지 파일시스템 안에서만 수행합니다. 공개 HTTPS 빌드에는 불필요한 SSH_AUTH_SOCK 전달을 해제합니다. 기존 제품용 소스·실행 컨테이너는 덮어쓰지 않습니다.')

page('GPU 엔진 및 새 SILS 세션')
p('고정 저장소 폴더에서 계속 실행합니다. 아래 엔진 출력과 세션 디렉터리는 기존에 존재하지 않아야 합니다. GPU·드라이버가 달라지면 GPU 엔진을 다시 생성·검증합니다.')
code('docker build \\\n  --build-arg BASE_IMAGE=katech-autoware-sils:adsw-perception-carla-cuda \\\n  -t katech-autoware-sils:perception-runtime docker/runtime\nexport SILS_ENGINE_PARENT=/your/bulk-volume/sils-engines\nmkdir -p "$SILS_ENGINE_PARENT" "$SILS_LOG_PARENT"\ndocker run --rm --gpus all --network none --user 1000:1000 \\\n  --cap-drop ALL --security-opt no-new-privileges \\\n  --mount "type=bind,src=$PWD,dst=/repo,readonly" \\\n  --mount "type=bind,src=$SILS_DOWNLOADS/models,dst=/models,readonly" \\\n  --mount "type=bind,src=$SILS_ENGINE_PARENT,dst=/output" \\\n  --entrypoint /usr/bin/python3 katech-autoware-sils:perception-runtime \\\n  /repo/tools/build_classifier_engines.py \\\n  --models /models --output /output/classifier')
p('trt_validation.json의 batch 1·6 결과가 모두 passed인지 확인합니다. 이는 엔진 수치 검증으로서 사진 정확도 시험은 아닙니다. 현재 코드가 요구하는 TensorRT 버전과 일치해야 합니다.')
code('export SILS_SESSION="$SILS_LOG_PARENT/witness-session-01"\npython3 tools/session.py init \\\n  --installation "$SILS_INSTALL" --map ctrack \\\n  --models "$SILS_DOWNLOADS/models" \\\n  --centerpoint "$SILS_DOWNLOADS/centerpoint" \\\n  --engines "$SILS_ENGINE_PARENT/classifier" \\\n  --bundle "$SILS_SESSION" --name witness-session-01 \\\n  --port 2490 --domain 223')
p('init은 새 전용 볼륨을 만들고 환경을 고정하지만 주행하지 않습니다. 같은 파일시스템을 사용하는 경우 위 init 명령 끝에 --storage-layout shared를 추가합니다. 기본 socket과 다른 일반 호스트 Docker를 쓰면 --docker-host 및 --parent-host에 같은 socket을 지정합니다. 기존 태그가 다르면 --perception, --decision, --control로 이번에 만든 정확한 이미지를 지정합니다.')
p('화면 입회를 할 경우 init에 --gui를 추가하고 로컬 X11 인증을 준비합니다. 카메라 신호 시험은 Epic 품질을 사용합니다. xhost +로 전체 권한을 열지 않습니다. GUI 화면은 CARLA 차량 이동과 RViz 경로·원본 영상 확인용이며 검출 박스가 자동 표시된다고 가정하지 않습니다.')

page('실행·중단·결과 보관')
p('키트 폴더로 돌아와 아래를 실행합니다. 사전점검만으로 기능 합격을 판정하지 않습니다. SILS 5회는 동일한 session.json으로 매번 새 실행 ID와 컨테이너 세션을 생성합니다.')
code('/usr/bin/python3 evaluate.py preflight \\\n  --repos "$EVAL_ROOT/repos" \\\n  --installation "$SILS_INSTALL" --runtime "$SILS_LOG_PARENT" \\\n  --output "$EVAL_ROOT/preflight.json"\n/usr/bin/python3 evaluate.py sils --repos "$EVAL_ROOT/repos" \\\n  --session "$SILS_SESSION/session.json" --sils-python /usr/bin/python3 \\\n  --out "$EVAL_ROOT/sils-rehearsal-01"')
p('SILS는 기동 후 약 90초에 goal을 요청하고 약 180초에 필수 토픽과 STOP을 점검한 후 제한 주행을 시작합니다. 각 회차의 감독 제한시간은 900초입니다. 5회 전체 소요시간은 초기 엔진 생성·자산 로딩에 따라 달라지며 준비/빌드 시간은 별도입니다.')
p('shared 모드에서는 위 preflight에도 --storage-layout shared를 지정합니다. 호스트 Python은 CARLA 및 지도 의존성을 설치한 가상환경의 Python으로 통일하고 --sils-python에도 그 절대경로를 줍니다. 최초 기동은 --check-route --check-only로 준비 상태를 확인한 뒤 5회 평가를 시작합니다. CenterPoint의 최초 GPU 엔진 준비는 사진 모델 검사와 별개입니다.')
code('# 다른 터미널에서 정상 종료 요청\n/usr/bin/python3 "$EVAL_ROOT/repos/sils/tools/session.py" shutdown \\\n  --session "$SILS_SESSION/session.json"')
p('오류·시간 초과·중단은 로그를 남깁니다. 종료 실패나 환경 오류가 있으면 후속 회차를 자동 진행하지 않습니다. active.json을 임의 삭제하거나 모든 Docker 컨테이너를 일괄 중지하지 마세요. 원인 보완 후 새로운 시험 묶음으로 5회를 다시 수행하며 기존 실패 기록을 보존합니다.')
table(['증거','내용 / 보관 방법'],[
 ['공개성·동일성','clone-evidence.json, targets.lock.json, 소스 커밋, 모델/사진 해시, 설치·이미지·엔진 정보'],
 ['회차 결과','summary.json/CSV, round-01~05의 console.txt 및 result.json'],
 ['SILS 원본','bounded-drive.json과 runtime_evidence가 가리키는 원본 run 폴더 전체'],
 ['화면 및 서명','회차별 기동·경로·이동·STOP 화면, 인지 결과 사진/표, 일시·담당자·입회자 서명']
],[110,395])
p('결과의 mode=rehearsal은 자동 사전시험을 뜻합니다. 입회자 입회 아래 동일 절차로 새 폴더에서 실행하고, 별도 서명 기록표로 공식 시험 여부를 확정합니다. 소프트웨어가 스스로 입회 사실이나 인증을 선언하지 않습니다.')

page('이번 사전시험 결과와 보완 사항')
p('2026-12-10 현재 실제 확인','h')
p('RTX 4080 / 드라이버 580.196.07 / Docker 29.2.0이 응답합니다. 공개 커밋 3개와 모델 4개를 확보했습니다. ONNX Runtime CPU에서 고정 사진 10장과 무효 ROI를 새 프로세스로 5회 시험했습니다. 매회 전체 검출·분류 조건 6/10, 정답 crop 분류 8/10이며 결과가 반복되었습니다. 모든 회차 FAIL, 종합 NOT_PASS입니다.')
table(['사진 ID','확인 결과','후속 조치'],[
 ['04 주간 녹색+좌회전','분류 UNKNOWN. 검출 IoU 약 0.993','작은 원본 신호와 라벨의 시각적 판독 가능성 검수'],
 ['07 야간 황색','상태는 황색, 검출 IoU 약 0.428','정답 박스 범위와 검출 경계 비교'],
 ['09 야간 녹색+좌회전','정답 crop은 녹색, 선택 박스 IoU 0','과노출·작은 ROI와 다중 후보 선택 확인'],
 ['10 야간 적색+좌회전','상태 일치, 검출 IoU 약 0.489','정답 박스와 검출 경계 비교']
],[105,210,190])
p('원본 사진과 확대 crop은 별도 private-fixtures/review.png 및 원본 JPG에 있습니다. 이 10장은 입회용 최종 승인 세트가 아닙니다. 육안 검수로 정답을 수정하거나 표본을 교체하면 근거와 새 버전을 남기고 전체 시험을 재수행합니다. 합격을 만들기 위한 임계값 완화나 실패 사진 삭제를 하지 않습니다.')
p('반복성은 정확성과 다릅니다','h')
p('같은 잘못된 출력이 5번 반복돼도 목표 기능 합격으로 처리하지 않았습니다. 6/10 또는 8/10은 이 작은 고정 세트에서의 일치 개수이며 모델의 일반화 정확도 60%/80%나 기존 95% 수치를 대체하는 지표가 아닙니다. CPU 외부 어댑터 결과를 native GPU의 오류 원인으로 바로 단정하지 않습니다.')
p('일반 크기 보충 세트도 NOT_PASS','h')
p('일반 크기·점등 조건을 사전에 고정한 별도 사진 10장도 5회 반복 수행했습니다. 매회 8개만 모든 조건을 통과했습니다. 야간 황색은 정답 crop 분류는 황색이나 선택 검출 IoU 0이며 최종 UNKNOWN입니다. 야간 적색+좌회전은 정답 crop 분류가 적색이고 이웃 검출이 선택되어 IoU 0입니다. 제공 라벨의 좌회전 점등 판독과 ROI 연결을 검수해야 하며 임의 교정하지 않았습니다.')
p('최초 4개 및 보충 2개 실패 사례의 실제 원본·확대·정답/검출 박스를 비공개 오류 검수 PDF로 제공합니다. 밝기 조건 추가 전의 어두운 후보 세트도 별도로 보존했고 추론하지 않았습니다. 승인된 입력 변경은 새 시험으로 기록해야 합니다.')
page('신규 빌드 및 SILS 사전시험 결과')
p(STATUS['sils_summary'])
for line in STATUS.get('sils_details',[]):p(line)
rounds=STATUS.get('sils_rounds',[])
rows=[]
for i in range(1,6):
    row=next((r for r in rounds if r['round']==i),None)
    if row:
        distance='%.3f' % row['distance_m'] if isinstance(row.get('distance_m'),(int,float)) else '-'
        speed='%.2f' % (row['max_speed_mps']*3.6) if isinstance(row.get('max_speed_mps'),(int,float)) else '-'
        rows.append([str(i),row['status'],distance,speed,str(row.get('collisions')),
                     '확인' if row.get('stop') and row.get('shutdown') else '미충족'])
    else:rows.append([str(i),'미실시','-','-','-','미실시'])
table(['회차','판정','이동(m)','최대(km/h)','충돌','정지·종료'],rows,[35,80,85,100,65,140])
p('빌드 중 발견한 환경 문제와 보완','h')
p('① 외부 AutonomouStuff 패키지 저장소의 HTTP 403: 공식 pacmod3_msgs 소스를 커밋 고정하여 포함했습니다. ② 불필요한 SSH agent 전달의 소켓 경로 길이 오류: 해당 공개 HTTPS 빌드에서 SSH_AUTH_SOCK을 제거했습니다. ③ 이미지 정리 중 /proc 접근 오류: find -xdev로 정리 범위를 이미지 파일시스템으로 한정했습니다. 각 실패 로그와 보정 커밋을 보존했습니다.')
p('동일 PC의 기존 이미지로 수행한 별도 5회 통과 기록은 참고 이력이며 신규 빌드 통과의 증거로 대체하지 않습니다. 전체 도로·교차로, 실보드 및 HIL 검증은 본 제한 주행 범위 밖입니다.')
p('판정 로직 및 사진 입력 구성의 방어 검사 15개를 통과했습니다. 기록 누락·NaN·충돌·정지 실패·5회 미충족과 사진 누락·중복 등을 검사한 도구 검증이며 SILS 기능 합격 실적으로 합산하지 않습니다.')

page('입회 기록표 및 보고서 반영 문안')
p('시험 일시: __________________  시험 장소/PC: __________________\n수행자: _____________________  입회자: ________________________\n입력/버전 승인 번호: __________  시험 결과 폴더: _________________')
table(['회차','SILS 기능','인지 기능','증거 파일/비고'],[[str(i),'미실시 / 합격 / 불합격','미실시 / 합격 / 불합격',''] for i in range(1,6)],[35,145,145,180])
p('최종 판정: SILS __________________ / 신호등 인지 __________________\n환경 문제로 중단한 회차 및 원인: __________________________________\n버전·사진·기준 변경 여부 및 근거: __________________________________\n수행자 서명: ___________________ 입회자 서명: _____________________')
p('6.1절에 넣을 시험 절차 제안','h')
p('① 평가 PC의 인터넷 연결과 모듈 실행환경을 확인한다. ② 공개 Git 저장소를 새 폴더에 복제하고 평가 대상 커밋 및 종속 소스·모델의 식별정보를 확인한다. ③ 모듈별 기능평가 시나리오의 입력과 기대 출력을 확정한다. ④ SILS는 시뮬레이터 및 인지·판단·제어의 기동, 경로 생성, 제한 자율주행, 정지·종료 기능을 확인한다. 신호등 인지 SW는 고정 사진의 신호등 검출, 신호 상태 분류 및 신호 출력 기능을 확인한다. ⑤ 각 모듈의 동일 시나리오를 5회 반복 수행하고 회차별 로그·출력·화면을 보관한다. ⑥ 공개 소스 확보와 5회 목표 기능 충족 여부를 확인하여 모듈별 판정 결과를 기록한다.')
p('보고서 작성 시 유의사항','h')
p('미실시 항목은 미실시로 남기고 사전 결과를 입회 완료 결과로 옮기지 않습니다. 기존 6쪽의 복제 성공 표기를 기능평가 합격으로 확대하지 않습니다. 전체 공개 SW 수량 4건은 다른 2개 모듈 평가와 중복 여부까지 확인한 뒤 별도 산정합니다. 평가 PC가 보고서의 ARM 보드와 다르면 실제 사용 PC와 시험 목적을 명시하고 담당자와 범위를 확정합니다.')
p('참고 근거: 사용자 제공 결과보고서 6~7쪽, 9쪽, 15쪽, 20쪽; 고정 SILS 저장소 docs/INTEGRATION_MANUAL.md 및 tools/session.py; 고정 인지 패키지 adapter_core.py, onnx_backend.py 및 manifest.json. 원본 PDF는 유지했습니다. SILS 보정은 별도 커밋으로 공개하고, 평가 자료는 그 커밋과 실제 실행 증거를 참조합니다.')

page('부록: 최초 GPU 엔진 준비와 재시도 기록')
p('CenterPoint 엔진 준비','h')
p('7쪽의 세션 init 이후, 8쪽의 기동 점검 전에 아래 명령을 실행합니다. 이 키트의 native-engine-preparation.txt는 일반 호스트 NVIDIA Docker에서만 사용합니다. 세션 JSON에 고정된 인지 이미지 ID, 해당 세션의 데이터 볼륨과 실제 모델 설정으로 upstream build_only 기능을 실행하며, 차량을 기동하거나 출발시키지 않습니다.')
code('export SILS_SESSION=/absolute/path/to/witness-session-01\nbash native-engine-preparation.txt > centerpoint-build.log 2>&1\nprintf "exit=%s\\n" "$?"')
p('종료 코드 0, TensorRT engine is built 로그, 두 engine 파일의 비어 있지 않은 크기와 SHA256을 확인합니다. 실패하면 centerpoint-build.log를 보존하고 후속 주행을 시작하지 않습니다. 엔진 파일을 다른 GPU용으로 임의 교체하지 말고 새 세션에서 다시 생성합니다.')
p('신규 설치 사전시험에서는 encoder/head 엔진을 생성한 뒤 별도 기동 점검을 수행했습니다. 엔진 생성은 검출 정확도나 실제 객체에 대한 성능 검증을 대신하지 않습니다. 주행 단계의 객체 토픽 수신 여부와도 구분합니다.')
p('빌드 재시도와 자원 제한','h')
p('빌드 중 HTTP 403, 긴 SSH 소켓 경로, 가상 파일시스템 정리 접근 오류를 보완했습니다. 장시간 실행 연결이 종료된 뒤에도 살아 있던 컴파일은 별도 감시했고, 결과를 임의로 성공 처리하지 않고 같은 작업에서 생성된 계층만 재사용하여 정상 종료를 다시 확인했습니다.')
p('rootless Docker에서 컨테이너별 CPU CFS 제한이 지원되지 않아 분류 GPU 검사 실행이 거부된 이력도 보존했습니다. 지원되지 않는 CPU 옵션만 제거하고 컨테이너 메모리 8 GiB와 전용 서비스의 기존 자원 설정을 유지한 재시도에서 검사했습니다. 일반 호스트 Docker의 CenterPoint 준비는 CPU 4개 상당·메모리 16 GiB 제한을 사용했습니다.')
p('평가 코드와 문서의 구분','h')
p('최종 검수에서 사진 10장의 주·야간 × 5개 상태 구성이 빠지거나 중복되면 실행을 거부하도록 입력 검사를 강화했습니다. 모델·사진·정답·추론·판정 임계값은 바꾸지 않고 5회씩 재시험한 결과는 original-input-final-04 / normal-input-final-04에 있습니다. 이전 결과와 평가 코드·문서 생성기 해시도 보존했습니다. SILS 실행기는 변경하지 않았습니다. 공식 입회는 승인된 입력으로 같은 절차를 새 결과 폴더에서 반복하여 별도 기록합니다.')

def footer(c,doc):
    c.setStrokeColor(colors.HexColor('#CBD5DF'));c.line(45,43,A4[0]-45,43)
    c.setFont('Korean',8);c.setFillColor(NAVY)
    c.drawString(45,30,'공개 SW 입회평가 준비본 | 2026-12-10 | 공식 입회 결과 아님')
    c.drawRightString(A4[0]-45,30,str(doc.page))

SimpleDocTemplate(str(ROOT/'evaluation_manual.pdf'),pagesize=A4,rightMargin=45,leftMargin=45,topMargin=42,bottomMargin=58,title='공개 SW 기능평가 시나리오 및 실행 매뉴얼',author='K-Autoware evaluation preparation').build(story,onFirstPage=footer,onLaterPages=footer)
(ROOT/'evaluation_manual.txt').write_text('\n'.join(line.rstrip() for line in '\n'.join(plain).splitlines())+'\n')
