// 1. 定义一份“所有平台都必须实现的能力清单”
export interface IPlatform {
    share(title: string): void;
    vibrateShort(): void;
    showRewardedAd(onResult: (ok: boolean) => void): void;
}

// 2. 各自实现：WeChatPlatform、DouyinPlatform、WebPlatform...
// 3. 游戏启动时只判断【一次】平台，赋值给 Platform.current
// 4. 以后所有业务代码永远只写干净的一行：
//    Platform.current.showRewardedAd((ok) => { ... });
