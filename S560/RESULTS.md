Acceptance Criteria

- Flicker rate <= 1 per 100 updates.
- Cursor overlap <= 5% (by pixel collision ratio) under normal conditions.
- Editing status transition delay <= 200ms (median).
- Layout remains visually balanced with 10+ concurrent users (no large collisions or overlapping avatars).

These are used by the test harness to assert pass/fail behaviors when running both Project A & Project B.
