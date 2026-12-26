import { _decorator, Component } from 'cc';
import { SpatialGrid, GridItem } from './SpatialGrid';
const { ccclass } = _decorator;

@ccclass('SpatialGridDemo')
export class SpatialGridDemo extends Component {
    start() {
        const COUNT = 300; // 300 颗子弹 vs 300 个怪物
        const bullets = this.createRandomItems(COUNT);
        const enemies = this.createRandomItems(COUNT);

        // --- 方法一：暴力双层循环 ---
        let bruteChecks = 0;
        let bruteHits = 0;
        const t1 = performance.now();

        for (let i = 0; i < bullets.length; i++) {
            const b = bullets[i];
            for (let j = 0; j < enemies.length; j++) {
                const e = enemies[j];
                bruteChecks++;
                const dx = b.x - e.x;
                const dy = b.y - e.y;
                const r = b.r + e.r;
                if (dx * dx + dy * dy < r * r) {
                    bruteHits++;
                }
            }
        }
        const bruteTime = performance.now() - t1;

        // --- 方法二：空间网格 SpatialGrid ---
        const grid = new SpatialGrid<GridItem>(80); // 怪物半径 20，直径 40 <= 80 安全！
        let gridChecks = 0;
        let gridHits = 0;
        const t2 = performance.now();

        grid.rebuild(enemies);
        for (let i = 0; i < bullets.length; i++) {
            const b = bullets[i];
            grid.queryNearby(b.x, b.y, (e) => {
                gridChecks++;
                const dx = b.x - e.x;
                const dy = b.y - e.y;
                const r = b.r + e.r;
                if (dx * dx + dy * dy < r * r) {
                    gridHits++;
                }
            });
        }
        const gridTime = performance.now() - t2;

        // --- 打印对比结果！---
        console.log(`【暴力双循环】检查次数：${bruteChecks}，命中：${bruteHits}，耗时：${bruteTime.toFixed(2)} ms`);
        console.log(`【空间网格  】检查次数：${gridChecks}，命中：${gridHits}，耗时：${gridTime.toFixed(2)} ms`);
        console.log(`🎉 检查次数减少为原来的 ${(gridChecks / bruteChecks * 100).toFixed(1)}%！`);
    }

    private createRandomItems(count: number): GridItem[] {
        const list: GridItem[] = [];
        for (let i = 0; i < count; i++) {
            list.push({
                id: i,
                x: (Math.random() * 2 - 1) * 500, // -500 ~ 500
                y: (Math.random() * 2 - 1) * 350, // -350 ~ 350
                r: 20,
            });
        }
        return list;
    }
}
