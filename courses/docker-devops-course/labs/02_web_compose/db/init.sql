-- 首次启动 PostgreSQL（数据卷为空时）自动初始化练习表与示例数据
CREATE TABLE IF NOT EXISTS notes (
    id         BIGSERIAL PRIMARY KEY,
    title      VARCHAR(120) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

INSERT INTO notes (title) VALUES
    ('第一条笔记：验证数据持久化'),
    ('第二条笔记：练完别忘了演练删表恢复！');
