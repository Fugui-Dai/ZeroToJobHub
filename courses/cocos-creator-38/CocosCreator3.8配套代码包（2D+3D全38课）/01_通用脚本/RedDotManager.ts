import { EventTarget } from 'cc';

export class RedDotManager {
    private static counts: Map<string, number> = new Map();
    public static events: EventTarget = new EventTarget();

    // 设置某个“最底层叶子节点”的红点数量，如 setCount('home.mail.system', 2)
    static setCount(key: string, count: number) {
        const oldVal = this.counts.get(key) || 0;
        const delta = count - oldVal;
        if (delta === 0) return;

        this.counts.set(key, count);
        this.events.emit(key, count);

        // 一层层往爸爸汇报（例如 'home.mail.system' -> 'home.mail' -> 'home'）
        let dotIdx = key.lastIndexOf('.');
        while (dotIdx > 0) {
            const parentKey = key.substring(0, dotIdx);
            const parentCount = (this.counts.get(parentKey) || 0) + delta;
            this.counts.set(parentKey, Math.max(0, parentCount));
            this.events.emit(parentKey, Math.max(0, parentCount));
            dotIdx = parentKey.lastIndexOf('.');
        }
    }

    static getCount(key: string): number {
        return this.counts.get(key) || 0;
    }
}
