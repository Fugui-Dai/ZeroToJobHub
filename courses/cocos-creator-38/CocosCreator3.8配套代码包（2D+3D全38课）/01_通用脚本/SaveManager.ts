import { sys } from 'cc';

// 1. 定义一份“存档长什么样”的清单（interface = 数据说明书）
export interface GameSaveData {
    bestScore: number;
    coins: number;
    soundOn: boolean;
}

const SAVE_KEY = 'MY_CATCH_GAME_SAVE_V1';

// 默认初始存档（新玩家第一次打开游戏时用）
const DEFAULT_SAVE: GameSaveData = {
    bestScore: 0,
    coins: 0,
    soundOn: true,
};

export class SaveManager {
    // 读取存档
    static load(): GameSaveData {
        const raw = sys.localStorage.getItem(SAVE_KEY);
        if (!raw) {
            // 从来没存过，返回一份全新的默认存档
            return { ...DEFAULT_SAVE };
        }
        try {
            // 用 try...catch 保护：万一存档文字损坏了，游戏也不会直接崩溃
            const parsed = JSON.parse(raw);
            return { ...DEFAULT_SAVE, ...parsed };
        } catch (err) {
            console.warn('存档解析失败，使用默认存档', err);
            return { ...DEFAULT_SAVE };
        }
    }

    // 保存存档
    static save(data: GameSaveData) {
        sys.localStorage.setItem(SAVE_KEY, JSON.stringify(data));
    }

    // 小示例：尝试更新最高分
    static tryUpdateBestScore(newScore: number): number {
        const data = this.load();
        if (newScore > data.bestScore) {
            data.bestScore = newScore;
            this.save(data);
        }
        return data.bestScore;
    }
}
