const XLSX = require('xlsx');
const fs = require('fs');
const path = require('path');

const inputFile = path.join(__dirname, 'levels.xlsx');
const outJson = path.join(__dirname, '../assets/resources/config/levels.json');
const outDts = path.join(__dirname, '../assets/scripts/config/LevelConfig.ts');

// 1. 读取 Excel 第 1 张工作表，自动按表头转成 JSON 数组！
const wb = XLSX.readFile(inputFile);
const sheet = wb.Sheets[wb.SheetNames[0]];
const rows = XLSX.utils.sheet_to_json(sheet);

// 2. 自动创建输出目录并写入 levels.json
fs.mkdirSync(path.dirname(outJson), { recursive: true });
fs.writeFileSync(outJson, JSON.stringify(rows, null, 2), 'utf-8');

// 3. 顺手生成对应的 TypeScript interface（以后写代码自带智能提示！）
const firstRow = rows[0] || {};
const fields = Object.keys(firstRow)
    .map((key) => `    ${key}: ${typeof firstRow[key]};`)
    .join('\n');

const tsCode = `// 本文件由 excel-to-json.js 自动生成，请勿手动修改！\nexport interface LevelConfig {\n${fields}\n}\n`;
fs.mkdirSync(path.dirname(outDts), { recursive: true });
fs.writeFileSync(outDts, tsCode, 'utf-8');

console.log(`✅ 导表成功！共导出 ${rows.length} 行数据`);
