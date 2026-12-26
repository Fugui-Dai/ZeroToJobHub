import { _decorator, Component, Label } from 'cc';
import { AStar, GridPos } from './AStar';
const { ccclass, property } = _decorator;

@ccclass('AStarDemo')
export class AStarDemo extends Component {
    @property(Label)
    outputLabel: Label | null = null;

    start() {
        // 0 = 路，1 = 墙
        const map: number[][] = [
            [0, 0, 0, 1, 0, 0, 0],
            [0, 0, 0, 1, 0, 1, 0],
            [0, 0, 0, 1, 0, 1, 0],
            [0, 0, 0, 0, 0, 1, 0],
            [0, 0, 0, 1, 0, 0, 0],
        ];

        const startPos: GridPos = { x: 0, y: 0 }; // 左上角起点
        const endPos: GridPos = { x: 6, y: 0 };   // 右上角终点

        const path = AStar.findPath(map, startPos, endPos);
        console.log('找到的路线（共 ' + path.length + ' 步）：', path);

        // 把路线画成字符图打印出来！
        const pathSet = new Set(path.map((p) => `${p.x}_${p.y}`));
        let text = '';
        for (let y = 0; y < map.length; y++) {
            let line = '';
            for (let x = 0; x < map[0].length; x++) {
                if (x === startPos.x && y === startPos.y) line += 'S ';
                else if (x === endPos.x && y === endPos.y) line += 'E ';
                else if (map[y][x] === 1) line += '# ';
                else if (pathSet.has(`${x}_${y}`)) line += '* ';
                else line += '. ';
            }
            text += line + '\n';
        }

        console.log(text);
        if (this.outputLabel) {
            this.outputLabel.string = text;
        }
    }
}
