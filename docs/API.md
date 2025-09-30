# API文档

## 背景移除API

### POST /api/upload

上传图片并移除背景

**请求参数:**
- `file`: 图片文件 (multipart/form-data)

**响应:**
```json
{
  "success": true,
  "image": "data:image/png;base64,...",
  "filename": "no_background_uuid.png"
}
```

## 文本生成图片API

### POST /api/generate-image

根据文本描述生成图片

**请求参数:**
```json
{
  "prompt": "图片描述",
  "style": "realistic|anime|oil_painting|watercolor|digital_art|sketch",
  "quality": "standard|high|ultra"
}
```

**响应:**
```json
{
  "success": true,
  "image": "data:image/png;base64,..."
}
```

## SD-Turbo 文生图API

### POST /api/text-to-image

使用 SD-Turbo 模型根据文本描述生成图片（快速单步推理）

**请求参数:**
```json
{
  "prompt": "图片描述（必填）",
  "width": 512,
  "height": 512,
  "num_inference_steps": 1,
  "guidance_scale": 0.0,
  "seed": 42
}
```

**参数说明:**
- `prompt`: 图片描述文本（必填）
- `width`: 图片宽度，默认512
- `height`: 图片高度，默认512
- `num_inference_steps`: 推理步数，默认1（SD-Turbo推荐单步）
- `guidance_scale`: 引导强度，默认0.0（SD-Turbo不使用引导）
- `seed`: 随机种子，可选

**响应:**
```json
{
  "success": true,
  "data": {
    "success": true,
    "image": "data:image/png;base64,...",
    "device": "mps",
    "dtype": "torch.float16",
    "model": "stabilityai/sd-turbo"
  }
}
```

## SD-Turbo 图生图API

### POST /api/image-to-image

使用 SD-Turbo 模型根据输入图片和文本描述生成新图片

**请求方式1: multipart/form-data**
```
Content-Type: multipart/form-data

prompt: 图片描述
image: 图片文件
width: 512
height: 512
num_inference_steps: 2
strength: 0.5
guidance_scale: 0.0
seed: 42
```

**请求方式2: JSON (base64)**
```json
{
  "prompt": "图片描述（必填）",
  "image": "data:image/png;base64,...",
  "width": 512,
  "height": 512,
  "num_inference_steps": 2,
  "strength": 0.5,
  "guidance_scale": 0.0,
  "seed": 42
}
```

**参数说明:**
- `prompt`: 图片描述文本（必填）
- `image`: 输入图片（必填）- 文件上传或base64编码
- `width`: 输出图片宽度，默认512
- `height`: 输出图片高度，默认512
- `num_inference_steps`: 推理步数，默认2
- `strength`: 变换强度(0.0-1.0)，默认0.5
- `guidance_scale`: 引导强度，默认0.0
- `seed`: 随机种子，可选

**约束条件:**
- `num_inference_steps * strength >= 1.0`（SD-Turbo I2I要求）

**响应:**
```json
{
  "success": true,
  "data": {
    "success": true,
    "image": "data:image/png;base64,...",
    "device": "mps",
    "dtype": "torch.float16",
    "model": "stabilityai/sd-turbo"
  }
}
```

## 系统信息API

### GET /api/system-info

获取系统信息

**响应:**
```json
{
  "success": true,
  "device_info": {
    "gpu_name": "GPU名称",
    "gpu_memory": "显存容量"
  },
  "model_info": {
    "model_name": "模型名称",
    "model_author": "模型作者"
  }
}
```
