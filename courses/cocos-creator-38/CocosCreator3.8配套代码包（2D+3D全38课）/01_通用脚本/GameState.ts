// 来自第 12 课：使用枚举（enum）管理游戏状态
export enum GameState {
    MENU,       // 主菜单
    PLAYING,    // 游玩中
    PAUSED,     // 暂停
    GAME_OVER,  // 结算
}

/* 在你的组件脚本（如 GameManager.ts）中使用示例：

private state: GameState = GameState.MENU;

update(deltaTime: number) {
    switch (this.state) {
        case GameState.PLAYING:
            // 只有游玩中才刷新移动、掉苹果
            break;
        case GameState.PAUSED:
            // 暂停时什么都不动
            break;
        default:
            // 其他状态也不动
            break;
    }
}
*/
