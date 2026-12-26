import { _decorator, Component, game, Game, director, sys } from 'cc';
import { gameEvents } from './GameEvents';
const { ccclass } = _decorator;

declare const wx: any;

export const APP_EVENTS = {
    ENTER_BACKGROUND: 'app-enter-background',
    ENTER_FOREGROUND: 'app-enter-foreground',
    LOW_MEMORY: 'app-low-memory',
};

@ccclass('AppLifecycle')
export class AppLifecycle extends Component {
    public static instance: AppLifecycle | null = null;

    // 偏差值：服务器时间 - 本地时间（毫秒）
    private serverOffsetMs: number = 0;
    // 记录切到后台那一刻的时间，回来时能算“离开了几秒”
    private lastHideTime: number = 0;

    onLoad() {
        if (AppLifecycle.instance && AppLifecycle.instance !== this) {
            this.node.destroy();
            return;
        }
        AppLifecycle.instance = this;
        director.addPersistRootNode(this.node);

        // 1. 跨平台前后台监听（浏览器切标签页 + 微信 + App 全通用！）
        game.on(Game.EVENT_HIDE, this.onHide, this);
        game.on(Game.EVENT_SHOW, this.onShow, this);

        // 2. 微信专属系统级初始化
        this.initWeChatHooks();
    }

    onDestroy() {
        game.off(Game.EVENT_HIDE, this.onHide, this);
        game.off(Game.EVENT_SHOW, this.onShow, this);
    }

    // 切入后台
    private onHide() {
        this.lastHideTime = Date.now();
        console.log('【AppLifecycle】游戏进入后台：保存存档 / 暂停音乐');

        // 广播出去，让 GameManager、AudioManager、SaveManager 各自收尾！
        gameEvents.emit(APP_EVENTS.ENTER_BACKGROUND);

        // 例：AudioManager.instance?.pauseBGM();
        // 例：SaveManager.save(currentData);
    }

    // 切回前台
    private onShow() {
        const awaySec = this.lastHideTime > 0
            ? Math.floor((Date.now() - this.lastHideTime) / 1000)
            : 0;
        console.log(`【AppLifecycle】玩家回到游戏（离开了 ${awaySec} 秒）`);

        // 广播离开时长（比如可用于刷新离线挂机收益、检查 WebSocket 重连！）
        gameEvents.emit(APP_EVENTS.ENTER_FOREGROUND, awaySec);

        // 例：AudioManager.instance?.resumeBGM();
    }

    // 登录成功后调用一次，校准服务器时间偏差
    public syncServerTime(serverTimestampMs: number) {
        this.serverOffsetMs = serverTimestampMs - Date.now();
    }

    // 拿校准后的“伪服务器时间”（用于倒计时 UI 显示）
    public getServerNow(): number {
        return Date.now() + this.serverOffsetMs;
    }

    // 微信小游戏专属系统勾子
    private initWeChatHooks() {
        if (sys.platform !== sys.Platform.WECHAT_GAME || typeof wx === 'undefined') {
            return;
        }

        // ① 允许在 iPhone 侧边静音键开启时依然播放游戏声音（按需启用）
        if (wx.setInnerAudioOption) {
            wx.setInnerAudioOption({ obeyMuteSwitch: false });
        }

        // ② 监听系统低内存警告（防 iOS/低端安卓 OOM 闪退！）
        if (wx.onMemoryWarning) {
            wx.onMemoryWarning(() => {
                console.warn('【AppLifecycle】系统内存紧张！广播清理缓存');
                gameEvents.emit(APP_EVENTS.LOW_MEMORY);
            });
        }

        // ③ 隐私授权弹窗勾子（如用到剪贴板/用户信息等敏感 API 时触发）
        if (wx.onNeedPrivacyAuthorization) {
            wx.onNeedPrivacyAuthorization((resolve: any) => {
                console.log('需要弹出隐私协议窗口，用户点同意后调用 resolve');
                // 真实项目：弹出你的 PrivacyPanel，玩家点击“同意”按钮后执行：
                // resolve({ buttonId: 'agree-btn', event: 'agree' });
            });
        }
    }
}
