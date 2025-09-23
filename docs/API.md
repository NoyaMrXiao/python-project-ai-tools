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
