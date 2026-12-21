# callstack/react-native-builder-bob #966

- 이슈: https://github.com/callstack/react-native-builder-bob/issues/966
- PR: https://github.com/callstack/react-native-builder-bob/pull/970
- 제출: 2026-12-21
- 내용: 선언 파일 import 재작성 시 플랫폼 변형 선언(`foo.web.d.ts`)이 있어도 확장자를 붙이도록 `platforms: []` 전달. JS 출력 동작은 그대로. `esm: true` + `moduleResolution: "nodenext"` 환경에서 확장자 없는 선언 import가 TS2834로 깨지던 문제 수정.
- 중복 확인: 관련 open PR 없음 (2026-12-21).
- 검증: resolver 케이스 직접 실행으로 재현(`./polyfills` 유지) 및 수정 후 `./polyfills.js` 확인, JS 플랫폼 변형 케이스는 extensionless 유지. vitest 전체 실행은 의존성 미설치로 미실행.
- 상태: 제출 완료, CI 메인테이너 승인 대기, 리뷰 대기.
