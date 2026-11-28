// 衡 · MERIDIAN 参赛交付程序（Node 22，标准库）：
// 把 app/（纯静态站）与 screenshots/ 拷到输出目录，并用 kit 的 vendor 库生成 dossier.json。
// vendor/makefun-frontend.ts 不做任何改动——评分方要求 dossier 与其自带算法逐字节一致。
// 本地运行：mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { cpSync, existsSync, mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { buildDossier } from './vendor/makefun-frontend.ts';

const here = fileURLToPath(new URL('.', import.meta.url));
const out = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

mkdirSync(out, { recursive: true });
cpSync(join(here, 'app'), join(out, 'app'), { recursive: true });
mkdirSync(join(out, 'screenshots'), { recursive: true });
if (existsSync(join(here, 'screenshots'))) {
  cpSync(join(here, 'screenshots'), join(out, 'screenshots'), { recursive: true });
}

// 上限取自 kit 的 gate：截图 ≤4 张、单张 ≤256 KiB；app ≤993 条目、≤16 MiB。
writeFileSync(
  join(out, 'dossier.json'),
  buildDossier(out, {
    text_max_bytes: 163840,
    screenshots: { max: 4, max_bytes: 262144 },
    app_max_files: 993,
    app_max_bytes: 16777216,
  }),
);
