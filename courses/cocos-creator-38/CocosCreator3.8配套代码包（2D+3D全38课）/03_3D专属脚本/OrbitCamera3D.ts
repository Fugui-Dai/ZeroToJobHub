import {
    _decorator, Component, Node, Vec3, Quat, input, Input, EventTouch,
    geometry, PhysicsSystem, clamp
} from 'cc';
const { ccclass, property } = _decorator;

@ccclass('OrbitCamera3D')
export class OrbitCamera3D extends Component {
    @property(Node)
    target: Node | null = null; // 主角头肩部观察点

    @property
    maxDistance: number = 8; // 正常跟拍距离

    @property
    minDistance: number = 1.5; // 贴墙时的最近距离

    @property
    rotateSensitivity: number = 0.25; // 手指滑动旋转灵敏度

    private yawDeg: number = 0;    // 左右水平角
    private pitchDeg: number = 22; // 上下俯仰角
    private _ray = new geometry.Ray();
    private _dir = new Vec3();
    private _desiredPos = new Vec3();
    private _finalPos = new Vec3();
    private _rot = new Quat();

    onLoad() {
        input.on(Input.EventType.TOUCH_MOVE, this.onTouchMove, this);
    }

    onDestroy() {
        input.off(Input.EventType.TOUCH_MOVE, this.onTouchMove, this);
    }

    onTouchMove(event: EventTouch) {
        const delta = event.getDelta();
        this.yawDeg -= delta.x * this.rotateSensitivity;
        // 限制上下抬头/低头角度，防止镜头翻过头顶倒立！
        this.pitchDeg = clamp(this.pitchDeg - delta.y * this.rotateSensitivity, -10, 70);
    }

    lateUpdate(deltaTime: number) {
        if (!this.target) return;

        // 1. 根据 yaw/pitch 计算镜头相对于目标的后方方向
        Quat.fromEuler(this._rot, -this.pitchDeg, this.yawDeg, 0);
        Vec3.transformQuat(this._dir, new Vec3(0, 0, 1), this._rot); // 指向镜头身后
        this._dir.normalize();

        let safeDist = this.maxDistance;

        // 2. 【核心防穿墙】从主角头肩往镜头方向发射一条激光！
        const origin = this.target.worldPosition;
        this._ray.o.set(origin);
        this._ray.d.set(this._dir);

        if (PhysicsSystem.instance.raycastClosest(this._ray, 0xffffffff, this.maxDistance, false)) {
            const hitDist = PhysicsSystem.instance.raycastClosestResult.distance;
            // 留出 0.3 米缓冲，防止近裁剪面贴穿墙壁！
            safeDist = clamp(hitDist - 0.3, this.minDistance, this.maxDistance);
        }

        // 3. 计算最终镜头位置并平滑移动
        Vec3.scaleAndAdd(this._desiredPos, origin, this._dir, safeDist);
        const t = 1 - Math.exp(-12 * deltaTime);
        Vec3.lerp(this._finalPos, this.node.worldPosition, this._desiredPos, t);

        this.node.setWorldPosition(this._finalPos);
        this.node.lookAt(origin);
    }
}
