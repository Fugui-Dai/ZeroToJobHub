import {
    _decorator, Component, input, Input, EventTouch, UITransform, Vec3
} from 'cc';
const { ccclass, property } = _decorator;

@ccclass('PlayerTouchController')
export class PlayerTouchController extends Component {
    // 左右空气墙范围
    @property
    limitX: number = 400;

    // 是否启用“相对跟随”（勾选 = 手指放哪滑都行，不挡主角；不勾 = 指哪跟哪）
    @property
    useRelativeDrag: boolean = true;

    // 记录按下那一瞬间，“主角X”和“手指X”之间相差多少
    private dragOffsetX: number = 0;

    onLoad() {
        // 全局监听：在屏幕任意位置触摸都能操控主角！
        input.on(Input.EventType.TOUCH_START, this.onTouchStart, this);
        input.on(Input.EventType.TOUCH_MOVE, this.onTouchMove, this);
    }

    onDestroy() {
        input.off(Input.EventType.TOUCH_START, this.onTouchStart, this);
        input.off(Input.EventType.TOUCH_MOVE, this.onTouchMove, this);
    }

    // 工具函数：把“触摸事件的位置”翻译成“父节点（Canvas）的本地坐标”
    private getLocalTouchPos(event: EventTouch): Vec3 | null {
        const parentTransform = this.node.parent?.getComponent(UITransform);
        if (!parentTransform) return null;

        const uiPos = event.getUILocation();
        return parentTransform.convertToNodeSpaceAR(new Vec3(uiPos.x, uiPos.y, 0));
    }

    // 手指刚按下时，先记下“差值”
    onTouchStart(event: EventTouch) {
        const localPos = this.getLocalTouchPos(event);
        if (!localPos) return;

        this.dragOffsetX = this.node.position.x - localPos.x;
    }

    // 手指滑动时，计算主角新位置
    onTouchMove(event: EventTouch) {
        const localPos = this.getLocalTouchPos(event);
        if (!localPos) return;

        let targetX = localPos.x;
        if (this.useRelativeDrag) {
            // 相对拖动：手指位置 + 按下时的差值 = 主角不会突然瞬移！
            targetX = localPos.x + this.dragOffsetX;
        }

        // 空气墙限制
        if (targetX < -this.limitX) targetX = -this.limitX;
        if (targetX > this.limitX) targetX = this.limitX;

        const pos = this.node.position;
        this.node.setPosition(targetX, pos.y, pos.z);
    }
}
