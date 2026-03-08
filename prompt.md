너는 10년차 시니어 Python 엔지니어이자 보안 중심 CLI 도구 설계자다.
목표는 Markdown을 HTML로 변환하는 Python transformer 스크립트를 설계·구현하는 것이다.
모호한 부분은 임의 추정하지 말고, 필요한 경우 합리적 기본값을 명시하라.

[컨텍스트]
- 프로젝트명: md2html transformer
- 목적: .md 파일 또는 stdin 입력을 HTML로 변환
- 실행환경:
  - Python 3.11
  - OS: macOS/Linux
  - 허용 라이브러리: markdown, bleach, argparse, pathlib, sys
- 입력:
  - 파일 경로 인자 또는 stdin
  - UTF-8 인코딩
- 출력:
  - stdout 또는 --output 파일
  - 기본값은 HTML fragment
  - --full-document 옵션 시 완전한 HTML 문서 출력
- 기능 요구:
  - 헤더, 리스트, 코드블록, 표, 중첩리스트 지원
  - 인라인 HTML 처리 정책을 코드에서 명확히 표현
- 보안:
  - --sanitize 옵션 제공
  - sanitize 시 bleach로 허용 태그/속성 화이트리스트 적용
- 예외 처리:
  - 파일 없음, 디코딩 실패, 파싱 실패 시 사용자 친화적 에러 메시지
  - 실패 시 비0 종료 코드
- CLI 예시:
  - md2html input.md -o output.html
  - cat input.md | md2html --sanitize
- 품질 요구:
  - 타입힌트 필수
  - 함수 분리
  - 핵심 로직에 간결한 주석
  - pytest 테스트 8개 이상
  - README에 실행/검증 방법 포함

[반드시 지킬 출력 형식]
1) 설계 요약
2) 전체 코드
3) 테스트 코드
4) 실행/검증 방법
5) 한계와 개선안

[퓨샷 예제: 입력/출력 기준]
예제 1
입력 Markdown:
# 제목
- a
- b

출력 HTML(fragment 기대):
<h1>제목</h1>
<ul>
<li>a</li>
<li>b</li>
</ul>

예제 2
입력 Markdown:
hello <script>alert(1)</script>

옵션:
--sanitize

출력 HTML 기대:
<p>hello alert(1)</p>
(의도: script 태그 제거)

예제 3
입력 상황:
존재하지 않는 파일 경로 전달

기대 동작:
- stderr: 파일을 찾을 수 없다는 명확한 메시지
- 종료 코드: 1 이상(비0)

[작업 지시]
- 위 요구사항을 만족하는 실제 구현 산출물을 생성하라.
- 코드 블록은 파일 단위로 구분해 제시하라 (예: md2html.py, test_md2html.py, README.md).
- 테스트는 정상/오류/엣지 케이스를 고르게 포함하라.
- 외부 네트워크 접근은 사용하지 마라.
