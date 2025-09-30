# AI工具集

一个基于深度学习的网页应用集合，提供多种AI功能，包括背景移除和文本生成图片。

## 功能特点

### 🖼️ 背景移除工具
- 🤖 **AI智能识别**: 使用先进的RMBG-1.4模型，精确识别主体和背景
- ⚡ **快速处理**: 几秒钟内完成背景移除，高效便捷
- 🎯 **高精度**: 保持图片细节，边缘处理自然流畅

### 🎨 文本生成图片
- 🎭 **多种艺术风格**: 支持写实、动漫、油画、水彩等多种风格
- 🎯 **高质量输出**: 可调节图片质量，支持超高质量生成
- 💡 **智能提示词**: 提供预设提示词，快速开始创作

### 🔊 文本转语音（TTS）
- 🗣️ **多模型支持**: 内置 MMS 中文、SpeechT5 等开源模型
- 🎚️ **可选音色与模型**: 根据场景选择合适发声与模型
- 🔁 **快速合成**: 输入文本即可生成音频，可下载播放

### 🔒 通用特性
- **隐私安全**: 图片仅用于处理，不会存储或泄露
- 📱 **响应式设计**: 支持桌面和移动设备
- 🚀 **现代化UI**: 简洁美观的用户界面

## 安装和运行

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 运行应用

#### 使用新的启动脚本（推荐）
```bash
./start_new.sh
```

#### 或直接运行
```bash
python run.py
```

### 3. 访问应用

打开浏览器访问: http://localhost:8080

## 使用方法

### 背景移除工具
1. 访问主页 (http://localhost:8080)
2. 点击上传区域或拖拽图片到指定区域
3. 选择要处理的图片文件（支持JPG、PNG、WEBP格式）
4. 点击"开始处理"按钮
5. 等待AI处理完成
6. 查看处理结果并下载

### 文本生成图片
1. 访问文本生成图片页面 (http://localhost:8080/text-to-image)
2. 在文本框中输入图片描述
3. 选择艺术风格和图片质量
4. 点击"生成图片"按钮
5. 等待AI生成完成
6. 查看生成结果并下载

### 文本转语音
1. 访问文本转语音页面 (http://localhost:8080/text-to-audio)
2. 输入要合成的文本
3. 可选：选择音色与模型
4. 点击"生成音频"按钮
5. 等待AI合成完成
6. 在线播放或下载音频

## 技术栈

- **后端**: Flask + Transformers + Diffusers
- **前端**: HTML5 + CSS3 + JavaScript
- **AI模型**: 
  - 背景移除: RMBG-1.4 (BriaAI)
  - 文本生成图片: Stable Diffusion v1.5
  - 文本转语音: MMS 中文 TTS、SpeechT5 多语言 TTS
- **图像处理**: PIL (Pillow)
- **架构模式**: 应用工厂 + 蓝图 + 分层架构

## API 概览

- **基础URL**: `http://localhost:8080/api`
- **背景移除**
  - `POST /upload`：上传图片并移除背景
- **文本生成图片**
  - `POST /generate-image`：根据 `prompt/style/quality/model` 生成图片
  - `GET /models/text-to-image`：获取热门文本生图模型列表
  - `GET /models/search`：按 `category/keyword` 搜索模型
  - `POST /models/load`：预加载指定模型以加速首次生成
  - `GET /models/loaded`：查看已缓存模型
- **文本转语音**
  - `POST /generate-audio`：根据 `text/voice/model` 生成音频
  - `GET /models/text-to-audio`：获取可用 TTS 模型
- **系统信息**
  - `GET /system-info`：查看运行时信息（依赖/设备等）

更多细节见 `docs/API.md` 与 `docs/BACKGROUND_REMOVAL_API.md`。

## 项目结构

```
ai-tools/
├── app/                    # 应用主目录
│   ├── config/            # 配置模块
│   ├── models/            # 模型管理
│   ├── services/          # 服务层
│   ├── api/               # API路由
│   ├── views/             # 页面路由
│   ├── utils/             # 工具模块
│   └── templates/         # 模板文件
├── tests/                 # 测试文件
├── docs/                  # 文档
├── run.py                 # 启动文件
└── start_new.sh           # 启动脚本
```

详细架构说明请参考 [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

## 注意事项

- 首次运行时会下载AI模型，请确保网络连接正常
- 文本生成图片可通过 `POST /api/models/load` 预加载模型，减少首图等待
- 支持的最大文件大小为16MB
- 建议使用现代浏览器以获得最佳体验

## 系统要求

- Python 3.8+
- 至少4GB内存
- 支持CUDA的GPU（可选，用于加速处理）
