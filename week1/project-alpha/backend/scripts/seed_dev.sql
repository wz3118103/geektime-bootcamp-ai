-- Optional dev-only seed (run manually after migrations). Matches spec appendix C style.
-- Usage: psql -U postgres -d projectalpha -f scripts/seed_dev.sql

INSERT INTO tags (name, color) VALUES
  ('backend', '#3B82F6'),
  ('frontend', '#10B981'),
  ('urgent', '#EF4444'),
  ('bug', '#F59E0B'),
  ('feature', '#8B5CF6')
ON CONFLICT (name) DO NOTHING;

INSERT INTO tickets (title, description, status) VALUES
  ('实现用户登录功能', '需要实现基于 JWT 的用户认证', 'pending'),
  ('修复导航栏样式问题', '移动端导航栏显示异常', 'pending'),
  ('添加数据导出功能', '支持导出为 CSV 格式', 'completed');

-- Tag associations assume ticket ids 1..3 and tag ids 1..5 as inserted above on empty DB:
INSERT INTO ticket_tags (ticket_id, tag_id) VALUES
  (1, 1),
  (1, 3),
  (2, 2),
  (2, 4),
  (3, 1)
ON CONFLICT DO NOTHING;
