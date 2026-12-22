# micromatch/picomatch #217

- 이슈: https://github.com/micromatch/picomatch/issues/217
- 내용: flags 'g'/'y'로 만든 재사용 매처가 lastIndex를 유지해 같은 입력에 결과가 교대하고 ignore도 뚫리던 문제 수정 (exec/test 직전 lastIndex 리셋). 회귀 테스트 3개 포함.
- 중복 확인: 연결 PR #218/#233/#280 전부 닫힘, 열린 PR 키워드 검색 lastIndex/217 모두 0건 (2026-12-21).
- 검증: 패치 전 재현, 패치 후 일관된 결과. npm test 2001 passing.
- PR: https://github.com/micromatch/picomatch/pull/285 (2026-12-21 제출, base master, 브랜치 fix-lastindex-stateful-flags)
- 상태: 리뷰 대기. Tests 워크플로는 메인테이너 승인 대기 (2026-12-22 확인, 체크 실행 없음).
