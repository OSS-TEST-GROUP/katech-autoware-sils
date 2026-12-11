"""Optional PDF authoring utility; not required to execute the evaluation."""
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Preformatted
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

HERE=Path(__file__).resolve().parent
for name,file in [('KR','NanumBarunGothic.ttf'),('KRB','NanumBarunGothicBold.ttf')]:
    pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/nanum/'+file))
pdfmetrics.registerFont(TTFont('Mono','/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'))
navy=colors.HexColor('#193B50');teal=colors.HexColor('#167B86')
styles={
 'title':ParagraphStyle('title',fontName='KRB',fontSize=20,leading=28,textColor=navy,spaceAfter=14,wordWrap='CJK'),
 'heading':ParagraphStyle('heading',fontName='KRB',fontSize=12,leading=18,textColor=teal,spaceBefore=10,spaceAfter=8,wordWrap='CJK'),
 'body':ParagraphStyle('body',fontName='KR',fontSize=10,leading=15,spaceAfter=9,wordWrap='CJK'),
 'cell':ParagraphStyle('cell',fontName='KR',fontSize=9,leading=13,wordWrap='CJK'),
 'code':ParagraphStyle('code',fontName='Mono',fontSize=7.5,leading=11,backColor=colors.HexColor('#EDF3F6'),borderPadding=6,spaceBefore=4,spaceAfter=12)}
story=[]
def text(s,kind='body'):story.append(Paragraph(escape(s).replace('\n','<br/>'),styles[kind]))
def page(title):
    if story:story.append(PageBreak())
    text(title,'title')
def code(s):
    if any(pdfmetrics.stringWidth(line,'Mono',7.5)>490 for line in s.splitlines()):raise ValueError('Code too wide')
    story.append(Preformatted(s,styles['code']))
def table(headers,rows,widths):
    cells=[[Paragraph(escape(str(v)),styles['cell']) for v in row] for row in [headers]+rows]
    t=Table(cells,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#DFEBF0')),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#B8C9D2')),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]))
    story.append(t);story.append(Spacer(1,10))

page('한국형 신호등 인지 SW\n100장 기능시험 매뉴얼')
text('KTL-FUNC-100-v1 | 2026-12-11','heading')
text('고정 사진 100장에 대한 검출·상태 분류 기능과 동일 입력의 출력 반복 재현성을 확인합니다. 이 문서는 설치·실행 절차, 시나리오, 결과 확인 방법 및 별첨 A를 포함합니다.')
table(['기대 상태','주간','야간','합계'],[[s,10,10,20] for s in ['적색','황색','녹색','녹색+좌회전','적색+좌회전']]+[['합계',50,50,100]],[260,80,80,85])
text('회차별·종합 기준','heading')
text('매회 100개를 모두 처리하여 90개 이상이 개별 기준을 충족하고, 무효 관심영역은 UNKNOWN을 출력해야 합니다. 다섯 회차 모두 통과하고 동일 입력의 출력이 회차 간 일치해야 합니다.')
text('개별 사진 기준','heading')
text('지정 검색영역에서 최고 신뢰도의 차량 신호등 후보를 선택합니다. 검출 위치 IoU ≥ 0.5, 검출 영역의 상태·색상/화살표·ID 일치, 정답 영역 직접 분류의 상태·요소·ID 일치를 모두 요구합니다. 알려진 신호 상태 입력에서 UNKNOWN은 실패입니다.')
text('검출 score > 0.3 / NMS IoU 0.65 / 분류 confidence ≥ 0.8 / 상위 두 점수 차이 ≥ 0.2. 사진당 지정된 차량 신호등 1개를 평가합니다.')
text('입력 선정과 실행 조건은 마지막 페이지의 별첨 A를 함께 적용합니다. 이 사진 시험과 SILS 주행 시험은 별도 절차입니다.')

page('1. 새 PC의 실행환경 준비')
text('검증 환경: Ubuntu 22.04 x86-64, Python 3.10. 인터넷과 작업 공간 3 GiB 이상을 권장합니다. AIHub 전체 데이터 용량은 별도입니다. 사진 시험에 Docker·ROS·CARLA 추가 설치는 필요하지 않습니다.')
code('sudo apt update\nsudo apt install -y git python3 python3-venv\n\ngit clone --depth 1 --branch main \\\n  https://github.com/OSS-TEST-GROUP/katech-autoware-sils.git\ncd katech-autoware-sils/evaluation/perception100\n\nexport EVAL_WORK="$HOME/katech-perception100-run"\npython3 run.py setup --work-dir "$EVAL_WORK"')
text('setup 수행 내용','heading')
text('새 가상환경의 버전 고정 라이브러리 설치 → 공개 소스의 고정 커밋 복제 → 공개 모델 4개 다운로드 → 크기·체크섬 검사. 기존 Autoware 설치본을 요구하지 않습니다.')
table(['자료','내용'],[['setup.json','환경 준비 완료 및 고정 정보'],['installed-packages.txt','실제 설치 라이브러리 버전'],['repos/clone-evidence.json','공개 저장소 복제 커밋과 시각'],['models/','검증한 공개 ONNX 모델']],[190,315])
text('기존 폴더가 있으면 버전을 검사하며 임의로 교체하지 않습니다. 환경 준비 완료 메시지는 기능시험 합격을 뜻하지 않습니다. 부분 복제가 남아 준비에 실패한 경우 새 작업 폴더에서 다시 실행하세요.')

page('2. 동일한 시험 사진 준비')
text('공개 Git에는 사진 원본을 포함하지 않습니다. 아래 A 또는 B 중 하나로 inputs.lock.json에 고정된 동일한 100장을 준비합니다. 임의의 다른 100장으로 대체하지 않습니다.')
text('A. 담당자가 제공한 사진 폴더','heading')
text('100장 입력 ZIP을 받아 압축을 해제합니다. 기존 PRIVATE_v3 묶음의 private-fixtures 폴더도 호환됩니다. 아래 경로는 실제 사진 폴더로 바꾸세요.')
code('python3 run.py inputs --work-dir "$EVAL_WORK" \\\n  --fixtures-dir "/path/to/private-fixtures"')
text('B. 보유한 AIHub 원본에서 추출','heading')
text('이용 자격이 있는 AIHub 188 Validation 원천데이터 TAR를 준비합니다. ZIP 안에 TAR가 있다면 ZIP을 먼저 해제합니다. TAR 안의 JPG를 모두 풀 필요는 없습니다.')
code('python3 run.py inputs --work-dir "$EVAL_WORK" \\\n  --data-root "/path/to/AIHub-dataset"')
text('입력 폴더 아래 TAR를 재귀 검색하고 지정된 파일 위치·크기·SHA256으로 이미지를 확인합니다. 대응 TAR 버전이 다르면 중단되므로 담당자의 고정 입력 묶음을 사용하세요. 필요한 TAR 이름은 inputs.lock.json에 있습니다.')
text('준비 완료 확인','heading')
code('python3 run.py verify --work-dir "$EVAL_WORK"')
text('100개 이미지와 고정 소스를 확인합니다. 원본 사진은 수정하지 않습니다. 기대 라벨은 검수용 모음이나 원본 확대 화면으로 확인하고, 변경이 필요하면 새 입력 버전으로 별도 시험하세요.')

page('3. 다섯 회차 실행 및 판정')
code('python3 run.py run --work-dir "$EVAL_WORK" \\\n  --output "$EVAL_WORK/results-01"\n\ncat "$EVAL_WORK/results-01/summary.json"\ncat "$EVAL_WORK/results-01/summary.csv"')
text('회차마다 새 프로세스로 100장을 처리합니다. 기존 결과는 덮어쓰지 않으므로 재시험은 results-02처럼 새 폴더를 사용하세요. 중단하려면 Ctrl+C를 누릅니다. 중단된 실행은 완료로 집계하지 않습니다.')
table(['확인 항목','기대값'],[['최종 status','PASS_CURATED_FUNCTIONAL_REHEARSAL'],['회차 수','5'],['회차별 correct / total','90 이상 / 100'],['passed / identical_to_first','모두 true'],['무효 ROI','UNKNOWN, 기대 ID 유지']],[185,320])
text('자체 리허설 결과','heading')
text('고정 100장 시험과 별도 새 환경 재현에서 다섯 회차 모두 100/100을 통과하고 동일 출력을 확인했습니다. AIHub TAR 추출과 제공 사진 복사 방식의 100개 파일도 일치했습니다. 다른 물리 PC에서의 시험은 아직 수행하지 않았습니다.')
text('결과 파일','heading')
text('summary.json/CSV와 round-01~05의 result.json/console.txt를 보관합니다. 사진별 결과는 검출 박스, IoU, 직접 분류, 검출 후 분류, 통과 여부를 포함합니다. 함께 setup.json, 설치 버전 목록, clone-evidence.json, 입력 manifest 및 사용한 Git 커밋도 보관하세요.')
text('시험 실행 종료 코드 0은 통과, 0 이외는 실패 또는 환경·입력 오류입니다. 상세한 재현 실적은 저장소 validation/perception100-reproduction-20261211.json에 있습니다.')

page('4. 오류 대응 및 입회 기록')
table(['상황','조치'],[['Python 3.10 요구','Ubuntu 22.04의 Python 3.10으로 실행'],['venv 생성 실패','python3-venv 설치 확인'],['GitHub/PyPI 연결 실패','네트워크·프록시 확인 후 준비 재시도'],['사진/모델 체크섬 오류','동일 버전 파일을 다시 확보. 검사를 제거하지 않음'],['고정 manifest 불일치','inputs 명령으로 다시 준비. 라벨·박스 수동 수정 금지'],['결과 폴더가 존재함','새 --output 경로 사용'],['처리가 느림','PC별 차이 있음. 실시간 처리속도는 이 시험의 판정 항목이 아님']],[185,320])
text('입회 기록표','heading')
table(['항목','기입'],[[x,''] for x in ['시험일 / 수행자 / 입회자','PC 사양 / OS / Python','키트 Git 커밋 / 입력 manifest SHA256','1회 / 2회 / 3회 / 4회 / 5회 통과 수','UNKNOWN 처리 / 출력 반복 일치','종합 판정 / 비고','입회자 서명']],[265,240])
text('공개 기록은 자체 리허설입니다. 실제 입회자가 사진 라벨과 적용 조건을 확인하고 시험 일시·환경·결과·서명을 별도로 기록합니다.')

page('별첨 A. 입력 선정·실행 조건')
text('이 별첨은 본문 시나리오와 함께 제공하는 시험 조건 기록입니다.','heading')
text('입력은 AIHub 188 Validation에서 모델 출력으로 선별한 기능시험용 100장입니다. 후보 기록 134건 중 실제 추론 126건(선정 100건, 제외 26건), 중복 7건, 영상 가시성 미달 1건입니다. 크기 순위와 고정 rank 순서로 각 조합의 통과 입력 10개를 선정했고, 그 후 입력을 고정하여 반복시험했습니다. 모델·라벨·추론 임계값은 변경하지 않았습니다.')
text('따라서 전체 데이터 분포의 정확도나 독립 평가가 아니라 고정 입력의 기능·반복 재현성 결과입니다. 시간상 인접 프레임 여부는 검사하지 않았고, 동일 100장의 5회 반복을 독립 500장으로 보고하지 않습니다. 원본 데이터 라벨을 사용했으며 사람의 최종 라벨 검수와 입회 서명은 별도입니다.')
text('실행은 공개 Git에서 별도 복제한 소스와 공개 ONNX 모델을 사용한 ONNX Runtime CPU 외부 사진 평가기입니다. 인지 컨테이너의 ROS·CUDA·TensorRT 또는 CARLA 주행을 이번 사진 시험에서 검증한 것은 아닙니다. 새 설치 검증도 동일 PC의 별도 폴더·가상환경에서 수행했습니다.')
text('YOLOX-S scale_02 batch 1(416×416), MobileNetV2 Candidate C batch 1(70×20)을 사용합니다. 정답 박스에서 가로·세로 3배 검색영역을 만들고 최고 신뢰도 차량 신호등 후보를 선택합니다. 전체 화면 자유 검출·모든 객체·실시간 지연은 시험 범위에 포함하지 않습니다.')
text('인지 상위 소스 b371b2dd… / 하위 소스 b35f857d…를 고정합니다. 전체 커밋은 targets.lock.json, 입력은 inputs.lock.json, 모델 체크섬은 회차별 result.json을 확인하세요. 공개 Git에는 사진 원본이 없으며 권한 있는 담당자 제공 또는 대응 AIHub TAR 추출로 준비합니다.')
text('이전 10장 시험의 6/10 및 8/10 결과는 보존합니다. 이번 결과로 이전 실패를 소급하여 합격 처리하지 않습니다. 상세 조건은 같은 폴더의 METHODS.md에 있습니다.')

def footer(c,doc):
    c.setFont('KR',8);c.setFillColor(navy)
    c.drawString(45,25,'KTL-FUNC-100-v1 | 2026-12-11')
    c.drawRightString(A4[0]-45,25,str(doc.page))
SimpleDocTemplate(str(HERE/'manual.pdf'),pagesize=A4,leftMargin=45,rightMargin=45,topMargin=40,bottomMargin=45,
                  title='한국형 신호등 인지 SW 100장 기능시험 매뉴얼',author='OSS-TEST-GROUP').build(story,onFirstPage=footer,onLaterPages=footer)
