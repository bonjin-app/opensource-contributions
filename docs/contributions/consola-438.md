# unjs/consola #438 (초안)

- 이슈: https://github.com/unjs/consola/issues/438
- 내용: pause 중 큐에 쌓인 .raw() 호출이 resumeLogs에서 isRaw 플래그를 잃어 로그 객체가 병합되던 문제 수정 (item[3] 전달). 회귀 테스트 포함.
- 중복 확인: 열린 PR 키워드 검색 resumeLogs/isRaw/438 모두 0건 (2026-12-21).
- 검증: 회귀 테스트 수정 전 실패, 수정 후 통과. test/consola.test.ts 4 passed, prettier 통과.
- 패치: ~/workspace/opensource/pass-2026-12-21d/consola-438/
