import {
    _decorator, Component, Camera, input, Input, EventTouch,
    geometry, PhysicsSystem, Node
} from 'cc';
const { ccclass, property } = _decorator;

@ccclass('RaycastPicker3D')
export class RaycastPicker3D extends Component {
    @property(Camera)
    mainCamera: Camera | null = null;

    @property(Node)
    marker: Node | null = null; // 一个小红点/光圈，用来标记射中了地板哪一点！

    // 复用同一根 Ray 对象，避免每次点击都 new 造成 GC 垃圾
    private _ray: geometry.Ray = new geometry.Ray();

    onLoad() {
        input.on(Input.EventType.TOUCH_START, this.onTouchStart, this);
    }

    onDestroy() {
        input.off(Input.EventType.TOUCH_START, this.onTouchStart, this);
    }

    onTouchStart(event: EventTouch) {
        if (!this.mainCamera) return;

        // ⚠️ 重要提示：screenPointToRay 要传的是【屏幕像素坐标 getLocation()】！
        //    （不要错用成 UI 逻辑坐标 getUILocation()，在高分屏/缩放适配下会偏移！）
        const screenPos = event.getLocation();

        // 1. 生成从相机出发、穿过点击像素点的 3D 激光射线
        this.mainCamera.screenPointToRay(screenPos.x, screenPos.y, this._ray);

        // 2. 发射射线！raycastClosest 只找“离镜头最近的第 1 个命中物”
        //    参数：(射线, 物理分组掩码 mask, 最大距离 maxDistance, 是否检测 Trigger)
        const hit = PhysicsSystem.instance.raycastClosest(this._ray, 0xffffffff, 100, false);

        if (hit) {
            const result = PhysicsSystem.instance.raycastClosestResult;
            const hitNode = result.collider.node;
            const hitPoint = result.hitPoint; // 击中点的 3D 世界坐标！

            console.log(`🎯 击中：${hitNode.name}，距离：${result.distance.toFixed(2)}m`);

            // 把标记小光圈移动到击中位置（如果是地板，就能让主角往 hitPoint 跑！）
            if (this.marker) {
                this.marker.setWorldPosition(hitPoint);
            }
        }
    }
}
