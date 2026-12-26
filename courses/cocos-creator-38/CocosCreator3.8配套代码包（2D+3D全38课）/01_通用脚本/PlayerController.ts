import { _decorator, Component, input, Input, EventKeyboard, KeyCode } from 'cc';
const { ccclass, property } = _decorator;

@ccclass('PlayerController')
export class PlayerController extends Component {
    // 移动速度（可以在右边属性检查器里直接改）
    @property
    speed: number = 350;

    // 空气墙：允许主角左右移动的最远距离（距离屏幕中心多少像素）
    @property
    limitX: number = 400;

    // 两个“按键开关”，记住玩家现在有没有按住左/右
    private isLeftDown: boolean = false;
    private isRightDown: boolean = false;

    // 生命周期：节点刚加载时执行一次（比 start 更早一点）
    onLoad() {
        // 装门铃：监听“按下键盘”和“松开键盘”
        input.on(Input.EventType.KEY_DOWN, this.onKeyDown, this);
        input.on(Input.EventType.KEY_UP, this.onKeyUp, this);
    }

    // 生命周期：节点被销毁时执行一次
    onDestroy() {
        // 拆门铃：取消监听，好习惯，避免报错
        input.off(Input.EventType.KEY_DOWN, this.onKeyDown, this);
        input.off(Input.EventType.KEY_UP, this.onKeyUp, this);
    }

    // 当有按键被【按下】时，引擎会自动呼叫这个函数，并把按键信息放在 event 里
    onKeyDown(event: EventKeyboard) {
        if (event.keyCode === KeyCode.ARROW_LEFT || event.keyCode === KeyCode.KEY_A) {
            this.isLeftDown = true;
        }
        if (event.keyCode === KeyCode.ARROW_RIGHT || event.keyCode === KeyCode.KEY_D) {
            this.isRightDown = true;
        }
    }

    // 当有按键被【松开】时，引擎会自动呼叫这个函数
    onKeyUp(event: EventKeyboard) {
        if (event.keyCode === KeyCode.ARROW_LEFT || event.keyCode === KeyCode.KEY_A) {
            this.isLeftDown = false;
        }
        if (event.keyCode === KeyCode.ARROW_RIGHT || event.keyCode === KeyCode.KEY_D) {
            this.isRightDown = false;
        }
    }

    // 每一帧自动执行
    update(deltaTime: number) {
        const pos = this.node.position;
        // 注意这里用 let 而不是 const，因为下面的代码还要修改 newX 的值！
        let newX = pos.x;

        // 1. 看开关决定怎么走
        if (this.isLeftDown) {
            newX = newX - this.speed * deltaTime;
        }
        if (this.isRightDown) {
            newX = newX + this.speed * deltaTime;
        }

        // 2. 空气墙（边界限制）：不让主角跑出屏幕左右两边
        if (newX < -this.limitX) {
            newX = -this.limitX;
        }
        if (newX > this.limitX) {
            newX = this.limitX;
        }

        // 3. 把主角搬到算好的新位置
        this.node.setPosition(newX, pos.y, pos.z);
    }
}
