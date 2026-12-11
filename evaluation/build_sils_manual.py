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

lock=json.loads((ROOT/'targets.lock.json').read_text())

page('CARLA 기반 K-Autoware SILS\n기능평가 시나리오 및 실행 매뉴얼')
p('독립 문서 | S-01 | 2026-12-11','h')
p('CARLA 0.9.15와 native K-Autoware 인지·판단·제어의 연동, 위치추정·경로 생성, 제한 자율주행, 정지 및 정상 종료를 평가합니다. 이 문서는 SILS 시험만 다룹니다.')
table(['항목','내용'],[['입력','고정 C-Track 지도·PCD·차량 프로필과 시험 경로'],['1회 시험','새 기동 → STOP·위치추정 확인 → 새 경로 → 8m 제한 주행 → STOP → 종료'],['요청 속도 상한','5km/h'],['반복 횟수','동일 시나리오 5회, 매 회차 새 실행 ID'],['자체 리허설','신규 빌드의 5/5회 통과, 충돌 0'],['공식 입회','미실시. 실제 관찰자·환경·일시·서명 별도']],[140,365])
p('회차 판정 기준','h')
p('startup_passed, shutdown_passed, explicit_bounded_trial.passed가 모두 true이고 충돌이 0이어야 합니다. bounded-drive.json의 engaged, distance_completed, stop_confirmed, passed가 true이고 실제 이동 거리≥8m여야 합니다. 5회 모두 기준을 충족해야 종합 PASS입니다.')
p('물리 속도 감시 한계 2.2m/s는 5km/h 요청값의 속도 추종 정확도를 인증하는 기준이 아닙니다. 로그 누락·이전 결과 재사용·비정상 종료·시간 초과는 합격으로 처리하지 않습니다.')
p('문서 구성','h')
p('2쪽 준비 조건·버전 → 3쪽 공개 소스·검사 환경 → 4쪽 자산·빌드 → 5쪽 엔진·세션 → 6쪽 5회 실행 → 7쪽 실제 결과·범위 → 8쪽 오류 대응·입회 기록표.')
p('같은 PC의 별도 설치에서 검증했습니다. Ubuntu만 설치된 다른 PC에서의 실행 실적은 아니며, 다음 쪽의 호스트 준비 조건이 전제됩니다.')

page('SILS 준비 조건 및 고정 버전')
table(['구분','필요 조건'],[['운영체제·계정','Ubuntu 22.04 amd64, 호스트 사용자 UID 1000'],['GPU·컨테이너','NVIDIA GPU·드라이버·Container Toolkit, 일반 호스트 Docker 및 Buildx'],['호스트 도구','Python 3, Git, PyYAML, NumPy, vcstool, zstd, 보안 업데이트된 tarfile'],['지도·통신 바인딩','Native Lanelet2 Python 바인딩, carla==0.9.15 호스트 Python'],['자산 권한','비공개 katech-C-Track-Carla-map 저장소 읽기 권한'],['저장 공간','shared 실행 여유 170GiB. 다운로드·컴파일·Docker 빌드 공간 별도'],['선택적 화면','로컬 X11, xauth·xdpyinfo; headless 시험은 창 없이 수행']],[140,365])
p('Ubuntu 초기 상태의 준비 범위','h')
p('이 절차는 위 호스트 의존성을 먼저 설치하고 GPU·Docker 접근을 확인한 뒤 수행합니다. 드라이버·Docker·Python 바인딩을 모두 자동 설치하는 도구가 아닙니다. EVAL_ROOT/venv는 모델 기본 검사 환경이며, 별도로 준비한 SILS_PYTHON의 CARLA·지도 바인딩을 대신하지 않습니다.')
p('제품 기준 커밋: '+lock['sils']['commit'])
p('공개 저장소: '+lock['sils']['url'])
p('CARLA 공식 0.9.15, 공개 모델 Release models-korean-tl-20261030, 고정 CenterPoint 모델과 비공개 C-Track 자산을 사용합니다. targets.lock.json, 모델·자산 체크섬과 실제 이미지 ID를 보관합니다. 원본 v0.1.0 태그를 이동하지 않았습니다.')
p('이번 확인 환경은 RTX 4080입니다. 다른 GPU에서는 TensorRT 엔진을 해당 장비에서 생성하고 검증합니다. 소스가 위치한 SSD와 Docker 저장소는 다를 수 있으므로 두 저장 공간을 모두 확인하세요.')

page('공개 복제 및 기본 검사 환경')
p('호스트 준비를 마친 Ubuntu 22.04 기준으로 저장소와 평가 작업 경로를 새로 준비합니다. 실행 명령은 동일 터미널의 환경 변수를 사용합니다.')
code('git clone --depth 1 --branch main \\\n  https://github.com/OSS-TEST-GROUP/katech-autoware-sils.git\ncd katech-autoware-sils\nexport KIT_ROOT="$PWD/evaluation"\nexport EVAL_ROOT="$HOME/katech-sils-evaluation"\nmkdir -p "$EVAL_ROOT"\npython3 -m venv "$EVAL_ROOT/venv"\n"$EVAL_ROOT/venv/bin/python" -m pip install \\\n  -r "$KIT_ROOT/requirements.txt"\npython3 "$KIT_ROOT/evaluate.py" clone \\\n  --destination "$EVAL_ROOT/repos"')
p('복제 도구는 targets.lock.json의 공개 저장소 커밋을 확인하고 clone-evidence.json을 기록합니다. 이 공용 복제기는 고정된 인지 저장소도 함께 받지만 별도의 사진 시험을 수행하지 않습니다. SILS 빌드에 사용할 제품 소스는 EVAL_ROOT/repos/sils입니다.')
p('검사용 가상환경은 공개 ONNX 모델의 기본 검사를 위한 것입니다. 호스트 실행에는 CARLA와 Lanelet2 등을 갖춘 별도 Python을 SILS_PYTHON으로 지정합니다. 위 pip 설치는 그 바인딩이나 GPU 드라이버를 설치하지 않습니다.')
table(['변수','사용 위치'],[['KIT_ROOT','현재 공개 평가 도구 폴더'],['EVAL_ROOT','새 복제본·검사용 venv·결과 폴더'],['SILS_PYTHON','CARLA 0.9.15·지도 의존성이 준비된 호스트 Python'],['SILS_DOWNLOADS / INSTALL','다운로드 및 설치 자산'],['SILS_SOURCE','소스 컨테이너 빌드 작업 공간'],['SILS_LOG_PARENT / SESSION','실행 로그 및 새 세션']],[205,300])
p('비공개 자산 권한은 기존 GitHub 자격 증명으로 제공하고 토큰을 명령 인자나 문서에 기록하지 않습니다. 공개 복제만으로 비공개 C-Track을 받을 수 있는 것은 아닙니다.')
page('SILS 다운로드 및 신규 빌드')
p('S-01은 CARLA와 native 인지·판단·제어의 기동, 경로 생성, 요청 상한 5km/h의 8m 제한 주행, STOP·정상 종료를 5회 반복하는 시나리오입니다. 호스트 준비 조건은 2쪽을 먼저 완료하세요.')
code('export SILS_PYTHON=/absolute/path/to/sils-host-venv/bin/python\nexport SILS_DOWNLOADS=/your/ssd/sils-downloads\nexport SILS_INSTALL=/your/ssd/sils-install\nexport SILS_SOURCE=/your/ssd/sils-source\nexport SILS_LOG_PARENT=/your/ssd/sils-evaluation\ncd "$EVAL_ROOT/repos/sils"\n"$SILS_PYTHON" tools/prepare.py fetch-carla \\\n  --destination "$SILS_DOWNLOADS/carla"\n"$SILS_PYTHON" tools/prepare.py fetch-models \\\n  --destination "$SILS_DOWNLOADS/models"\n"$SILS_PYTHON" tools/fetch_centerpoint.py \\\n  --destination "$SILS_DOWNLOADS/centerpoint"\n"$SILS_PYTHON" tools/private_assets.py --map ctrack \\\n  --cache "$SILS_DOWNLOADS/private"\n"$SILS_PYTHON" tools/install_assets.py --map ctrack \\\n  --downloads "$SILS_DOWNLOADS" --destination "$SILS_INSTALL"\n"$SILS_PYTHON" tools/prepare.py sources --destination "$SILS_SOURCE"\n"$SILS_PYTHON" tools/generate_movements.py --installation "$SILS_INSTALL"\n"$SILS_PYTHON" tools/overlay_sources.py apply \\\n  --destination "$SILS_SOURCE" --installation "$SILS_INSTALL"\n"$SILS_PYTHON" tools/overlay_sources.py verify --destination "$SILS_SOURCE"\n"$SILS_PYTHON" tools/prepare.py build-sils --destination "$SILS_SOURCE"')
p('SILS_PYTHON은 CARLA 0.9.15, PyYAML, NumPy, Lanelet2 등을 준비한 호스트 Python의 절대경로입니다. /your/…는 실제 저장 경로로 바꾸고 Docker 저장 공간도 확인하세요.')
p('일반 호스트 NVIDIA Docker를 사용합니다. 기존 이미지 재사용을 신규 빌드로 보고하지 않습니다. 완료 대상은 katech-autoware-sils의 adsw-perception-carla-cuda, adsw-decision-carla, adsw-control-carla 이미지이며 실제 이미지 ID도 기록합니다.')

page('SILS GPU 엔진과 새 세션')
p('고정 SILS 소스 폴더에서 계속합니다. 모델 기본 검사는 앞에서 준비한 모델 검사 가상환경으로 수행하고, GPU 엔진은 빌드한 실행 컨테이너에서 생성합니다.')
code('"$EVAL_ROOT/venv/bin/python" tools/check_models.py \\\n  --models "$SILS_DOWNLOADS/models" \\\n  --output "$SILS_INSTALL/models-check.json"\ndocker build \\\n  --build-arg BASE_IMAGE=katech-autoware-sils:adsw-perception-carla-cuda \\\n  -t katech-autoware-sils:perception-runtime docker/runtime\nexport SILS_ENGINE_PARENT=/your/ssd/sils-engines\nmkdir -p "$SILS_ENGINE_PARENT" "$SILS_LOG_PARENT"\ndocker run --rm --gpus all --network none --user 1000:1000 \\\n  --cap-drop ALL --security-opt no-new-privileges \\\n  --mount "type=bind,src=$PWD,dst=/repo,readonly" \\\n  --mount "type=bind,src=$SILS_DOWNLOADS/models,dst=/models,readonly" \\\n  --mount "type=bind,src=$SILS_ENGINE_PARENT,dst=/output" \\\n  --entrypoint /usr/bin/python3 katech-autoware-sils:perception-runtime \\\n  /repo/tools/build_classifier_engines.py \\\n  --models /models --output /output/classifier\nexport SILS_SESSION="$SILS_LOG_PARENT/witness-session-01"\n"$SILS_PYTHON" tools/session.py init \\\n  --installation "$SILS_INSTALL" --map ctrack \\\n  --models "$SILS_DOWNLOADS/models" \\\n  --centerpoint "$SILS_DOWNLOADS/centerpoint" \\\n  --engines "$SILS_ENGINE_PARENT/classifier" \\\n  --bundle "$SILS_SESSION" --name witness-session-01 \\\n  --port 2490 --domain 223 --storage-layout shared')
p('예시는 자산과 로그가 같은 파일시스템인 shared 모드입니다. 실행 시 합산 170GiB 여유를 요구하며 빌드 공간은 별도입니다. 서로 다른 파일시스템이면 init과 preflight 모두 independent로 바꾸고 자산 150GiB·로그 20GiB 여유를 확보합니다.')
p('classifier/trt_validation.json의 batch 1·6 결과가 모두 passed여야 합니다. 같은 GPU에서 엔진을 생성하고, GPU·드라이버 변경 시 다시 검증합니다. 엔진 출력과 세션 bundle은 기존에 없어야 합니다. init은 준비만 수행하며 출발하지 않습니다.')

page('SILS 최초 준비·5회 실행·종료')
p('일반 호스트 Docker의 기본 socket /var/run/docker.sock을 사용합니다. CenterPoint 엔진은 세션 생성 후 최초 기동 전에 준비합니다. 다른 socket/중첩 Docker에는 아래 보조 명령을 그대로 적용하지 마세요.')
code('export SILS_SESSION\nbash "$KIT_ROOT/native-engine-preparation.txt" \\\n  > "$EVAL_ROOT/centerpoint-build.log" 2>&1\nprintf "engine exit=%s\\n" "$?"')
p('종료 코드 0과 두 엔진의 크기·해시 및 생성 완료 로그를 확인한 후에만 진행합니다. 실패하면 로그를 보존하고 후속 기동을 중단합니다.')
code('"$SILS_PYTHON" "$EVAL_ROOT/repos/sils/tools/session.py" run \\\n  --session "$SILS_SESSION/session.json" \\\n  --check-route --check-only --seconds 500\n"$SILS_PYTHON" "$KIT_ROOT/evaluate.py" preflight \\\n  --repos "$EVAL_ROOT/repos" \\\n  --installation "$SILS_INSTALL" --runtime "$SILS_LOG_PARENT" \\\n  --storage-layout shared --output "$EVAL_ROOT/preflight.json"\n"$SILS_PYTHON" "$KIT_ROOT/evaluate.py" sils \\\n  --repos "$EVAL_ROOT/repos" --session "$SILS_SESSION/session.json" \\\n  --sils-python "$SILS_PYTHON" --out "$EVAL_ROOT/sils-results-01"\n\n# Normal stop from another terminal\n"$SILS_PYTHON" "$EVAL_ROOT/repos/sils/tools/session.py" shutdown \\\n  --session "$SILS_SESSION/session.json"')
p('회차 통과: startup_passed/shutdown_passed/explicit_bounded_trial.passed=true, 충돌 0. bounded-drive.json의 engaged/distance_completed/stop_confirmed/passed=true, 실제 거리≥8m. 물리 속도 감시 한계 2.2m/s는 요청 5km/h의 속도 추종 정확도 기준과 다릅니다.')
p('최종 summary.json의 status=PASS와 다섯 회차를 확인합니다. 각 회차는 새 실행 ID와 원본 로그를 생성합니다. 종료 실패나 시간 초과는 후속 회차를 중단합니다. active.json을 임의 삭제하거나 모든 컨테이너를 일괄 종료하지 않습니다.')


page('SILS 실제 결과 및 적용 범위')
p('2026-12-10 신규 다운로드·빌드의 자체 리허설','h')
rows=[]
for r in STATUS['sils_rounds']:
    rows.append([r['round'],r['status'],'%.3f'%r['distance_m'],'%.2f'%(r['max_speed_mps']*3.6),r['collisions'],'확인' if r['stop'] and r['shutdown'] else '미충족'])
table(['회차','판정','거리(m)','최고(km/h)','충돌','정지·종료'],rows,[40,75,85,100,65,140])
p('빈 전용 Docker 빌드 환경에서 소스와 자산을 새로 받아 구성한 후 일반 호스트 NVIDIA Docker의 새 세션에서 실행했습니다. 수정 재시도 사이에 이번 작업에서 생성한 중간 계층은 재사용했습니다. 같은 PC의 별도 환경에서 수행한 결과이며 다른 물리 PC 시험은 아닙니다.')
p('차량 위치추정은 NDT/EKF입니다. 신호 ROI 투영에는 시뮬레이터 GT 위치를 사용하며, 현재 신호 추론 경로는 YOLOX ONNX Runtime CPU + MobileNetV2 TensorRT GPU입니다.')
p('S-01의 범위','h')
p('전체 도로·교차로·좌우회전·장애물 회피·50km/h·S 코스·HIL·실차 검증은 포함하지 않습니다. 기존 S 코스 연석 간섭·경사로 속도 추종 문제가 해결됐다는 의미가 아닙니다. 차량 이동·정지·정상 종료와 지정 조건의 제한 주행을 판정합니다.')
p('선택적 화면 표시','h')
p('GUI 입회를 원하면 새 init 명령에 --gui를 추가하고 로컬 X11 환경을 준비합니다. CARLA·RViz 창이 표시되며 수동 초기 위치/목표·출발 조작은 docs/INTEGRATION_MANUAL.md의 GUI 절차를 따릅니다. 기본 S-01 반복시험은 headless 기준입니다.')
p('근거: validation/clean-build-20261210.json 및 evaluation/rehearsal-status.json의 sils_rounds. 문서 분리 과정에서 제품 코드 변경이나 새 주행시험은 수행하지 않았습니다. 공식 입회에서는 새 결과 폴더와 실제 관찰자 기록을 남깁니다.')

page('오류 대응 및 SILS 입회 기록표')
table(['상황','대응'],[['GPU·Docker·Lanelet2 준비 미완료','호스트 준비를 먼저 완료하고 새 점검 수행'],['자산·엔진 체크섬 불일치','고정 버전 또는 대상 GPU 엔진 재확보. 검사 우회 금지'],['기존 결과·세션 폴더 존재','새 경로 사용, 원본 증거 보존'],['기동·정지·종료 실패','정상 shutdown 요청 후 소유 세션 로그 확인'],['시간 초과·중단','미완료로 기록, 원인 보완 후 새 폴더에서 전체 재시험']],[185,320])
p('보관 자료: clone-evidence.json, targets.lock.json, 모델·자산·엔진 해시, 이미지 ID, session.json, summary와 각 round의 result/console/bounded-drive, runtime_evidence의 원본 실행 폴더, 화면과 서명. 지도·원본 로그는 비공개로 보관합니다.')
p('시험일/장소: ___________________  PC/OS: ____________________\n수행자/입회자: __________________  평가 키트 Git 커밋: __________\n세션/결과 경로: ______________________________________________')
table(['회차','실제 거리','충돌','정지·종료','판정'],[[i,'','','',''] for i in range(1,6)],[40,115,90,140,120])
p('종합 판정: __________________  중단/변경 사항: _________________\n수행자 서명: __________________  입회자 서명: __________________')
p('보고서 반영 문안','h')
p('공개 소스와 고정 자산·모델·이미지 정보를 확인한 후 CARLA와 K-Autoware의 기동·경로 생성·8m 제한 주행·정지·종료를 5회 반복한다. 회차별 기능 기준 충족, 충돌 및 정상 종료 여부를 원본 로그로 확인하고 실제 입회 일시·환경·관찰자·서명을 기록한다.')

def footer(c,doc):
    c.setFont('Korean',8);c.setFillColor(NAVY)
    c.drawString(45,30,'CARLA SILS 평가 | S-01 | 2026-12-11')
    c.drawRightString(A4[0]-45,30,str(doc.page))
SimpleDocTemplate(str(ROOT/'sils_evaluation_manual.pdf'),pagesize=A4,rightMargin=45,leftMargin=45,topMargin=42,bottomMargin=58,title='CARLA SILS 기능평가 시나리오 및 실행 매뉴얼',author='OSS-TEST-GROUP').build(story,onFirstPage=footer,onLaterPages=footer)
(ROOT/'sils_evaluation_manual.txt').write_text('\n'.join(line.rstrip() for line in '\n'.join(plain).splitlines())+'\n')
