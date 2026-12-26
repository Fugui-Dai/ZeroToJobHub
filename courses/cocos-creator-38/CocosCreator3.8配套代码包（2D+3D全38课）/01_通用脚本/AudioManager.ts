import { _decorator, Component, AudioSource, AudioClip, director } from 'cc';
import { SaveManager } from './SaveManager';
const { ccclass, property } = _decorator;

@ccclass('AudioManager')
export class AudioManager extends Component {
    // 静态变量：保存全游戏唯一的那一个“总经理”
    public static instance: AudioManager | null = null;

    @property(AudioSource)
    bgmSource: AudioSource | null = null; // 专门放背景音乐的小喇叭

    @property(AudioSource)
    sfxSource: AudioSource | null = null; // 专门放短音效的小喇叭

    public soundOn: boolean = true;

    onLoad() {
        // 如果已经存在一个总经理了，就把重复的自己销毁掉！
        if (AudioManager.instance && AudioManager.instance !== this) {
            this.node.destroy();
            return;
        }

        // 登记自己为唯一总经理，并领取“跨场景免死金牌”
        AudioManager.instance = this;
        director.addPersistRootNode(this.node);

        // 启动时从存档里读取上次的静音设置
        this.soundOn = SaveManager.load().soundOn;
    }

    // 播放短音效（在任何脚本里只需写 AudioManager.instance?.playSFX(clip)！）
    playSFX(clip: AudioClip) {
        if (!this.soundOn || !this.sfxSource) return;
        this.sfxSource.playOneShot(clip, 1.0);
    }

    // 播放背景音乐
    playBGM(clip: AudioClip) {
        if (!this.bgmSource) return;
        this.bgmSource.clip = clip;
        this.bgmSource.loop = true;
        if (this.soundOn) {
            this.bgmSource.play();
        }
    }

    // 切换静音开关，并立刻存进存档！
    toggleSound() {
        this.soundOn = !this.soundOn; // true 变 false，false 变 true
        const data = SaveManager.load();
        data.soundOn = this.soundOn;
        SaveManager.save(data);

        if (this.bgmSource) {
            if (this.soundOn) {
                this.bgmSource.play();
            } else {
                this.bgmSource.pause();
            }
        }
    }
}
