# 应用网站

BestRAR 与 WordTree 共用这个 GitHub Pages 仓库。根目录 `index.html` 是应用入口，两款应用仍分别位于 `bestrar/` 和 `wordtree/`。

## 目录与维护

- `index.html`：两个 App 的介绍、支持及隐私入口。
- `assets/site.css`：全站共用的布局、排版和颜色；WordTree 仅通过 `.app-wordtree` 覆盖品牌色。
- `assets/analytics.js`：BestRAR 原有统计的唯一实现，仅 BestRAR 页面加载。根主页与 WordTree 不加载统计。
- `bestrar/`、`wordtree/`：各自的首页、隐私政策、用户协议、帮助内容及专属素材。
- `tools/check_site.py`：本地静态检查，不启动服务器、不运行浏览器或请求外部网站。

修改公共样式时只编辑 `assets/site.css`。应用说明及协议继续直接编辑对应 HTML；共用资源均使用相对路径，不需要框架、构建或 JavaScript 才能阅读页面。

BestRAR 已发布的 `*_files/style.css` 与 `*_files/hm.js` 保留为小型兼容入口，分别引用公共样式与统计实现。旧素材路径和 `bestrar/app-ads.txt` 保留，避免影响缓存页面或既有引用。WordTree 中复制来的旧 BestRAR 素材及重复资源已清理。

## GitHub Pages 地址

以下路径保持不变，尤其不要把已上线的 BestRAR 隐私政策改为目录首页或 JavaScript 跳转：

| 页面 | BestRAR | WordTree |
| --- | --- | --- |
| 首页 | `/bestrar/index.html` | `/wordtree/index.html` |
| 隐私政策 | `/bestrar/privacy.html` | `/wordtree/privacy.html` |
| 用户协议 | `/bestrar/terms.html` | `/wordtree/terms.html` |
| 支持 | `/bestrar/support.html` | `/wordtree/support.html` |

新主页位于 `/index.html`（域名根目录）。仓库包含 `.nojekyll`，所有页面都是完整的静态 HTML；沿用现有 GitHub Pages 发布方式即可，不需要新增构建工作流。发布范围需包含整个仓库，以便子页面访问根目录公共资源。

## 检查与预览

在仓库根目录执行：

```sh
python3 tools/check_site.py
git diff --check
```

检查覆盖页面、图片、脚本、样式、锚点、邮件地址、公共资源、BestRAR 原有页面与兼容资源路径，以及 WordTree 不加载统计的约束。

需要自行预览时，在根目录运行 `python3 -m http.server 8080`，然后打开 `http://localhost:8080/`。不要只单独上传某个 App 的子目录。
