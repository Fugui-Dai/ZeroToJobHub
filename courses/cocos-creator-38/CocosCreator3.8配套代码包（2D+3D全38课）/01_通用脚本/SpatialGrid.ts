// 任意带有坐标 (x, y) 和半径 (r) 的物体接口
export interface GridItem {
    id: number;
    x: number;
    y: number;
    r: number;
}

export class SpatialGrid<T extends GridItem> {
    private cellSize: number;
    private buckets: Map<number, T[]> = new Map();

    // ⚠️ 黄金法则：cellSize 最好 >= 游戏中【最大物体】的直径！
    // 这样查自己 + 周围 8 格（3×3 九宫格）时，绝对不会漏掉任何碰撞！
    constructor(cellSize: number = 80) {
        this.cellSize = cellSize;
    }

    // 把 (gx, gy) 编码成唯一的纯数字钥匙（避免每帧创建临时字符串）
    private getKey(gx: number, gy: number): number {
        return (gx + 500) * 1000 + (gy + 500);
    }

    // 每一帧检测前调用：把所有敌人重新登记进网格
    // （进阶优化：复用旧数组，清空时把 length 设为 0，进一步减少 GC！）
    rebuild(items: T[]) {
        this.buckets.forEach((arr) => {
            arr.length = 0;
        });

        for (let i = 0; i < items.length; i++) {
            const item = items[i];
            const gx = Math.floor(item.x / this.cellSize);
            const gy = Math.floor(item.y / this.cellSize);
            const key = this.getKey(gx, gy);

            let bucket = this.buckets.get(key);
            if (!bucket) {
                bucket = [];
                this.buckets.set(key, bucket);
            }
            bucket.push(item);
        }
    }

    // 查询 (x, y) 附近 3×3 九宫格内的所有候选物体，并直接回调处理
    queryNearby(x: number, y: number, callback: (candidate: T) => void) {
        const cx = Math.floor(x / this.cellSize);
        const cy = Math.floor(y / this.cellSize);

        for (let dx = -1; dx <= 1; dx++) {
            for (let dy = -1; dy <= 1; dy++) {
                const bucket = this.buckets.get(this.getKey(cx + dx, cy + dy));
                if (!bucket || bucket.length === 0) continue;

                for (let i = 0; i < bucket.length; i++) {
                    callback(bucket[i]);
                }
            }
        }
    }
}
