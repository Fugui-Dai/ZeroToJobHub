import { _decorator, Component, Node, Vec3 } from 'cc';
const { ccclass, property } = _decorator;

@ccclass('CameraFollow')
export class CameraFollow extends Component {
    @property(Node)
    target: Node | null = null; // 要跟着谁（拖入 Ball）

    @property(Vec3)
    offset: Vec3 = new Vec3(0, 6, 10); // 镜头相对小球的固定偏移（高 6 米、退后 10 米）

    @property
    smoothSpeed: number = 6; // 跟随柔和程度

    private desiredPos: Vec3 = new Vec3();
    private currentPos: Vec3 = new Vec3();

    lateUpdate(deltaTime: number) {
        if (!this.target) return;

        // 目标镜头位置 = 小球当前位置 + 偏移量
        Vec3.add(this.desiredPos, this.target.worldPosition, this.offset);

        // 平滑插值 lerp（越靠近目标越温柔，而且适配不同帧率！）
        const t = 1 - Math.exp(-this.smoothSpeed * deltaTime);
        Vec3.lerp(this.currentPos, this.node.worldPosition, this.desiredPos, t);

        this.node.setWorldPosition(this.currentPos);
        // 让镜头永远盯着小球看！
        this.node.lookAt(this.target.worldPosition);
    }
}
