// 云函数端运行在微信云服务器上（Node.js 环境）
const cloud = require('wx-server-sdk');
cloud.init({ env: cloud.DYNAMIC_CURRENT_ENV });
const db = cloud.database();

exports.main = async (event) => {
    // ① 微信官方自动验证并注入真实玩家 OPENID（绝不可伪造！）
    const { OPENID } = cloud.getWXContext();
    const { action, score, nickname } = event;

    // 动作 A：提交最高分（云存档）
    if (action === 'submitScore') {
        const safeScore = Math.floor(Number(score) || 0);
        // 基础防作弊：过滤明显离谱的负数或超高异常值
        if (safeScore < 0 || safeScore > 99999) {
            return { ok: false, msg: '分数异常' };
        }

        const res = await db.collection('players').where({ _openid: OPENID }).get();
        if (res.data.length === 0) {
            // 新玩家：自动“注册”建档！
            await db.collection('players').add({
                data: {
                    _openid: OPENID,
                    nickname: nickname || '无名高手',
                    bestScore: safeScore,
                    updatedAt: Date.now(),
                },
            });
        } else if (safeScore > res.data[0].bestScore) {
            // 老玩家破纪录：更新最高分！
            await db.collection('players').doc(res.data[0]._id).update({
                data: {
                    bestScore: safeScore,
                    nickname: nickname || res.data[0].nickname,
                    updatedAt: Date.now(),
                },
            });
        }
        return { ok: true };
    }

    // 动作 B：拉取全服前 50 名排行榜！
    if (action === 'getRank') {
        const listRes = await db.collection('players')
            .orderBy('bestScore', 'desc') // 按最高分从高到低排
            .limit(50)
            .get();
        return { ok: true, list: listRes.data };
    }

    return { ok: false, msg: '未知 action' };
};
