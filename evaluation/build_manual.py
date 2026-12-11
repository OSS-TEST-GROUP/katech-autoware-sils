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

PER=json.loads((ROOT.parent/'validation/perception100-reproduction-20261211.json').read_text())
FINAL=PER['post_publication_reproduction']
lock=json.loads((ROOT/'targets.lock.json').read_text())

page('공개 SW 통합 기능평가\n시나리오 및 실행 매뉴얼')
p('K-Autoware CARLA SILS + 한국형 신호등 인지 100장','h')
p('통합본 v2 | 2026-12-11\n현재 평가 기준은 SILS S-01과 신호등 KTL-FUNC-100-v1입니다. 입력 선정·실행 조건은 별첨 A를 함께 적용합니다.')
table(['모듈','시나리오 / 판정','자체 리허설'],[
 ['CARLA SILS','기동 → 경로 생성 → 요청 상한 5km/h의 8m 제한 주행 → STOP → 정상 종료, 5회','신규 빌드 5/5회 통과'],
 ['신호등 인지','고정 100장, 회차별 90개 이상 및 무효 ROI 처리 성공, 5회 동일 출력','공개본 재복제 후 매회 100/100'],
 ['공식 입회','관찰자·환경·일시·서명 기록','미실시, 자체 리허설과 구분']
],[95,285,125])
p('읽는 순서','h')
table(['쪽','내용'],[['2','준비 조건과 대상 버전'],['3','공개 복제·평가 환경 준비'],['4~5','신호등 100장 시나리오와 실행'],['6~8','SILS 다운로드·빌드·세션·5회 실행'],['9','모듈별 실제 결과'],['10','오류 대응·기록·입회 서명'],['11','별첨 A: 입력 선정·실행 조건·과거 시험 이력']],[65,440])
p('기존 10장 신호등 시험은 과거 이력이며 현재 실행 절차가 아닙니다. 신호등은 perception100/run.py, SILS는 evaluate.py sils를 사용합니다. 원본 입회평가 결과보고서 PDF는 수정하지 않았습니다.')
p('같은 PC의 새 경로·새 다운로드·새 환경에서 재현한 결과입니다. Ubuntu만 설치한 다른 물리 PC에서의 실적은 아니며, SILS 호스트 준비 조건은 다음 쪽을 확인하세요.')

page('준비 조건과 평가 대상 버전')
table(['구분','신호등 100장','CARLA SILS'],[
 ['기본 환경','Ubuntu 22.04 amd64, Python 3.10, Git·venv, 인터넷','Ubuntu 22.04 amd64, 호스트 UID 1000'],
 ['추가 준비','설치 도구가 별도 가상환경·라이브러리·모델 준비','NVIDIA 드라이버·Container Toolkit, Docker/Buildx, PyYAML, NumPy, vcstool, zstd, Lanelet2 바인딩, CARLA 0.9.15 호스트 Python'],
 ['비공개 입력','고정 사진 100장 또는 대응 AIHub 원본 TAR','C-Track 지도·PCD·3D 자산 저장소 읽기 권한'],
 ['공간','평가 작업 공간 3GiB 이상 권장, 원본 데이터 별도','shared 실행 여유 170GiB, 다운로드·컴파일·Docker 빌드 공간 별도'],
 ['화면','사진 결과 파일 확인','GUI는 로컬 X11·xauth·xdpyinfo 필요']
],[75,205,225])
p('SILS 준비 범위','h')
p('SILS 절차는 위 호스트 의존성이 준비된 상태부터 다운로드·빌드·실행을 안내합니다. 빈 Ubuntu에서 드라이버·Docker·Python 바인딩까지 모두 자동 설치하는 도구가 아닙니다. 해당 설치와 GPU 접근을 먼저 완료해야 하며 이 사진 평가용 가상환경을 SILS 호스트 환경으로 그대로 간주하지 않습니다.')
p('고정 소스','h')
for name,title in [('sils','SILS 빌드·실행'),('autoware','인지 상위'),('universe','인지 하위 패키지')]:
    p(title+': '+lock[name]['commit'])
p('상위 보고서의 조회되지 않는 c54ccc… 인지 커밋 대신 위 상위 b371b2dd… 및 하위 b35f857d…를 함께 표시하는 정정 후보를 사용합니다. 공식 입회 전 보고서 버전 표기를 확정하세요. 원본 v0.1.0 태그를 이동하지 않았습니다.')
p('공개 모델은 models-korean-tl-20261030의 ONNX 4개이며, 사진 시험은 YOLOX-S scale_02 및 MobileNetV2 Candidate C의 batch 1 두 파일을 실행합니다. 소스·모델·입력 체크섬과 평가 키트 Git 커밋을 함께 보관합니다.')

page('공개 복제 및 평가 환경 준비')
p('아래 명령은 Ubuntu 22.04/Python 3.10 기준입니다. 최초 복제 폴더와 EVAL_ROOT는 새 경로로 정합니다. 여기서 만든 사진 평가 환경은 SILS 호스트 의존성을 대신 설치하지 않습니다.')
code('sudo apt update\nsudo apt install -y git python3 python3-venv\ngit clone --depth 1 --branch main \\\n  https://github.com/OSS-TEST-GROUP/katech-autoware-sils.git\ncd katech-autoware-sils\nexport KIT_ROOT="$PWD/evaluation"\nexport EVAL_ROOT="$HOME/katech-evaluation-work"\npython3 "$KIT_ROOT/perception100/run.py" setup \\\n  --work-dir "$EVAL_ROOT"')
p('setup은 별도 가상환경 설치, 고정 소스 복제, 공개 모델 4개 다운로드 및 크기·SHA256 검사를 수행합니다. 기존 Autoware 컨테이너를 사진 시험에 사용하지 않습니다. 소스는 EVAL_ROOT/repos, 모델은 EVAL_ROOT/models에 준비합니다.')
table(['기록','보관 내용'],[['setup.json','준비 완료, 고정 소스·의존성 정보'],['installed-packages.txt','실제 설치 패키지 버전'],['repos/clone-evidence.json','공개 저장소 복제 커밋·시각'],['KIT_ROOT/targets.lock.json','SILS·인지 평가 대상 고정 버전'],['perception100/inputs.lock.json','100장의 기대 상태·박스·검색영역·체크섬']],[205,300])
p('이후 절차는 동일 터미널의 환경 변수를 사용합니다. 새 터미널이라면 KIT_ROOT/EVAL_ROOT 및 필요한 SILS 경로를 다시 설정하세요. KIT_ROOT는 현재 공개 평가 도구 폴더, EVAL_ROOT/repos/sils는 고정된 제품 빌드·실행 소스입니다.')
p('C-Track 접근 권한과 사진 제공은 공개 코드 다운로드와 별도입니다. 토큰을 명령 인자나 보고서에 기록하지 않습니다. 지도·사진·TensorRT 엔진은 공개 Git에 올리지 않습니다.')

page('신호등 100장 기능평가 시나리오')
p('KTL-FUNC-100-v1 | 검출·상태 분류·반복 재현성','h')
p('사진당 지정한 차량 신호등 1개를 평가합니다. ID C001~C100의 고정 목록을 사용하며 YOLOX와 MobileNet을 별개 공개 SW 2건으로 중복 산정하지 않습니다.')
table(['기대 신호','주간','야간','합계'],[[s,10,10,20] for s in ['적색','황색','녹색','녹색+좌회전','적색+좌회전']]+[['합계',50,50,100]],[265,80,80,80])
p('개별 사진의 통과 조건','h')
p('① 지정 검색영역에서 최고 신뢰도의 차량 신호등 후보를 선택한다. ② 선택한 박스와 기준 박스의 IoU가 0.5 이상이어야 한다. ③ 선택 영역의 분류 상태·색상/화살표 요소·ID가 기대값과 일치해야 한다. ④ 정답 영역 직접 분류도 동일 기대값과 일치해야 한다. ②~④를 모두 충족하면 해당 사진을 통과로 기록한다.')
p('검출 score >0.3, NMS IoU 0.65, 분류 confidence ≥0.8 및 상위 두 점수 차이 ≥0.2. 알려진 상태를 기대하는 사진에서 UNKNOWN은 실패입니다. 별도 무효 ROI에는 기대 ID를 갖는 UNKNOWN 출력이 필요합니다.')
p('회차 및 종합 기준','h')
p('매회 100개 전부 수행, 90개 이상 통과 및 무효 ROI 처리 성공. 다섯 회차 모두 위 조건을 충족하고 같은 입력의 출력이 회차 간 일치해야 합니다. 누락·변경·중단된 실행을 통과로 기록하지 않습니다.')
p('입력과 기준을 바꾸면 새 시나리오 버전으로 구분해 다섯 회차를 다시 수행합니다. 입력 선정과 결과 해석 범위는 별첨 A를 적용합니다.')

page('신호등 사진 준비·실행·결과 확인')
p('A 또는 B 중 하나로 동일한 100장을 준비합니다. 공개 Git에는 원본 사진이 없습니다. A의 사진 폴더는 평가 담당자가 제공한 ZIP을 해제하여 준비합니다. /path/to/…는 실제 경로로 바꾸세요.')
code('# A: Provided fixed photo folder\npython3 "$KIT_ROOT/perception100/run.py" inputs \\\n  --work-dir "$EVAL_ROOT" \\\n  --fixtures-dir "/path/to/private-fixtures"\n\n# B: Matching AIHub Validation TAR archives\npython3 "$KIT_ROOT/perception100/run.py" inputs \\\n  --work-dir "$EVAL_ROOT" --data-root "/path/to/AIHub-dataset"')
p('B는 TAR를 재귀 검색하여 고정 위치·크기·SHA256이 일치하는 원본만 추출합니다. ZIP 안에 TAR가 있으면 ZIP을 먼저 해제합니다. TAR 버전이 달라 일치하지 않으면 A의 고정 묶음을 사용하세요. 임의의 다른 사진으로 자동 대체하지 않습니다.')
code('python3 "$KIT_ROOT/perception100/run.py" verify \\\n  --work-dir "$EVAL_ROOT"\npython3 "$KIT_ROOT/perception100/run.py" run \\\n  --work-dir "$EVAL_ROOT" \\\n  --output "$EVAL_ROOT/perception-results-01"\ncat "$EVAL_ROOT/perception-results-01/summary.json"')
p('매 회차 새 프로세스로 실행합니다. 결과 폴더가 있으면 덮어쓰지 않으므로 재시험은 새 이름을 사용합니다. Ctrl+C 중단은 완료/통과로 집계하지 않습니다.')
p('최종 status=PASS_CURATED_FUNCTIONAL_REHEARSAL, 다섯 회차 correct≥90 / total=100, passed=true, identical_to_first=true를 확인합니다. round-01~05/result.json에는 각 사진의 검출 박스·IoU·직접 분류·검출 후 분류·판정이 있습니다. 종료 코드 0은 통과, 0 이외는 실패 또는 환경/입력 오류입니다.')

page('SILS 다운로드 및 신규 빌드')
p('S-01은 CARLA와 native 인지·판단·제어의 기동, 경로 생성, 요청 상한 5km/h의 8m 제한 주행, STOP·정상 종료를 5회 반복하는 시나리오입니다. 호스트 준비 조건은 2쪽을 먼저 완료하세요.')
code('export SILS_PYTHON=/absolute/path/to/sils-host-venv/bin/python\nexport SILS_DOWNLOADS=/your/ssd/sils-downloads\nexport SILS_INSTALL=/your/ssd/sils-install\nexport SILS_SOURCE=/your/ssd/sils-source\nexport SILS_LOG_PARENT=/your/ssd/sils-evaluation\ncd "$EVAL_ROOT/repos/sils"\n"$SILS_PYTHON" tools/prepare.py fetch-carla \\\n  --destination "$SILS_DOWNLOADS/carla"\n"$SILS_PYTHON" tools/prepare.py fetch-models \\\n  --destination "$SILS_DOWNLOADS/models"\n"$SILS_PYTHON" tools/fetch_centerpoint.py \\\n  --destination "$SILS_DOWNLOADS/centerpoint"\n"$SILS_PYTHON" tools/private_assets.py --map ctrack \\\n  --cache "$SILS_DOWNLOADS/private"\n"$SILS_PYTHON" tools/install_assets.py --map ctrack \\\n  --downloads "$SILS_DOWNLOADS" --destination "$SILS_INSTALL"\n"$SILS_PYTHON" tools/prepare.py sources --destination "$SILS_SOURCE"\n"$SILS_PYTHON" tools/generate_movements.py --installation "$SILS_INSTALL"\n"$SILS_PYTHON" tools/overlay_sources.py apply \\\n  --destination "$SILS_SOURCE" --installation "$SILS_INSTALL"\n"$SILS_PYTHON" tools/overlay_sources.py verify --destination "$SILS_SOURCE"\n"$SILS_PYTHON" tools/prepare.py build-sils --destination "$SILS_SOURCE"')
p('SILS_PYTHON은 CARLA 0.9.15, PyYAML, NumPy, Lanelet2 등을 준비한 호스트 Python의 절대경로입니다. /your/…는 실제 저장 경로로 바꾸고 Docker 저장 공간도 확인하세요.')
p('일반 호스트 NVIDIA Docker를 사용합니다. 기존 이미지 재사용을 신규 빌드로 보고하지 않습니다. 완료 대상은 katech-autoware-sils의 adsw-perception-carla-cuda, adsw-decision-carla, adsw-control-carla 이미지이며 실제 이미지 ID도 기록합니다.')

page('SILS GPU 엔진과 새 세션')
p('고정 SILS 소스 폴더에서 계속합니다. 모델 기본 검사는 앞에서 준비한 사진 평가 가상환경으로 수행하고, GPU 엔진은 빌드한 실행 컨테이너에서 생성합니다.')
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

page('실제 결과: SILS와 신호등 100장')
p('SILS: 2026-12-10 신규 빌드의 제한 주행','h')
rows=[]
for r in STATUS['sils_rounds']:
    rows.append([r['round'],r['status'],'%.3f'%r['distance_m'],'%.2f'%(r['max_speed_mps']*3.6),r['collisions'],'확인' if r['stop'] and r['shutdown'] else '미충족'])
table(['회차','판정','거리(m)','최고(km/h)','충돌','정지·종료'],rows,[40,75,85,100,65,140])
p('신호등: 2026-12-11 공개본 재복제 후 실행','h')
table(['회차','기능 통과','목표 기준','출력 반복','판정'],[[r['round'],str(r['correct'])+'/100','90개 이상','동일' if r['identical_to_first'] else '불일치','통과' if r['passed'] else '실패'] for r in FINAL['rounds']],[40,125,110,120,110])
p('공개 평가 코드 aa841c3…를 다시 복제해 새 가상환경·새 모델 다운로드로 실행했습니다. AIHub TAR 추출과 제공 사진 복사 경로의 파일 내용도 일치했습니다. 이후 커밋은 이 결과를 기록한 문서 변경입니다.')
p('SILS와 사진 시험은 서로 다른 기능 범위입니다. 모두 같은 PC의 별도 환경에서 수행한 자체 리허설이며, 다른 물리 PC나 공식 입회에서 실행했다고 기재하지 않습니다. 이 통합 문서 작성 중 제품 코드를 변경하거나 새 주행시험을 추가한 것은 아닙니다.')
p('근거: validation/clean-build-20261210.json, validation/perception100-reproduction-20261211.json. 원본 회차 기록과 체크섬을 보관하고 실제 입회 시에는 새 결과 폴더를 사용합니다.')

page('오류 대응·증거·입회 기록표')
table(['상황','대응'],[['사진 입력/모델 해시 불일치','고정 버전 재확보. 검사를 끄거나 다른 사진으로 대체하지 않음'],['기존 결과/세션 폴더 존재','새 경로 사용. 기존 증거 덮어쓰기 금지'],['GPU·Docker·Lanelet2 등 준비 미완료','SILS 호스트 환경을 먼저 구성. 사진용 환경과 구분'],['SILS 기동·정지·종료 실패','정상 STOP/shutdown 요청 후 소유 세션 로그 확인'],['중단/입력·코드 변경','미완료로 기록하고 새 버전·새 폴더로 전체 재시험']],[185,320])
p('증거는 setup/clone/lock/manifest, 이미지·엔진 ID, summary와 각 round 결과, SILS bounded-drive 및 원본 runtime_evidence, 화면·일시·서명을 함께 보관합니다. 비공개 지도·사진·로그는 공개 Git에 포함하지 않습니다.')
p('시험 일시/장소: _____________________  평가 PC/OS: ______________\n수행자/입회자: ______________________  키트 Git 커밋: _____________\n입력·모델 버전/결과 폴더: _______________________________________')
table(['회차','SILS 판정','인지 통과 수/100','인지 판정'],[[i,'','',''] for i in range(1,6)],[40,155,155,155])
p('종합 판정: SILS ______________ / 신호등 인지 ______________\n중단·변경 사항: __________________________________________________\n수행자 서명: __________________  입회자 서명: ____________________')
p('보고서 6.1절 반영 문안','h')
p('공개 소스를 복제하고 고정 버전·입력을 확인한 뒤, SILS의 기동·경로 생성·8m 제한 주행·정지·종료와 신호등 인지의 고정 100장 검출·상태 분류 기능을 각각 5회 반복한다. 모듈별 지정 기준 충족과 반복 출력, 원본 로그를 확인하여 판정한다. 상세 입력 선정·실행 조건은 별첨 A를 적용하며 실제 입회 일시·환경·관찰자·서명을 별도로 기록한다.')

page('별첨 A. 시험 조건 및 과거 이력')
p('신호등 입력 선정','h')
p('AIHub 188 Validation에서 모델 출력으로 선별한 100장입니다. 후보 134건 중 실제 추론 126건(선정 100건/제외 26건), 중복 7건, 가시성 미달 1건입니다. 크기 순위와 기존 rank 순서로 각 조합의 통과 입력 10개를 선택한 뒤 고정하여 5회 반복했습니다. 모델·라벨·추론 임계값은 변경하지 않았습니다.')
p('고정 입력 기능·재현성 결과이며 전체 분포의 정확도나 독립 평가가 아닙니다. 시간상 인접 프레임 여부는 검사하지 않았고 동일 100장 반복을 독립 500장으로 보고하지 않습니다. 원본 라벨을 사용했으며 사람의 최종 라벨 검수 및 입회 서명은 별도입니다.')
p('신호등 실행 조건','h')
p('ONNX Runtime CPU 외부 사진 평가기입니다. 인지 컨테이너의 ROS·CUDA·TensorRT나 CARLA 주행을 이 사진 시험에서 검증하지 않았습니다. 정답 박스에서 가로·세로 3배 검색영역을 만들고 최고 신뢰도 후보를 선택하므로 전체 화면 자유 검출·모든 객체·실시간 지연 평가가 아닙니다. 상세 조건은 perception100/METHODS.md에 있습니다.')
p('SILS 실행 조건','h')
p('차량 위치추정은 NDT/EKF이고 신호 ROI 투영에는 시뮬레이터 GT 위치를 사용합니다. 현재 SILS 신호 추론 경로는 YOLOX ONNX Runtime CPU + MobileNetV2 TensorRT GPU입니다. S-01은 전체 교차로·장애물 회피·50km/h·S 코스·HIL·실차 검증을 포함하지 않습니다. GUI 사용은 새 init의 --gui와 로컬 X11 준비가 필요하며 기동 후 수동 출발 조작은 별도 운영 절차를 따릅니다.')
p('과거 10장 시험 이력','h')
p('2026-12-10 원래 10장은 매회 6/10, 보충 10장은 매회 8/10으로 각각 5회 NOT_PASS였습니다. 이번 100장 결과로 과거 판정을 바꾸지 않습니다. 과거 문서는 Git 커밋 7579257…의 evaluation/evaluation_manual.pdf/txt에 보존되어 있습니다. 현재 100장 시험에는 이 통합본과 perception100/run.py를 사용합니다.')
p('공식 입회 여부','h')
p('두 모듈의 기록은 자체 리허설입니다. Ubuntu만 설치된 다른 PC, 다른 GPU·ARM 보드·실차에서의 정상 작동을 이 기록으로 보장하지 않습니다. 대상 환경에서 실제 절차를 수행하고 관찰자가 결과와 조건을 확인하여 서명합니다.')

def footer(c,doc):
    c.setStrokeColor(colors.HexColor('#CBD5DF'));c.line(45,43,A4[0]-45,43)
    c.setFont('Korean',8);c.setFillColor(NAVY)
    c.drawString(45,30,'SILS + 신호등 100장 | 통합 평가 매뉴얼 v2 | 2026-12-11')
    c.drawRightString(A4[0]-45,30,str(doc.page))
SimpleDocTemplate(str(ROOT/'evaluation_manual.pdf'),pagesize=A4,rightMargin=45,leftMargin=45,topMargin=42,bottomMargin=58,title='SILS 및 한국형 신호등 100장 통합 평가 매뉴얼',author='OSS-TEST-GROUP').build(story,onFirstPage=footer,onLaterPages=footer)
(ROOT/'evaluation_manual.txt').write_text('\n'.join(line.rstrip() for line in '\n'.join(plain).splitlines())+'\n')
