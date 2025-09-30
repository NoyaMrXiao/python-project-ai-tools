# 背景移除API文档

## 概述

背景移除API提供基于AI模型的图片背景移除功能，支持多种图片格式，使用RMBG-1.4模型进行高质量的背景分割。

## 基础信息

- **基础URL**: `/api`
- **内容类型**: `multipart/form-data` (文件上传)
- **响应格式**: JSON

## API端点

### 1. 上传图片并移除背景

**端点**: `POST /api/upload`

**描述**: 上传图片文件，自动移除背景并返回处理后的图片

#### 请求参数

| 参数名 | 类型 | 必需 | 描述 |
|--------|------|------|------|
| file | File | 是 | 要处理的图片文件 |

#### 支持的文件格式

- PNG (.png)
- JPEG (.jpg, .jpeg)
- GIF (.gif)
- WebP (.webp)

#### 请求示例

```bash
curl -X POST \
  http://localhost:5000/api/upload \
  -F "file=@/path/to/your/image.jpg"
```

#### 响应格式

**成功响应 (200)**:
```json
{
  "success": true,
  "message": "操作成功",
  "image": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA...",
  "filename": "no_background_12345678-1234-1234-1234-123456789abc.png"
}
```

**错误响应 (400/500)**:
```json
{
  "success": false,
  "error": "错误信息",
  "error_code": 400
}
```

#### 响应字段说明

| 字段名 | 类型 | 描述 |
|--------|------|------|
| success | Boolean | 操作是否成功 |
| message | String | 成功消息 |
| image | String | Base64编码的处理后图片数据 |
| filename | String | 生成的文件名（包含唯一ID） |
| error | String | 错误信息（仅在失败时） |
| error_code | Integer | 错误代码（仅在失败时） |

#### 可能的错误

| 错误代码 | 错误信息 | 描述 |
|----------|----------|------|
| 400 | 没有选择文件 | 请求中没有包含文件 |
| 400 | 不支持的文件格式 | 文件格式不在支持列表中 |
| 500 | 处理图片时出错 | 模型处理过程中发生错误 |

### 2. 获取系统信息

**端点**: `GET /api/system-info`

**描述**: 获取当前系统的设备信息和模型信息

#### 请求示例

```bash
curl -X GET http://localhost:5000/api/system-info
```

#### 响应格式

**成功响应 (200)**:
```json
{
  "success": true,
  "message": "操作成功",
  "device_info": {
    "device": "NVIDIA GeForce RTX 3080",
    "device_type": "CUDA",
    "cuda_available": true,
    "mps_available": false,
    "gpu_name": "NVIDIA GeForce RTX 3080",
    "gpu_memory": "10.0 GB"
  },
  "model_info": {
    "model_name": "RMBG-1.4",
    "model_author": "BriaAI",
    "model_type": "Image Segmentation",
    "model_description": "High-quality background removal model"
  }
}
```

#### 响应字段说明

**device_info 字段**:
| 字段名 | 类型 | 描述 |
|--------|------|------|
| device | String | 设备名称 |
| device_type | String | 设备类型 (CUDA/CPU) |
| cuda_available | Boolean | CUDA是否可用 |
| mps_available | Boolean | MPS是否可用 (Apple Silicon) |
| gpu_name | String | GPU名称 |
| gpu_memory | String | GPU内存信息 |

**model_info 字段**:
| 字段名 | 类型 | 描述 |
|--------|------|------|
| model_name | String | 模型名称 |
| model_author | String | 模型作者 |
| model_type | String | 模型类型 |
| model_description | String | 模型描述 |

## 技术细节

### 模型信息

- **模型名称**: RMBG-1.4
- **模型作者**: BriaAI
- **模型类型**: 图像分割
- **支持设备**: CUDA GPU, Apple Silicon (MPS), CPU

### 处理流程

1. **文件验证**: 检查文件格式是否支持
2. **图片预处理**: 将RGBA模式转换为RGB模式
3. **模型推理**: 使用RMBG-1.4模型进行背景分割
4. **结果处理**: 将处理后的图片转换为Base64格式
5. **响应返回**: 返回处理结果和唯一文件名

### 性能考虑

- **首次加载**: 模型首次加载可能需要较长时间
- **内存使用**: 建议至少4GB可用内存
- **GPU加速**: 支持CUDA和MPS加速，显著提升处理速度
- **文件大小**: 建议上传文件不超过50MB

## 使用示例

### JavaScript (前端)

```javascript
// 上传文件并处理
async function removeBackground(file) {
    const formData = new FormData();
    formData.append('file', file);
    
    try {
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success) {
            // 显示处理后的图片
            const img = document.createElement('img');
            img.src = result.image;
            document.body.appendChild(img);
        } else {
            console.error('处理失败:', result.error);
        }
    } catch (error) {
        console.error('请求失败:', error);
    }
}
```

### Python (客户端)

```python
import requests

def remove_background(image_path):
    url = 'http://localhost:5000/api/upload'
    
    with open(image_path, 'rb') as f:
        files = {'file': f}
        response = requests.post(url, files=files)
    
    if response.status_code == 200:
        result = response.json()
        if result['success']:
            # 保存处理后的图片
            import base64
            image_data = result['image'].split(',')[1]  # 移除data:image/png;base64,前缀
            with open('output.png', 'wb') as f:
                f.write(base64.b64decode(image_data))
            print(f"处理完成，保存为: {result['filename']}")
        else:
            print(f"处理失败: {result['error']}")
    else:
        print(f"请求失败: {response.status_code}")
```

## 注意事项

1. **文件大小限制**: 建议上传文件不超过50MB
2. **处理时间**: 处理时间取决于图片大小和设备性能
3. **模型加载**: 首次使用时需要下载模型，可能需要较长时间
4. **内存要求**: 建议系统至少4GB可用内存
5. **网络连接**: 首次使用需要网络连接下载模型

## 错误处理

API使用标准的HTTP状态码和JSON错误响应格式。客户端应该检查响应的`success`字段来确定操作是否成功，并相应地处理错误信息。

## 更新日志

- **v1.0.0**: 初始版本，支持基本的背景移除功能
- 支持多种图片格式
- 集成RMBG-1.4模型
- 支持GPU加速
- 提供系统信息查询接口
