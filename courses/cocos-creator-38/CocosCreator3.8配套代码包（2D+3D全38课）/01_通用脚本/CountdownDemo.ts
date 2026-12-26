import { _decorator, Component, Label } from 'cc';
const { ccclass, property } = _decorator;

@ccclass('CountdownDemo')
export class CountdownDemo extends Component {
    @property(Label)
    tipLabel: Label | null = null;

    // 造一个“等待几秒”的小工具，返回一个 Promise（号牌）
    private waitSeconds(seconds: number): Promise<void> {
        return new Promise((resolve) => {
            this.scheduleOnce(() => {
                resolve(); // 时间到！叫号“做好了！”
            }, seconds);
        });
    }

    // 注意函数前面加了 async，里面才能用 await！
    async start() {
        await this.showAndWait('3', 1);
        await this.showAndWait('2', 1);
        await this.showAndWait('1', 1);
        await this.showAndWait('GO!', 0.5);

        if (this.tipLabel) this.tipLabel.string = '';
        console.log('正式开始游戏！');
    }

    private async showAndWait(text: string, sec: number) {
        if (this.tipLabel) this.tipLabel.string = text;
        await this.waitSeconds(sec);
    }
}
