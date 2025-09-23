# 架构文档

## 项目结构

```
ai-tools/
├── app/                    # 应用主目录
│   ├── __init__.py        # 应用工厂
│   ├── config/            # 配置模块
│   │   └── __init__.py
│   ├── models/            # 模型管理
│   │   ├── __init__.py
│   │   ├── background_removal.py
│   │   └── text_to_image.py
│   ├── services/          # 服务层
│   │   ├── __init__.py
│   │   ├── background_removal_service.py
│   │   └── text_to_image_service.py
│   ├── api/               # API路由
│   │   ├── __init__.py
│   │   ├── background_removal.py
│   │   ├── text_to_image.py
│   │   └── system.py
│   ├── views/             # 页面路由
│   │   ├── __init__.py
│   │   └── pages.py
│   ├── utils/             # 工具模块
│   │   ├── __init__.py
│   │   ├── file_utils.py
│   │   └── response_utils.py
│   └── templates/         # 模板文件
│       ├── index.html
│       └── text_to_image.html
├── static/                # 静态文件
│   ├── css/
│   ├── js/
│   └── images/
├── tests/                 # 测试文件
│   ├── __init__.py
│   └── test_app.py
├── docs/                  # 文档
│   ├── API.md
│   └── ARCHITECTURE.md
├── uploads/               # 上传文件目录
├── output/                # 输出文件目录
├── run.py                 # 启动文件
├── start_new.sh           # 启动脚本
├── requirements.txt       # 依赖文件
├── env.example           # 环境配置示例
└── README.md             # 项目说明
```

## 架构设计

### 1. 应用工厂模式
- 使用Flask应用工厂模式，支持不同环境配置
- 配置与代码分离，便于部署和维护

### 2. 蓝图模式
- 使用Flask蓝图组织路由
- API和页面路由分离
- 便于模块化开发和维护

### 3. 分层架构
- **视图层**: 处理HTTP请求和响应
- **服务层**: 处理业务逻辑
- **模型层**: 管理AI模型和数据处理
- **工具层**: 提供通用工具函数

### 4. 配置管理
- 支持开发、测试、生产环境
- 环境变量配置
- 配置类继承机制

### 5. 错误处理
- 统一的错误响应格式
- 服务层异常处理
- API层错误码管理

## 开发规范

### 1. 代码组织
- 每个模块职责单一
- 使用类型提示
- 遵循PEP 8规范

### 2. 错误处理
- 使用统一的响应格式
- 记录详细错误日志
- 用户友好的错误信息

### 3. 测试
- 单元测试覆盖核心功能
- 集成测试验证API
- 测试环境独立配置
