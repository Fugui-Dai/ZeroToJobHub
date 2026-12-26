import { _decorator, Component, Label } from 'cc';
import { gameEvents, EVENT_NAME } from './GameEvents';
const { ccclass, property } = _decorator;

@ccclass('ScoreUI')
export class ScoreUI extends Component {
    @property(Label)
    label: Label | null = null;

    private score: number = 0;

    onLoad() {
        // 订阅消息：只要有人喊 ENEMY_DEAD，就自动执行 this.onEnemyDead
        gameEvents.on(EVENT_NAME.ENEMY_DEAD, this.onEnemyDead, this);
    }

    onDestroy() {
        // ⚠️ 同样记得退订！否则节点销毁后还收到消息会报错！
        gameEvents.off(EVENT_NAME.ENEMY_DEAD, this.onEnemyDead, this);
    }

    onEnemyDead(rewardScore: number) {
        this.score += rewardScore;
        if (this.label) {
            this.label.string = '分数：' + this.score;
        }
    }
}
