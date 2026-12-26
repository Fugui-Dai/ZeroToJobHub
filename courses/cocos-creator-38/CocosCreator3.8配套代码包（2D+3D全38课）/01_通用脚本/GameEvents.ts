import { EventTarget } from 'cc';

// 全游戏共用的消息广播站
export const gameEvents = new EventTarget();

// 把事件名字集中写在一个地方，防止手抖拼错字母！
export const EVENT_NAME = {
    SCORE_CHANGED: 'score-changed',
    ENEMY_DEAD: 'enemy-dead',
    GAME_OVER: 'game-over',
};
