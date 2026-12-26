// 来自第 22 课：高频游戏算法（贝塞尔曲线 + 权重随机抽奖）
import { Vec3 } from 'cc';

export function getBezierPoint(p0: Vec3, p1: Vec3, p2: Vec3, t: number): Vec3 {
    const u = 1 - t;
    const x = u * u * p0.x + 2 * u * t * p1.x + t * t * p2.x;
    const y = u * u * p0.y + 2 * u * t * p1.y + t * t * p2.y;
    return new Vec3(x, y, 0);
}

export interface DropItem {
    name: string;
    weight: number;
}

export function weightedRandom(items: DropItem[]): DropItem {
    // 1. 算出总权重（70 + 25 + 5 = 100）
    let total = 0;
    for (const item of items) {
        total += item.weight;
    }

    // 2. 在 0 ~ total 之间扔一颗随机飞镖
    let r = Math.random() * total;

    // 3. 逐个扣减，第一个让 r 小于 0 的就是中奖项！
    for (const item of items) {
        r -= item.weight;
        if (r < 0) return item;
    }

    return items[items.length - 1];
}
