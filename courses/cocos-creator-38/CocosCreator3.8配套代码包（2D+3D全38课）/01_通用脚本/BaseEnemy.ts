import { _decorator, Component } from 'cc';
const { ccclass, property } = _decorator;

// 父类：所有敌人的“通用模板”
@ccclass('BaseEnemy')
export class BaseEnemy extends Component {
    @property
    maxHp: number = 10;

    @property
    speed: number = 100;

    // protected：自己和“儿子（子类）”都能用，但外面不能乱改
    protected hp: number = 10;

    onEnable() {
        this.hp = this.maxHp;
    }

    // 所有敌人共用的扣血逻辑
    takeDamage(dmg: number) {
        this.hp -= dmg;
        if (this.hp <= 0) {
            this.die();
        }
    }

    protected die() {
        console.log('普通敌人爆炸！');
        this.node.destroy();
    }
}
