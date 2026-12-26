const express = require('express');
const cors = require('cors');
const app = express();

app.use(cors());         // 允许浏览器跨域访问本地接口（开发测试必备！）
app.use(express.json()); // 自动把请求体解析成 JSON 对象

// 演示先存内存数组（正式项目换成 MySQL / MongoDB / Redis！）
const scores = [];

// 接口 1：提交分数
app.post('/api/rank/submit', (req, res) => {
    const { name, score } = req.body;
    if (typeof score !== 'number' || score < 0) {
        return res.status(400).json({ ok: false, msg: '参数错误' });
    }
    scores.push({ name: name || '玩家', score, time: Date.now() });
    scores.sort((a, b) => b.score - a.score); // 降序排列
    res.json({ ok: true, top10: scores.slice(0, 10) });
});

// 接口 2：拉取排行榜
app.get('/api/rank/list', (req, res) => {
    res.json({ ok: true, list: scores.slice(0, 50) });
});

app.listen(3000, () => {
    console.log('极简游戏服务器已启动：http://localhost:3000');
});
