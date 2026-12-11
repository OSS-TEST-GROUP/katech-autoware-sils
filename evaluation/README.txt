공개 SW 모듈별 기능평가 키트 / 2026-12-11

평가 문서는 서로 독립된 PDF 2개입니다.

1. CARLA SILS 평가
문서: sils_evaluation_manual.pdf (8쪽)
텍스트: sils_evaluation_manual.txt
시나리오: S-01, 요청 상한 5km/h의 8m 제한 주행·STOP·정상 종료를 5회.
실행: 호스트 및 자산·빌드·엔진·세션 준비 후 evaluate.py preflight / sils.
문서 2쪽 호스트 조건, 3쪽 공개 복제, 4~6쪽 빌드·실행을 차례로 수행합니다.
7쪽 자체 결과, 8쪽 입회 기록표가 있습니다.
사진 100장 시험을 먼저 실행할 필요가 없습니다.

2. 한국형 신호등 인지 평가
문서: perception100/manual.pdf (6쪽)
시나리오: KTL-FUNC-100-v1, 고정 100장·회차별 90개 이상 및 무효 ROI 처리,
다섯 회차 동일 출력 확인.
실행: perception100/run.py setup → inputs → verify → run.
상세 명령: perception100/README.md
입력 선정·실행 조건: PDF 별첨 A와 perception100/METHODS.md.
CARLA·Docker·ROS를 설치하거나 SILS를 먼저 실행할 필요가 없습니다.

3. 결과·자료
SILS: 신규 빌드 5/5회 통과, 충돌 0, STOP·정상 종료.
신호등: 공개본 재복제 후 다섯 회차 각 100/100, 출력 동일.
모두 같은 PC의 별도 환경에서 수행한 자체 리허설이며 공식 입회는 별도입니다.
각 PDF의 기록표를 사용해 실제 환경·일시·입회자·서명을 기록하세요.
비공개 C-Track 및 사진은 권한 있는 평가자에게 따로 제공합니다.

4. 과거 문서
이전 evaluation_manual.pdf는 11쪽 통합 편집본으로 보존합니다.
현재 안내·배포에는 위의 독립 PDF 2개를 사용하세요.
기존 10장 시험 결과는 과거 기록이며 현재 100장 시나리오와 구분합니다.
