import { _decorator, Component, Node, Prefab, resources, instantiate } from 'cc';
const { ccclass, property } = _decorator;

@ccclass('UIManager')
export class UIManager extends Component {
    public static instance: UIManager | null = null;

    @property(Node)
    popupLayer: Node | null = null; // 放弹窗的层

    // 用 Map 缓存已经打开过的弹窗，避免重复加载
    private openedMap: Map<string, Node> = new Map();

    onLoad() {
        UIManager.instance = this;
    }

    // 打开一个放在 resources 里的弹窗 Prefab，如 'ui/ShopPanel'
    open(prefabPath: string) {
        if (!this.popupLayer) return;

        // 如果已经在内存里打开了，直接显示并提到最前面
        const existing = this.openedMap.get(prefabPath);
        if (existing) {
            existing.active = true;
            existing.setSiblingIndex(this.popupLayer.children.length - 1);
            return;
        }

        // 动态加载并挂载到 popupLayer
        resources.load(prefabPath, Prefab, (err, prefab) => {
            if (err) {
                console.error('弹窗加载失败：', prefabPath, err);
                return;
            }
            const panel = instantiate(prefab);
            this.popupLayer!.addChild(panel);
            this.openedMap.set(prefabPath, panel);
        });
    }

    // 关闭弹窗（destroyMode = true 表示彻底销毁省内存）
    close(prefabPath: string, destroyMode: boolean = false) {
        const panel = this.openedMap.get(prefabPath);
        if (!panel) return;

        if (destroyMode) {
            panel.destroy();
            this.openedMap.delete(prefabPath);
        } else {
            panel.active = false;
        }
    }
}
