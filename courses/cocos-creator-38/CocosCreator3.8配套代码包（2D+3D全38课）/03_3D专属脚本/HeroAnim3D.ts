import { _decorator, Component, SkeletalAnimation } from 'cc';
const { ccclass, property } = _decorator;

@ccclass('HeroAnim3D')
export class HeroAnim3D extends Component {
    @property(SkeletalAnimation)
    anim: SkeletalAnimation | null = null;

    start() {
        if (!this.anim) return;

        // ⚠️ 关键提示：如果要使用 crossFade 平滑融合动作，必须先关闭烘焙动画！
        this.anim.useBakedAnimation = false;

        this.anim.play('idle');
    }

    // 切到跑步（0.2 秒平滑过渡，动作绝不“瞬移卡顿”！）
    playRun(speedScale: number = 1.2) {
        if (!this.anim) return;
        this.anim.crossFade('run', 0.2);

        const state = this.anim.getState('run');
        if (state) state.speed = speedScale; // 动态加快/放慢脚步频率
    }

    playAttack() {
        if (!this.anim) return;
        this.anim.crossFade('attack', 0.1);
    }
}
