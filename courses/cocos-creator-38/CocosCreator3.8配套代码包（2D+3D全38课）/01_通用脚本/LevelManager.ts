import { _decorator, Component, JsonAsset } from 'cc';
const { ccclass, property } = _decorator;

// 用 interface 给 JSON 数据写“格式说明书”，VS Code 就会有超爽的代码自动补全！
interface LevelConfig {
    level: number;
    spawnInterval: number;
    fallSpeed: number;
    targetScore: number;
}

@ccclass('LevelManager')
export class LevelManager extends Component {
    // 在编辑器右侧把 levels.json 拖进这个格子里！
    @property(JsonAsset)
    levelJson: JsonAsset | null = null;

    start() {
        if (!this.levelJson) return;

        // .json 已经自动帮你解析好了，直接就是数组！
        const configs = this.levelJson.json as LevelConfig[];

        const level1 = configs[0]; // 第 1 关（数组编号从 0 开始数！）
        console.log(`第 ${level1.level} 关：下落速度 ${level1.fallSpeed}，目标分数 ${level1.targetScore}`);
    }
}
