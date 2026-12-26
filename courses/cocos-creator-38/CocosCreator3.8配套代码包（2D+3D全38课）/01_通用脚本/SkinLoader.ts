import { _decorator, Component, Sprite, SpriteFrame, resources } from 'cc';
const { ccclass, property } = _decorator;

@ccclass('SkinLoader')
export class SkinLoader extends Component {
    @property(Sprite)
    targetSprite: Sprite | null = null;

    start() {
        // ⚠️ 两个经典避坑点：
        // 1. 路径是相对于 resources 文件夹的，【不要写 .png 后缀】！
        // 2. 加载图片贴图（SpriteFrame）时，路径末尾加上 /spriteFrame 最稳妥！
        resources.load('skins/gold_apple/spriteFrame', SpriteFrame, (err, spriteFrame) => {
            if (err) {
                console.error('加载失败：', err);
                return;
            }
            // 引用计数 +1（告诉引擎：“我正在用这张图，先别回收它！”）
            spriteFrame.addRef();

            if (this.targetSprite) {
                this.targetSprite.spriteFrame = spriteFrame;
            }
        });
    }
}
