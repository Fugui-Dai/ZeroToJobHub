import {
    _decorator, Component, Node, Prefab, Label, instantiate,
    AudioSource, AudioClip, tween, Tween, Vec3
} from 'cc';
const { ccclass, property } = _decorator;

@ccclass('GameManager')
export class GameManager extends Component {
    // --- 界面与对象连线槽位 ---
    @property(Prefab)
    applePrefab: Prefab | null = null;

    @property(Node)
    player: Node | null = null;

    @property(Label)
    scoreLabel: Label | null = null;

    @property(Label)
    lifeLabel: Label | null = null;

    @property(Node)
    startPanel: Node | null = null; // 开始界面

    @property(Node)
    gameOverPanel: Node | null = null; // 结束界面

    @property(Label)
    finalScoreLabel: Label | null = null; // 结束界面的最终得分文字

    // --- 音效槽位（不拖也不会报错）---
    @property(AudioSource)
    audioSource: AudioSource | null = null;

    @property(AudioClip)
    catchClip: AudioClip | null = null; // 接住苹果时的“叮”声

    // --- 游戏参数 ---
    @property
    spawnInterval: number = 0.9;

    @property
    fallSpeed: number = 240;

    @property
    spawnRangeX: number = 380;

    @property
    spawnY: number = 300;

    @property
    missY: number = -320;

    @property
    maxLife: number = 3; // 初始生命值（漏掉 3 个游戏结束）

    // --- 运行时内部状态 ---
    private apples: Node[] = [];
    private score: number = 0;
    private life: number = 3;
    private isPlaying: boolean = false; // 现在是不是正在游戏中？

    start() {
        // 一进游戏先显示“开始界面”，隐藏“结束界面”
        this.isPlaying = false;
        if (this.startPanel) this.startPanel.active = true;
        if (this.gameOverPanel) this.gameOverPanel.active = false;
        this.updateUI();
    }

    // 绑定给“开始游戏”和“再来一局”按钮的点击函数
    onClickStart() {
        // 1. 清理上一局可能残留的苹果和定时器
        this.clearApples();
        this.unschedule(this.spawnApple);

        // 2. 重置分数和生命值
        this.score = 0;
        this.life = this.maxLife;
        this.isPlaying = true;

        // 3. 隐藏开始/结束面板，刷新文字
        if (this.startPanel) this.startPanel.active = false;
        if (this.gameOverPanel) this.gameOverPanel.active = false;
        this.updateUI();

        // 4. 启动定时掉苹果闹钟！
        this.schedule(this.spawnApple, this.spawnInterval);
    }

    spawnApple() {
        if (!this.isPlaying || !this.applePrefab) return;

        const apple = instantiate(this.applePrefab);
        this.node.addChild(apple);

        const randomX = (Math.random() * 2 - 1) * this.spawnRangeX;
        apple.setPosition(randomX, this.spawnY, 0);
        this.apples.push(apple);
    }

    update(deltaTime: number) {
        // 没在游戏进行中，就直接停住不往下算
        if (!this.isPlaying) return;

        for (let i = this.apples.length - 1; i >= 0; i--) {
            const apple = this.apples[i];
            const pos = apple.position;
            const newY = pos.y - this.fallSpeed * deltaTime;
            apple.setPosition(pos.x, newY, pos.z);

            // 碰撞检测：接住了！
            if (this.player) {
                const pPos = this.player.position;
                if (Math.abs(pos.x - pPos.x) < 60 && Math.abs(newY - pPos.y) < 45) {
                    this.onCatchApple();
                    apple.destroy();
                    this.apples.splice(i, 1);
                    continue;
                }
            }

            // 漏掉了！
            if (newY < this.missY) {
                apple.destroy();
                this.apples.splice(i, 1);
                this.onMissApple();
            }
        }
    }

    onCatchApple() {
        this.score = this.score + 1;
        this.updateUI();

        // 播放音效
        if (this.audioSource && this.catchClip) {
            this.audioSource.playOneShot(this.catchClip, 1.0);
        }

        // 播放主角 Q 弹放大缩小动画
        if (this.player) {
            Tween.stopAllByTarget(this.player);
            tween(this.player)
                .to(0.08, { scale: new Vec3(1.3, 1.3, 1) })
                .to(0.12, { scale: new Vec3(1, 1, 1) })
                .start();
        }
    }

    onMissApple() {
        this.life = this.life - 1;
        this.updateUI();

        // 生命扣光，触发游戏结束！
        if (this.life <= 0) {
            this.gameOver();
        }
    }

    gameOver() {
        this.isPlaying = false;
        this.unschedule(this.spawnApple); // 停止生苹果
        this.clearApples(); // 清空屏幕上剩下的苹果

        if (this.finalScoreLabel) {
            this.finalScoreLabel.string = '最终得分：' + this.score;
        }
        if (this.gameOverPanel) {
            this.gameOverPanel.active = true;
        }
    }

    clearApples() {
        for (let i = 0; i < this.apples.length; i++) {
            this.apples[i].destroy();
        }
        this.apples = [];
    }

    updateUI() {
        if (this.scoreLabel) {
            this.scoreLabel.string = '分数：' + this.score;
        }
        if (this.lifeLabel) {
            this.lifeLabel.string = '生命：' + this.life;
        }
    }
}
