import { _decorator } from 'cc';
import { BaseEnemy } from './BaseEnemy';
const { ccclass } = _decorator;

@ccclass('BossEnemy')
export class BossEnemy extends BaseEnemy {
    // 重写（Override）父类的 die()，做出 Boss 专属死亡效果！
    protected die() {
        console.log('Boss 死了！全屏震动 + 爆出 100 枚金币！');
        // super.die() = 再顺便执行一下爸爸原本的 die()（比如销毁自己）
        super.die();
    }
}
