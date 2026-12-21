# preactjs/signals #995 (초안)

- 이슈: https://github.com/preactjs/signals/issues/995
- 내용: computed 의존성 새로고침 중 예외가 빠져나가면 RUNNING 플래그가 남아 이후 모든 읽기가 Cycle detected를 던지던 문제와, endBatch flush 예외 시 batchDepth가 남던 문제 수정. 회귀 테스트와 changeset 포함.
- 중복 확인: 연결된 PR 0건, 댓글 0개 (2026-12-21).
- 검증: 재현 스크립트 수정 전 Cycle detected, 수정 후 정상값. core signal 테스트 187 passed, 2 skipped.
- 패치: ~/workspace/opensource/pass-2026-12-21c/signals-995/
