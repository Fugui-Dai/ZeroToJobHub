const ci = require('miniprogram-ci');
const path = require('path');

(async () => {
    const project = new ci.Project({
        appid: 'wx你的真实AppID',
        type: 'miniGame', // 注意：小游戏必须填 'miniGame'！
        projectPath: path.join(__dirname, '../build/wechatgame'),
        privateKeyPath: path.join(__dirname, 'private.wx你的AppID.key'),
        ignores: ['node_modules/**/*'],
    });

    const uploadResult = await ci.upload({
        project,
        version: '1.0.1',
        desc: 'CI 自动构建上传',
        setting: {
            es6: true,
            minify: true,
        },
        onProgressUpdate: console.log,
    });

    console.log('✅ 自动上传微信后台成功！', uploadResult);
})();
