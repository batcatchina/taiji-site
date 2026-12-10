# taiji-site

taiji.zheng-he.top 站点源码 —— 太极模型数字讲解站与资产目录（K 层）。

## 部署现状（2026-12-11 核验）

- 线上生产环境由 Cloudflare Pages 项目 `taiji` 承载。
- Pages 项目未绑定 GitHub 仓库，历史生产部署类型为 `ad_hoc`（直接上传）。
- 向本仓库推送代码只负责源码留档，**不会自动更新线上网站**；上线须凭 Cloudflare 凭据执行 `npx wrangler pages deploy dist-taiji --project-name taiji --branch main`。
- 2026-12-11 全量比对：`dist-taiji/` 15 个文件中 14 个与线上逐字节一致，唯一差异为 `pop/index.html`（入口动画版 35785B）。已按此目录直传部署生产，线上 `/pop/` 核验为新版。2026-11-11「线上比仓库新增内容」的警告至此解除，但每次部署前仍应先做全量比对。
- 推荐流程：核对线上差异 → 本地检查 → 推送 GitHub → 预览部署验证 → 部署生产环境。
