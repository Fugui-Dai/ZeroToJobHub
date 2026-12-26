import { _decorator, Component, Node, Prefab, ScrollView, UITransform, instantiate } from 'cc';
const { ccclass, property } = _decorator;

@ccclass('VirtualList')
export class VirtualList extends Component {
    @property(ScrollView)
    scrollView: ScrollView | null = null;

    @property(Prefab)
    itemPrefab: Prefab | null = null;

    @property
    itemHeight: number = 100; // 每一行的固定高度

    private dataList: any[] = []; // 比如 1000 条排行数据
    private poolItems: Node[] = []; // 真正创建出来的少数几个复用节点
    private lastStartIndex: number = -1;
    // 外部传入的“怎么刷新单条 UI 文字”回调函数
    private renderItemCb: ((item: Node, data: any, index: number) => void) | null = null;

    setData(data: any[], renderFn: (item: Node, data: any, index: number) => void) {
        if (!this.scrollView || !this.itemPrefab || !this.scrollView.content) return;

        this.dataList = data;
        this.renderItemCb = renderFn;

        // 1. 假装很高：把 content 总高度撑成 1000 * itemHeight，让滚动条真实工作！
        const contentUI = this.scrollView.content.getComponent(UITransform)!;
        contentUI.height = data.length * this.itemHeight;

        // 2. 算出窗口里最多能看见几行，再多备 2 个缓冲节点
        const viewUI = this.scrollView.node.getComponent(UITransform)!;
        const needCount = Math.ceil(viewUI.height / this.itemHeight) + 2;

        // 3. 只创建这几个复用节点！
        while (this.poolItems.length < needCount) {
            const node = instantiate(this.itemPrefab);
            this.scrollView.content.addChild(node);
            this.poolItems.push(node);
        }

        // 4. 监听滚动事件
        this.scrollView.node.on(ScrollView.EventType.SCROLLING, this.onScrolling, this);
        this.lastStartIndex = -1;
        this.onScrolling(); // 立刻刷出第一屏
    }

    onScrolling() {
        if (!this.scrollView) return;

        const offsetY = Math.max(0, this.scrollView.getScrollOffset().y);
        const startIndex = Math.floor(offsetY / this.itemHeight);

        // 如果滚动幅度还没跨过新的一行，直接跳过，极度省性能！
        if (startIndex === this.lastStartIndex) return;
        this.lastStartIndex = startIndex;

        // 把有限的几个复用节点摆到当前可见位置，并更新数据
        for (let i = 0; i < this.poolItems.length; i++) {
            const dataIndex = startIndex + i;
            const item = this.poolItems[i];

            if (dataIndex >= this.dataList.length) {
                item.active = false;
                continue;
            }

            item.active = true;
            // content 锚点在顶部(0.5, 1)，所以第 dataIndex 行的中心 Y 为负值
            item.setPosition(0, -(dataIndex + 0.5) * this.itemHeight, 0);

            if (this.renderItemCb) {
                this.renderItemCb(item, this.dataList[dataIndex], dataIndex);
            }
        }
    }
}
