# hk-mark · 澳彩预测页（加密版）

在线地址：https://zhubo-zb.github.io/hk-mark/

## 访问方式
页面是加密的：打开后要输访问密码，输对才会解密出内容。
密码存在仓库的 Actions Secrets（`PAGE_PASS`）里，公开的仓库代码里看不到。

## 改密码
Settings → Secrets and variables → Actions → `PAGE_PASS` → Update secret。
改完在 Actions 里点一次 `Run workflow`，页面就会用新密码重新加密。

## 每日自动更新
`.github/workflows/daily.yml`：每天 21:40、23:10（北京时间）自动抓开奖 → 重算各档 → 拼页 →
（用 `PAGE_PASS` 加密）→ 只提交加密后的 `index.html`。明文页面生成完即删，不进仓库。

## 目录
- `daily.py` 流水线入口
- `lockpage.py` 加密（AES-256-GCM + PBKDF2）
- `lock_tpl.html` 密码框页面模板
- `index.html` 线上页面（加密后的密文）
