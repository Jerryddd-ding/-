[README_使用说明.md](https://github.com/user-attachments/files/28913758/README_.md)
# 小红书 PPT Chrome 工作流

一个用于「PPT 内容方向」的小红书辅助发布工具。  
项目采用：

```text
Chrome 插件前端
  ↓
本地 FastAPI 后端
  ↓
Spider_XHS 适配层
  ↓
小红书采集 / 上传 / 发布
```

## 功能

- 一键生成小红书标题、正文、标签
- 自动生成 6 张 1080x1440 竖版轮播配图
- 生成 `publish_payload.json` 发布数据
- 打开小红书创作者发布页
- 一键导入标题和正文到发布页
- 复制图片路径，方便手动上传图片
- 可接入 Spider_XHS 进行采集和发布

> 注意：小红书没有稳定公开发布 API。本项目默认是「生成 + 辅助发布」，最终发布前建议人工确认。

## 目录结构

```text
xhs_ppt_chrome_workflow/
├── backend/              # FastAPI 后端
│   ├── app.py
│   ├── requirements.txt
│   └── services/
│       ├── content_workflow.py
│       └── spider_xhs_adapter.py
├── extension/            # Chrome 插件
│   ├── manifest.json
│   ├── popup.html
│   ├── popup.css
│   ├── popup.js
│   └── content_script.js
└── README.md
```

## 1. 启动后端

进入后端目录：

```bash
cd xhs_ppt_chrome_workflow/backend
```

创建虚拟环境：

```bash
python3 -m venv .venv
```

激活虚拟环境：

```bash
source .venv/bin/activate
```

安装依赖：

```bash
pip install -r requirements.txt
```

启动服务：

```bash
python -m uvicorn app:app --host 127.0.0.1 --port 8765 --reload
```

看到类似内容说明启动成功：

```text
Uvicorn running on http://127.0.0.1:8765
```

可以在浏览器打开：

```text
http://127.0.0.1:8765/health
```

如果显示 `ok: true`，后端正常。

## 2. 安装 Chrome 插件

1. 打开 Chrome
2. 地址栏输入：

```text
chrome://extensions/
```

3. 打开右上角「开发者模式」
4. 点击「加载已解压的扩展程序」
5. 选择项目里的：

```text
xhs_ppt_chrome_workflow/extension
```

安装成功后，Chrome 右上角会出现插件图标。

## 3. 一键生成文案和配图

1. 确保后端正在运行
2. 点击 Chrome 右上角插件图标
3. 输入主题，例如：

```text
PPT封面改造
```

4. 输入受众，例如：

```text
职场新人
```

5. 点击：

```text
一键生成文案和配图
```

生成内容包括：

- 标题
- 正文
- 标签
- 6 张轮播图
- 发布数据 JSON

生成文件保存在：

```text
xhs_ppt_chrome_workflow/backend/generated/
```

## 4. 一键导入到小红书发布页

1. 点击插件里的：

```text
打开小红书发布页
```

2. 等发布页面加载完成
3. 点击：

```text
一键导入到发布页
```

插件会尝试：

- 自动填入标题
- 自动填入正文
- 把生成图片路径复制到剪贴板

图片需要手动上传。原因是 Chrome 出于安全限制，不允许插件直接控制本地文件上传框。

## 5. 手动上传图片

生成图片位置类似：

```text
xhs_ppt_chrome_workflow/backend/generated/日期-主题/images/
```

里面会有：

```text
card-01.png
card-02.png
card-03.png
card-04.png
card-05.png
card-06.png
```

在小红书发布页手动选择这 6 张图片即可。

## 6. 接入 Spider_XHS 发布

如果你希望尝试调用 Spider_XHS 进行发布，需要先下载 Spider_XHS：

```bash
git clone https://github.com/cv-cat/Spider_XHS.git ~/Spider_XHS
```

安装 Spider_XHS 依赖：

```bash
cd ~/Spider_XHS
pip install -r requirements.txt
npm install
```

然后带上 `SPIDER_XHS_PATH` 启动后端：

```bash
cd xhs_ppt_chrome_workflow/backend
source .venv/bin/activate
SPIDER_XHS_PATH=~/Spider_XHS python -m uvicorn app:app --host 127.0.0.1 --port 8765 --reload
```

插件状态如果显示后端和发布已连接，说明 Spider_XHS 已识别。

## 7. 粘贴小红书 Cookie

1. 打开小红书创作者平台并登录：

```text
https://creator.xiaohongshu.com/
```

2. 打开开发者工具：

```text
Option + Command + I
```

3. 进入：

```text
Network / 网络
```

4. 刷新页面
5. 点一个 `creator.xiaohongshu.com` 请求
6. 找到 `Request Headers`
7. 复制 `cookie:` 后面的全部内容
8. 粘贴到插件的 `Cookie` 输入框

不要复制 `cookie:` 这几个字，只复制后面的值。

Cookie 等同登录凭证，请不要泄露给别人。

## 8. 发布按钮说明

插件里有两个发布相关按钮：

### 检查发布数据

只做 dry-run 检查，不会真正发布。

### 确认调用 Spider_XHS 发布

需要满足：

- 已配置 `SPIDER_XHS_PATH`
- 已安装 Spider_XHS 依赖
- 已粘贴有效 Cookie
- 已勾选确认发布
- 小红书接口当前可用

否则会发布失败。

## 9. 后端关闭后如何重新启动

每次重新使用前，运行：

```bash
cd xhs_ppt_chrome_workflow/backend
source .venv/bin/activate
python -m uvicorn app:app --host 127.0.0.1 --port 8765 --reload
```

如果要启用 Spider_XHS：

```bash
SPIDER_XHS_PATH=~/Spider_XHS python -m uvicorn app:app --host 127.0.0.1 --port 8765 --reload
```

## 10. 常见问题

### 终端一直输出日志正常吗？

正常。后端是一个持续运行的服务，终端会一直显示访问日志。  
想停止后端，按：

```text
Ctrl + C
```

### 提示 No module named 'apis'

说明 Spider_XHS 路径不对。  
`SPIDER_XHS_PATH` 必须指向 Spider_XHS 项目根目录，里面应该有：

```text
apis/
```

正确示例：

```bash
SPIDER_XHS_PATH=~/Spider_XHS python -m uvicorn app:app --host 127.0.0.1 --port 8765 --reload
```

### 无法自动上传图片

这是浏览器安全限制。Chrome 插件不能直接替用户选择本地文件。  
目前方案是自动生成图片并复制图片路径，你需要手动在发布页选择图片。

### 无法真正发布

常见原因：

- 没有配置 Spider_XHS
- Cookie 过期
- Cookie 不是创作者平台登录态
- Spider_XHS 依赖没装
- 小红书接口或签名规则变化

## 免责声明

本项目仅用于学习和个人效率工具测试。请遵守小红书平台规则，只操作自己的账号，不要进行批量骚扰、刷量、违规采集或其他违反平台规则的行为。
