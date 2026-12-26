import { _decorator, Component } from 'cc';
const { ccclass, property } = _decorator;

@ccclass('MoveText')
export class MoveText extends Component {
    // 1. 定义一个名叫 speed（速度）的“数字盒子”，并贴上 @property 贴纸
    @property
    speed: number = 100;

    start() {
        console.log('你好！我的第一个脚本跑起来啦！');
    }

    update(deltaTime: number) {
        // 2. 先拿一张纸记下当前节点“现在在哪”
        const pos = this.node.position;

        // 3. 计算新的 X 位置 = 原来的 X + 速度 × 经过的时间
        const newX = pos.x + this.speed * deltaTime;

        // 4. 把节点搬到新位置（Y 和 Z 保持不变）
        this.node.setPosition(newX, pos.y, pos.z);
    }
}
