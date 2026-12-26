import { _decorator, Component, Node, Prefab, Label, instantiate } from 'cc';
const { ccclass, property } = _decorator;

@ccclass('GameManager')
export class GameManager extends Component {
    // 1. 下面三个带 @property 的“空槽位”，等会儿我们在编辑器里拖东西进来
    @property(Prefab)
    applePrefab: Prefab | null = null; // 苹果预制体模具

    @property(Node)
    player: Node | null = null; // 主角节点

    @property(Label)
    scoreLabel: Label | null = null; // 显示分数的文字组件

    // 2. 游戏参数（可以直接在右边属性检查器里调整难度！）
    @property
    spawnInterval: number = 1.0; // 每隔几秒掉一个苹果

    @property
    fallSpeed: number = 220; // 苹果下落速度（像素/秒）

    @property
    spawnRangeX: number = 380; // 苹果随机出现的左右范围（-380 到 +380）

    @property
    spawnY: number = 300; // 苹果从多高的地方开始掉

    @property
    missY: number = -320; // 掉到多低算“没接住，消失”

    // 3. 游戏运行时的内部数据（private 表示不用显示在右边面板上）
    private apples: Node[] = []; // 清单：记录天上所有正在下落的苹果
    private score: number = 0; // 当前分数

    start() {
        // 闹钟计时器：每隔 spawnInterval 秒，自动执行一次 spawnApple（生苹果）
        this.schedule(this.spawnApple, this.spawnInterval);
    }

    // 生成一个新苹果的函数
    spawnApple() {
        // 安全检查：如果还没拖预制体进来，就直接停下，防止报错
        if (!this.applePrefab) {
            console.warn('别忘了把 Apple 预制体拖到 GameManager 的 Apple Prefab 格子里！');
            return;
        }

        // ① 照着模具复制出一个新苹果节点
        const apple = instantiate(this.applePrefab);

        // ② 把它挂到 Canvas（也就是 this.node）下面，这样屏幕里才看得见它
        this.node.addChild(apple);

        // ③ 算一个随机的 X 坐标：Math.random() 会给 0~1 的随机小数
        const randomX = (Math.random() * 2 - 1) * this.spawnRangeX;
        apple.setPosition(randomX, this.spawnY, 0);

        // ④ 登记进“苹果清单”
        this.apples.push(apple);
    }

    update(deltaTime: number) {
        // 倒着检查清单里的每一个苹果（倒着删东西才不会打乱后面的编号！）
        for (let i = this.apples.length - 1; i >= 0; i--) {
            const apple = this.apples[i];
            const pos = apple.position;

            // ① 让苹果往下掉（Y 坐标减小）
            const newY = pos.y - this.fallSpeed * deltaTime;
            apple.setPosition(pos.x, newY, pos.z);

            // ② 检查有没有被主角接住（碰撞检测）
            if (this.player) {
                const pPos = this.player.position;
                const distX = Math.abs(pos.x - pPos.x); // 左右距离
                const distY = Math.abs(newY - pPos.y); // 上下距离

                // && 表示“并且”：左右够近，并且上下够近 = 接住了！
                if (distX < 60 && distY < 45) {
                    this.addScore(); // 加分！
                    apple.destroy(); // 销毁这个苹果节点（别留在内存里占地方）
                    this.apples.splice(i, 1); // 从清单里划掉
                    continue; // 这个苹果处理完了，直接去看下一个苹果
                }
            }

            // ③ 没接住、已经掉出屏幕底下了，也要清理掉！
            if (newY < this.missY) {
                apple.destroy();
                this.apples.splice(i, 1);
            }
        }
    }

    // 加分并刷新屏幕文字
    addScore() {
        this.score = this.score + 1;
        if (this.scoreLabel) {
            this.scoreLabel.string = '分数：' + this.score;
        }
    }
}
