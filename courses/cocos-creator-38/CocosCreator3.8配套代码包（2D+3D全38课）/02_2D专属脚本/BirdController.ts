import {
    _decorator, Component, RigidBody2D, Collider2D,
    Contact2DType, IPhysics2DContact, input, Input, Vec2
} from 'cc';
const { ccclass, property } = _decorator;

@ccclass('BirdController')
export class BirdController extends Component {
    // 每次点击屏幕，小鸟往上弹起的速度
    @property
    jumpSpeed: number = 12;

    private rb: RigidBody2D | null = null;
    private collider: Collider2D | null = null;

    onLoad() {
        // 获取挂在“自己这个节点”上的物理组件
        this.rb = this.getComponent(RigidBody2D);
        this.collider = this.getComponent(Collider2D);

        // 监听点击/触摸屏幕，让小鸟往上跳
        input.on(Input.EventType.TOUCH_START, this.onJump, this);

        // 监听物理碰撞开始！
        if (this.collider) {
            this.collider.on(Contact2DType.BEGIN_CONTACT, this.onBeginContact, this);
        }
    }

    onDestroy() {
        input.off(Input.EventType.TOUCH_START, this.onJump, this);
        if (this.collider) {
            this.collider.off(Contact2DType.BEGIN_CONTACT, this.onBeginContact, this);
        }
    }

    onJump() {
        if (!this.rb) return;
        // 直接设置刚体的“线性速度”（注意：2D 物理速度用的是 Vec2，单位比像素小很多）
        this.rb.linearVelocity = new Vec2(0, this.jumpSpeed);
    }

    // 发生碰撞那一瞬间，物理引擎会自动叫这个函数
    onBeginContact(self: Collider2D, other: Collider2D, contact: IPhysics2DContact | null) {
        console.log('撞到了：' + other.node.name);

        // ⚠️ 经典避坑！千万不要在 onBeginContact 里直接写 other.node.destroy()！
        // Box2D 正在计算物理时直接删节点可能会报错/崩溃。
        // 正确做法：用 scheduleOnce(..., 0) 推迟到“这一帧物理算完后”再执行销毁或切场景！
        this.scheduleOnce(() => {
            // 这里写游戏结束、播放爆炸特效、或者 safely destroy 节点
            console.log('现在可以安全处理碰撞结果啦！');
        }, 0);
    }
}
