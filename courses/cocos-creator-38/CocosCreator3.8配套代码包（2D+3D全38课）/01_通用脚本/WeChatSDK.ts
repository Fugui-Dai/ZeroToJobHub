import { sys } from 'cc';

// 告诉 TypeScript：wx 是微信运行环境自带的全局变量
declare const wx: any;

export class WeChatSDK {
    // 判断当前是不是真的运行在“微信小游戏”环境里
    static isWeChat(): boolean {
        return sys.platform === sys.Platform.WECHAT_GAME && typeof wx !== 'undefined';
    }

    // 1. 手机短震动反馈（接苹果、打击敌人、点按钮超爽！）
    static vibrateShort(type: 'light' | 'medium' | 'heavy' = 'light') {
        if (!this.isWeChat()) return;
        wx.vibrateShort({ type });
    }

    // 2. 开启右上角“···”菜单里的转发分享，并自定义分享标题/卡片
    static initShareMenu(title: string, imageUrl?: string) {
        if (!this.isWeChat()) return;

        // 允许转发给好友 & 分享到朋友圈
        wx.showShareMenu({
            withShareTicket: true,
            menus: ['shareAppMessage', 'shareTimeline'],
        });

        // 当玩家点右上角“转发”时，显示你自定义的标题和封面图
        wx.onShareAppMessage(() => {
            return { title, imageUrl };
        });
    }

    // 3. 游戏内按钮主动触发“转发给好友”（比如结算页“炫耀一下！”）
    static shareNow(title: string, imageUrl?: string) {
        if (!this.isWeChat()) {
            console.log('【浏览器模拟分享】', title);
            return;
        }
        wx.shareAppMessage({ title, imageUrl });
    }

    // 4. 登录获取临时凭证 code（发给你自己的后端服务器换 openid）
    static login(): Promise<string> {
        return new Promise((resolve, reject) => {
            if (!this.isWeChat()) {
                resolve('DEBUG_TEST_CODE'); // 浏览器调试时返回假 code
                return;
            }
            wx.login({
                success: (res: any) => {
                    if (res.code) {
                        resolve(res.code);
                    } else {
                        reject('登录失败：' + res.errMsg);
                    }
                },
                fail: (err: any) => reject(err),
            });
        });
    }

    // 5. 自动检测微信小游戏新版本并提示玩家重启更新
    static checkUpdate() {
        if (!this.isWeChat() || !wx.getUpdateManager) return;

        const updateManager = wx.getUpdateManager();
        updateManager.onUpdateReady(() => {
            wx.showModal({
                title: '更新提示',
                content: '新版本已经准备好，是否重启游戏？',
                success: (res: any) => {
                    if (res.confirm) {
                        updateManager.applyUpdate(); // 应用新版本并重启
                    }
                },
            });
        });
    }

    // 6. 上报分数到微信云托管（供好友排行榜子域读取）
    static submitScoreToCloud(score: number) {
        if (!this.isWeChat()) return;
        wx.setUserCloudStorage({
            KVDataList: [
                { key: 'bestScore', value: String(score) },
            ],
            success: () => console.log('云端分数上报成功：', score),
            fail: (err: any) => console.warn('上报失败：', err),
        });
    }

    // 放在 WeChatSDK 类里面
    private static rewardedAd: any = null;
    private static onAdRewardCallback: ((completed: boolean) => void) | null = null;

    // 初始化激励视频广告（建议游戏启动时只创建【一次】，不要每次点按钮都新建！）
    static initRewardedAd(adUnitId: string) {
        if (!this.isWeChat() || !wx.createRewardedVideoAd) return;

        this.rewardedAd = wx.createRewardedVideoAd({ adUnitId });

        // 监听广告加载出错（比如没网、暂时没广告可放）
        this.rewardedAd.onError((err: any) => {
            console.warn('激励视频加载失败：', err);
        });

        // 监听玩家关闭广告（⚠️ 关键：必须判断是否真的完整看完了！）
        this.rewardedAd.onClose((res: any) => {
            // 老版本微信 res 可能是 undefined（视为看完），新版本看 res.isEnded
            const isCompleted = (res && res.isEnded) || res === undefined;
            if (this.onAdRewardCallback) {
                this.onAdRewardCallback(isCompleted);
                this.onAdRewardCallback = null;
            }
        });
    }

    // 玩家点击“看广告复活”按钮时调用
    static showRewardedAd(onResult: (completed: boolean) => void) {
        if (!this.isWeChat() || !this.rewardedAd) {
            // 浏览器调试时直接模拟“看完了”，方便测复活逻辑！
            console.log('【浏览器模拟】激励视频播放完毕');
            onResult(true);
            return;
        }

        this.onAdRewardCallback = onResult;

        // 尝试显示广告；如果还没拉取好，就先 load() 再 show()
        this.rewardedAd.show().catch(() => {
            this.rewardedAd.load()
                .then(() => this.rewardedAd.show())
                .catch(() => {
                    wx.showToast({ title: '暂时没有广告，请稍后再试', icon: 'none' });
                    onResult(false);
                });
        });
    }
}
