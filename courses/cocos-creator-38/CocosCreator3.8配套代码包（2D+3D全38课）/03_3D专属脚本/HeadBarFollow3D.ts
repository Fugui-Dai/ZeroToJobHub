import { _decorator, Component, Camera, Node, Vec3 } from 'cc';
const { ccclass, property } = _decorator;

@ccclass('HeadBarFollow3D')
export class HeadBarFollow3D extends Component {
    @property(Camera)
    mainCamera: Camera | null = null; // 3D 主摄像机

    @property(Node)
    headAnchor3D: Node | null = null; // 3D 怪物头顶的一个空节点

    @property(Node)
    hpBarUI: Node | null = null; // Canvas 下的 2D 血条 UI 节点

    private _uiPos = new Vec3();
    private _camForward = new Vec3();
    private _toTarget = new Vec3();

    lateUpdate() {
        if (!this.mainCamera || !this.headAnchor3D || !this.hpBarUI || !this.hpBarUI.parent) return;

        // ⚠️ 经典避坑！怪物跑到摄像机“背后”时，投影结果会跑到屏幕上反向乱飞！
        //    用第 31 课学的【点乘】判断是否在镜头前方：
        Vec3.subtract(this._toTarget, this.headAnchor3D.worldPosition, this.mainCamera.node.worldPosition);
        this._camForward.set(this.mainCamera.node.forward);
        const isInFront = Vec3.dot(this._camForward, this._toTarget) > 0;
        this.hpBarUI.active = isInFront;
        if (!isInFront) return;

        // 把 3D 世界坐标翻译成 2D 血条父节点的本地坐标！
        this.mainCamera.convertToUINode(
            this.headAnchor3D.worldPosition,
            this.hpBarUI.parent,
            this._uiPos
        );
        this.hpBarUI.setPosition(this._uiPos);
    }
}
