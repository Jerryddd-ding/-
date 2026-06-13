# 小红书 PPT Chrome 工作流

这是一个「Chrome 插件前端 + 本地 FastAPI 后端 + Spider_XHS 适配层」的最小可运行方案。

## 功能

- 在 Chrome 插件里输入主题和受众
- 一键生成小红书标题、正文、标签
- 自动生成 6 张 1080x1440 轮播 PNG 配图
- 生成 `publish_payload.json`，用于后续发布
- 打开小红书创作者发布页
- 一键导入标题和正文到当前小红书发布页
- 复制本次生成图片路径，方便上传轮播图
- 通过 Spider_XHS 适配层确认发布
- 预留 Spider_XHS 采集和发布接口

## 目录

```text
backend/      FastAPI 后端
extension/    Chrome Manifest V3 插件
```

## 启动后端

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn app:app --host 127.0.0.1 --port 8765 --reload
```

浏览器访问：

```text
http://127.0.0.1:8765/health
```

看到 `ok: true` 就说明后端启动成功。

## 安装 Chrome 插件

1. 打开 Chrome
2. 访问 `chrome://extensions/`
3. 打开右上角「开发者模式」
4. 点击「加载已解压的扩展程序」
5. 选择本项目里的 `extension/` 文件夹

## 使用

1. 先启动后端
2. 点击 Chrome 右上角插件图标
3. 输入主题，例如 `PPT封面改造`
4. 点击「一键生成文案和配图」
5. 点击「打开小红书发布页」
6. 点击「一键导入到发布页」，插件会尽量自动填入标题和正文，并把图片路径复制到剪贴板
7. 手动上传生成目录里的图片
8. 最终发布前人工确认

如果导入失败，先确认当前标签页是小红书发布页，并等页面完全加载后再点一次「一键导入到发布页」。新版插件会主动注入填表脚本，不再依赖内容脚本提前加载。

生成文件默认保存在：

```text
backend/generated/
```

## 接入 Spider_XHS

先把 Spider_XHS 克隆到本机某个目录：

```bash
git clone https://github.com/cv-cat/Spider_XHS.git ~/Spider_XHS
cd ~/Spider_XHS
pip install -r requirements.txt
npm install
```

启动本后端时指定：

```bash
SPIDER_XHS_PATH=~/Spider_XHS python -m uvicorn app:app --host 127.0.0.1 --port 8765 --reload
```

然后可以调用：

```text
POST /xhs/search
POST /xhs/publish
```

注意：`/xhs/publish` 默认 `dry_run=true`，只检查发布数据。真的调用 Spider_XHS 发布前，请先确认账号、Cookie、图片和正文内容。

插件里有两个发布按钮：

- `检查发布数据`: 调用 `/xhs/publish` 的 dry-run，不会真的发布。
- `确认调用 Spider_XHS 发布`: 需要勾选确认框，并且后端已配置 `SPIDER_XHS_PATH` 与 Cookie。

如果没有配置 Spider_XHS，仍然可以使用「生成 + 导入到发布页」流程。

无法真发布的常见原因：

- 没有设置 `SPIDER_XHS_PATH`
- 没有安装 Spider_XHS 的 Python/Node 依赖
- Cookie 为空、过期或不是创作者平台登录态
- Spider_XHS 项目接口签名已失效

## 重要说明

小红书没有稳定公开发布 API。这个方案默认是「生成 + 辅助发布」，最终发布动作需要人工确认。请只使用自己的账号，遵守平台规则，不要批量骚扰、刷量或采集隐私内容。
