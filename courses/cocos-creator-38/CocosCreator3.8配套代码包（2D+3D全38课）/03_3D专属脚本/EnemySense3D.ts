import { _decorator, Component, Node, Vec3, Quat, clamp } from 'cc';
const { ccclass, property } = _decorator;

@ccclass('EnemySense3D')
export class EnemySense3D extends Component {
    @property(Node)
    target: Node | null = null;

    @property
    viewRange: number = 8; // 视野距离 8 米

    @property
    halfFovDeg: number = 35; // 半视野角 35°（总视野 70° 扇形）

    @property
    turnSpeed: number = 5; // 转身速度

    private _toTarget = new Vec3();
    private _forwardXZ = new Vec3();
    private _cross = new Vec3();
    private _desiredQuat = new Quat();
    private _curQuat = new Quat();

    update(deltaTime: number) {
        if (!this.target) return;

        // 1. 计算水平面（XZ）上从守卫指向目标的向量
        Vec3.subtract(this._toTarget, this.target.worldPosition, this.node.worldPosition);
        this._toTarget.y = 0; // 忽略高低差，只看平面方向

        const dist = this._toTarget.length();
        if (dist < 0.001) return;

        // 归一化成纯方向
        Vec3.multiplyScalar(this._toTarget, this._toTarget, 1 / dist);

        // 2. 守卫自己的前方方向（压扁到 XZ 平面）
        this._forwardXZ.set(this.node.forward.x, 0, this.node.forward.z).normalize();

        // 3. 点乘判断：在不在前方视野扇形内？
        const dot = clamp(Vec3.dot(this._forwardXZ, this._toTarget), -1, 1);
        const cosLimit = Math.cos(this.halfFovDeg * (Math.PI / 180));
        const inSight = dist <= this.viewRange && dot >= cosLimit;

        // 4. 叉乘判断：目标在左边还是右边？
        Vec3.cross(this._cross, this._forwardXZ, this._toTarget);
        const side = this._cross.y >= 0 ? '左侧' : '右侧';

        if (inSight) {
            console.log(`发现目标！距离 ${dist.toFixed(1)}m，位于${side}`);
        }

        // 5. 平滑转身面向目标（使用四元数 slerp，避免万向锁和抽搐！）
        const targetAngleRad = Math.atan2(-this._toTarget.x, -this._toTarget.z);
        Quat.fromAxisAngle(this._desiredQuat, Vec3.UP, targetAngleRad);
        const t = 1 - Math.exp(-this.turnSpeed * deltaTime);
        Quat.slerp(this._curQuat, this.node.rotation, this._desiredQuat, t);
        this.node.setRotation(this._curQuat);
    }
}
