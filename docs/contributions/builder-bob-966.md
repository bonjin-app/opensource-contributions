# callstack/react-native-builder-bob #966 (초안)

- 이슈: https://github.com/callstack/react-native-builder-bob/issues/966
- 내용: 선언 파일 import 재작성 시 플랫폼 변형 선언(`foo.web.d.ts`)이 있어도 확장자를 붙이도록 `platforms: []` 전달. JS 출력 동작은 그대로.
- 중복 확인: 관련 open PR 없음 (2026-12-21).
- 검증: resolver 케이스 직접 실행으로 재현(`./polyfills` 유지) 및 수정 후 `./polyfills.js` 확인, JS 플랫폼 변형 케이스는 extensionless 유지. vitest 전체 실행은 의존성 미설치로 미실행.
- 상태: 패치 준비 완료, 브라우저 제출 대기.
