import { _decorator, Component, sp } from 'cc';
const { ccclass, property } = _decorator;

@ccclass('HeroSpine')
export class HeroSpine extends Component {
    @property(sp.Skeleton)
    skeleton: sp.Skeleton | null = null;

    start() {
        if (!this.skeleton) return;

        // 1. 切换皮肤（换装系统！）
        this.skeleton.setSkin('skin_gold');

        // 2. 立即播放攻击动画（轨道 0，动作名 'attack'，是否循环 false）
        this.skeleton.setAnimation(0, 'attack', false);

        // 3. 紧接着排队播放待机动画（攻击播完自动无缝切回 'idle' 循环！）
        this.skeleton.addAnimation(0, 'idle', true, 0);

        // 4. 监听美术在 Spine 里打的“关键帧事件”（比如挥刀砍到一半时才触发扣血！）
        this.skeleton.setEventListener((trackEntry, event) => {
            if (event.data.name === 'hit_moment') {
                console.log('就是这一帧！触发伤害判定！');
            }
        });

        // 5. 监听某个动画播放完毕
        this.skeleton.setCompleteListener((trackEntry) => {
            console.log('动作播放完成：', trackEntry.animation?.name);
        });
    }
}
