import { _decorator, Component, Node, Prefab, NodePool, instantiate } from 'cc';
const { ccclass, property } = _decorator;

@ccclass('BulletSpawner')
export class BulletSpawner extends Component {
    @property(Prefab)
    bulletPrefab: Prefab | null = null;

    @property
    bulletSpeed: number = 600;

    @property
    maxY: number = 380; // 子弹飞出屏幕多高后回收

    // 1. 创建一个专门存子弹的对象池
    private bulletPool: NodePool = new NodePool();

    // 2. 记录“正在天上飞”的子弹
    private activeBullets: Node[] = [];

    onLoad() {
        // 可选小技巧：“预热”！游戏开局先提前造好 15 颗子弹放进池子里待命
        if (this.bulletPrefab) {
            for (let i = 0; i < 15; i++) {
                const b = instantiate(this.bulletPrefab);
                this.bulletPool.put(b);
            }
        }
    }

    start() {
        // 演示：每隔 0.15 秒连发一颗子弹！
        this.schedule(() => {
            this.fireBullet(0, -180);
        }, 0.15);
    }

    // 发射一颗子弹（优先从池子里取！）
    fireBullet(startX: number, startY: number) {
        if (!this.bulletPrefab) return;

        let bullet: Node;
        if (this.bulletPool.size() > 0) {
            // 池子里有闲置的，直接“领”出来用！
            bullet = this.bulletPool.get()!;
        } else {
            // 池子空了，才临时造一颗新的
            bullet = instantiate(this.bulletPrefab);
        }

        // ⚠️ 极其重要：每次复用都必须重置状态！（位置、缩放、旋转、血量等）
        bullet.setPosition(startX, startY, 0);
        bullet.setScale(1, 1, 1);

        this.node.addChild(bullet);
        this.activeBullets.push(bullet);
    }

    // 回收一颗子弹（不销毁，放回池子里！）
    recycleBullet(bullet: Node) {
        // put() 会自动把节点从父节点上摘下来，放进池子里隐藏保存
        this.bulletPool.put(bullet);
    }

    update(deltaTime: number) {
        for (let i = this.activeBullets.length - 1; i >= 0; i--) {
            const bullet = this.activeBullets[i];
            const pos = bullet.position;
            const newY = pos.y + this.bulletSpeed * deltaTime;
            bullet.setPosition(pos.x, newY, pos.z);

            // 飞出屏幕顶部 -> 回收进池子，下次继续用！
            if (newY > this.maxY) {
                this.activeBullets.splice(i, 1);
                this.recycleBullet(bullet);
            }
        }
    }

    onDestroy() {
        // ⚠️ 切场景/销毁管理器时，记得彻底清空池子，释放内存！
        this.bulletPool.clear();
    }
}
