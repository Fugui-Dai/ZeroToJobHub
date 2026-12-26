// 地图上的一个坐标点
export interface GridPos {
    x: number;
    y: number;
}

// 寻路内部用来记账的节点
interface GridNode {
    x: number;
    y: number;
    g: number; // 从起点已经走了几步
    h: number; // 离终点估算还剩几步
    f: number; // 总分 F = G + H
    parent: GridNode | null; // 记住“我是从哪个格子走过来的”，最后用来倒推路线！
}

export class AStar {
    // 4 个方向：右、左、下、上
    private static readonly DIRS: GridPos[] = [
        { x: 1, y: 0 },
        { x: -1, y: 0 },
        { x: 0, y: 1 },
        { x: 0, y: -1 },
    ];

    /**
     * 在二维地图上寻找从 start 到 end 的最短路径
     * @param map 二维数组：0 表示能走，1 表示障碍物
     * @returns 找到则返回坐标数组（含起点和终点），找不到则返回空数组 []
     */
    static findPath(map: number[][], start: GridPos, end: GridPos): GridPos[] {
        const rows = map.length;
        if (rows === 0) return [];
        const cols = map[0].length;

        // 安全检查：起点或终点越界、或者是墙，直接返回空路线
        if (
            start.x < 0 || start.x >= cols || start.y < 0 || start.y >= rows ||
            end.x < 0 || end.x >= cols || end.y < 0 || end.y >= rows ||
            map[start.y][start.x] === 1 || map[end.y][end.x] === 1
        ) {
            return [];
        }

        const openList: GridNode[] = [];
        const closedSet: Set<string> = new Set();

        // 计算曼哈顿估算距离 H（只按横竖走还差几格）
        const calcH = (ax: number, ay: number) => Math.abs(ax - end.x) + Math.abs(ay - end.y);

        // 把起点放进“待查清单”
        const startH = calcH(start.x, start.y);
        openList.push({
            x: start.x,
            y: start.y,
            g: 0,
            h: startH,
            f: startH,
            parent: null,
        });

        // 只要待查清单还没空，就继续找
        while (openList.length > 0) {
            // ① 从 openList 里挑出 F 值最小的那一格
            let bestIdx = 0;
            for (let i = 1; i < openList.length; i++) {
                if (openList[i].f < openList[bestIdx].f) {
                    bestIdx = i;
                }
            }
            const current = openList.splice(bestIdx, 1)[0];

            // ② 找到终点了！顺着 parent 脚印倒推整条路线！
            if (current.x === end.x && current.y === end.y) {
                const path: GridPos[] = [];
                let node: GridNode | null = current;
                while (node) {
                    path.push({ x: node.x, y: node.y });
                    node = node.parent;
                }
                return path.reverse(); // 倒过来：从起点 → 终点
            }

            // ③ 把当前格放进“已查清单”，以后不再回头查它
            closedSet.add(`${current.x}_${current.y}`);

            // ④ 检查上下左右 4 个邻居格子
            for (const dir of this.DIRS) {
                const nx = current.x + dir.x;
                const ny = current.y + dir.y;

                // 越界、是墙、或者已经查过 -> 跳过
                if (nx < 0 || nx >= cols || ny < 0 || ny >= rows) continue;
                if (map[ny][nx] === 1) continue;
                if (closedSet.has(`${nx}_${ny}`)) continue;

                const newG = current.g + 1; // 从 current 走到邻居，步数 +1

                // 看看这个邻居是不是已经在待查清单里了
                const existing = openList.find((n) => n.x === nx && n.y === ny);
                if (!existing) {
                    // 没见过的新格子 -> 登记进待查清单
                    const h = calcH(nx, ny);
                    openList.push({
                        x: nx,
                        y: ny,
                        g: newG,
                        h,
                        f: newG + h,
                        parent: current,
                    });
                } else if (newG < existing.g) {
                    // 发现一条绕到这里【更近】的新路 -> 更新它的账本！
                    existing.g = newG;
                    existing.f = newG + existing.h;
                    existing.parent = current;
                }
            }
        }

        // 待查清单找空了还没到终点（路被墙彻底封死了！）
        return [];
    }
}
