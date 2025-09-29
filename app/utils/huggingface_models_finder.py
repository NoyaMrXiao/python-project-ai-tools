"""
Hugging Face 大模型查找工具 - 支持多种模型类别
"""
import requests
import json
import time
from typing import List, Dict, Any, Optional
import os
from huggingface_hub import HfApi, list_models

class HuggingFaceModelFinder:
    """Hugging Face 大模型查找器 - 支持多种模型类别"""
    
    def __init__(self):
        self.base_url = "https://huggingface.co/api"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
        self.hf_api = HfApi()
        
        # 支持的模型类别
        self.supported_categories = {
            'text-to-image': '文本生成图片',
            'text-generation': '文本生成',
            'text-classification': '文本分类',
            'question-answering': '问答系统',
            'summarization': '文本摘要',
            'translation': '机器翻译',
            'text2text-generation': '文本到文本生成',
            'automatic-speech-recognition': '语音识别',
            'text-to-speech': '文本转语音',
            'image-classification': '图像分类',
            'object-detection': '目标检测',
            'image-segmentation': '图像分割',
            'image-to-text': '图像转文本',
            'zero-shot-classification': '零样本分类',
            'feature-extraction': '特征提取',
            'fill-mask': '掩码填充',
            'token-classification': '标记分类',
            'conversational': '对话系统',
            'text-to-audio': '文本转音频',
            'audio-classification': '音频分类',
            'audio-to-audio': '音频到音频',
            'automatic-speech-recognition': '自动语音识别',
            'text-to-video': '文本转视频',
            'video-classification': '视频分类',
            'reinforcement-learning': '强化学习',
            'robotics': '机器人学',
            'other': '其他'
        }
    
    def search_models_by_category(self, 
                                category: str, 
                                limit: int = 100, 
                                min_downloads: int = 100,
                                sort_by: str = 'downloads') -> List[Dict[str, Any]]:
        """
        根据类别搜索模型
        
        Args:
            category: 模型类别 (如 'text-to-image', 'text-generation' 等)
            limit: 返回模型数量限制
            min_downloads: 最小下载量要求
            sort_by: 排序方式 ('downloads', 'likes', 'created_at')
        
        Returns:
            按下载量排序的模型列表
        """
        try:
            print(f"🔍 正在搜索 {self.supported_categories.get(category, category)} 模型...")
            
            # 使用 huggingface_hub 的 list_models 函数
            models = list_models(
                filter=category,
                limit=limit,
                sort=sort_by,
                direction=-1  # 降序
            )
            
            # 转换为字典列表并过滤
            model_list = []
            for model in models:
                model_dict = {
                    'id': model.id,
                    'downloads': model.downloads,
                    'likes': model.likes,
                    'created_at': model.created_at.isoformat() if model.created_at else None,
                    'tags': model.tags,
                    'pipeline_tag': model.pipeline_tag,
                    'library_name': model.library_name,
                    'private': model.private,
                    'author': model.author,
                    'card_data': model.card_data,
                    'safetensors': model.safetensors,
                    'gated': model.gated
                }
                
                # 过滤下载量
                if model_dict['downloads'] >= min_downloads:
                    model_list.append(model_dict)
            
            # 按下载量排序
            model_list.sort(key=lambda x: x['downloads'], reverse=True)
            
            print(f"✅ 找到 {len(model_list)} 个符合条件的模型")
            return model_list[:10]
            
        except Exception as e:
            print(f"❌ 搜索失败: {e}")
            return []
    
    def get_text_to_image_models(self, limit: int = 100, page: int = 0) -> List[Dict[str, Any]]:
        """获取 Text-to-Image 模型列表 (向后兼容)"""
        return self.search_models_by_category('text-to-image', limit)
    
    def get_model_details(self, model_id: str) -> Dict[str, Any]:
        """获取模型详细信息"""
        try:
            model_info = self.hf_api.model_info(model_id)
            return {
                'id': model_info.id,
                'downloads': model_info.downloads,
                'likes': model_info.likes,
                'created_at': model_info.created_at.isoformat() if model_info.created_at else None,
                'tags': model_info.tags,
                'pipeline_tag': model_info.pipeline_tag,
                'library_name': model_info.library_name,
                'private': model_info.private,
                'author': model_info.author,
                'card_data': model_info.card_data,
                'safetensors': model_info.safetensors,
                'gated': model_info.gated,
                'last_modified': model_info.last_modified.isoformat() if model_info.last_modified else None,
                'sha': model_info.sha,
                'siblings': [sibling.rfilename for sibling in model_info.siblings] if model_info.siblings else []
            }
        except Exception as e:
            print(f"❌ 获取模型详情失败 {model_id}: {e}")
            return {}
    
    def search_models_by_keyword(self, 
                                keyword: str, 
                                limit: int = 100, 
                                min_downloads: int = 100) -> List[Dict[str, Any]]:
        """
        根据关键词搜索模型
        
        Args:
            keyword: 搜索关键词
            limit: 返回模型数量限制
            min_downloads: 最小下载量要求
        
        Returns:
            按下载量排序的模型列表
        """
        try:
            print(f"🔍 正在搜索包含 '{keyword}' 的模型...")
            
            models = list_models(
                search=keyword,
                limit=limit,
                sort='downloads',
                direction=-1
            )
            
            # 转换为字典列表并过滤
            model_list = []
            for model in models:
                model_dict = {
                    'id': model.id,
                    'downloads': model.downloads,
                    'likes': model.likes,
                    'created_at': model.created_at.isoformat() if model.created_at else None,
                    'tags': model.tags,
                    'pipeline_tag': model.pipeline_tag,
                    'library_name': model.library_name,
                    'private': model.private,
                    'author': model.author,
                    'card_data': model.card_data,
                    'safetensors': model.safetensors,
                    'gated': model.gated
                }
                
                # 过滤下载量
                if model_dict['downloads'] >= min_downloads:
                    model_list.append(model_dict)
            
            # 按下载量排序
            model_list.sort(key=lambda x: x['downloads'], reverse=True)
            
            print(f"✅ 找到 {len(model_list)} 个符合条件的模型")
            return model_list[:10]
            
        except Exception as e:
            print(f"❌ 搜索失败: {e}")
            return []
    
    def filter_models_by_quality(self, models: List[Dict[str, Any]], 
                                min_downloads: int = 1000) -> List[Dict[str, Any]]:
        """根据质量过滤模型"""
        filtered_models = []
        
        for model in models:
            downloads = model.get('downloads', 0)
            if downloads >= min_downloads:
                filtered_models.append(model)
        
        # 按下载量排序
        filtered_models.sort(key=lambda x: x.get('downloads', 0), reverse=True)
        return filtered_models
    
    def get_top_models_by_category(self, 
                                 category: str, 
                                 top_n: int = 10, 
                                 min_downloads: int = 1000) -> List[Dict[str, Any]]:
        """
        获取指定类别的热门模型
        
        Args:
            category: 模型类别
            top_n: 返回前N个模型
            min_downloads: 最小下载量要求
        
        Returns:
            按下载量排序的前N个模型
        """
        models = self.search_models_by_category(category, limit=top_n*2, min_downloads=min_downloads)
        return models[:top_n]
    
    def get_all_categories(self) -> Dict[str, str]:
        """获取所有支持的模型类别"""
        return self.supported_categories.copy()
    
    def get_category_stats(self, category: str) -> Dict[str, Any]:
        """
        获取指定类别的统计信息
        
        Args:
            category: 模型类别
        
        Returns:
            包含统计信息的字典
        """
        models = self.search_models_by_category(category, limit=1000, min_downloads=1)
        
        if not models:
            return {'total_models': 0, 'total_downloads': 0, 'avg_downloads': 0}
        
        total_models = len(models)
        total_downloads = sum(model.get('downloads', 0) for model in models)
        avg_downloads = total_downloads / total_models if total_models > 0 else 0
        
        return {
            'total_models': total_models,
            'total_downloads': total_downloads,
            'avg_downloads': avg_downloads,
            'top_model': models[0] if models else None
        }
    
    def categorize_models(self, models: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """按类型分类模型"""
        categories = {
            'stable_diffusion': [],
            'dalle': [],
            'midjourney': [],
            'other': []
        }
        
        for model in models:
            model_id = model.get('id', '').lower()
            
            if 'stable-diffusion' in model_id or 'sd' in model_id:
                categories['stable_diffusion'].append(model)
            elif 'dalle' in model_id or 'dall-e' in model_id:
                categories['dalle'].append(model)
            elif 'midjourney' in model_id or 'mj' in model_id:
                categories['midjourney'].append(model)
            else:
                categories['other'].append(model)
        
        return categories
    
    def print_model_info(self, model: Dict[str, Any]):
        """打印模型信息"""
        model_id = model.get('id', 'Unknown')
        downloads = model.get('downloads', 0)
        likes = model.get('likes', 0)
        created_at = model.get('created_at', 'Unknown')
        tags = model.get('tags', [])
        
        print(f"\n📦 模型: {model_id}")
        print(f"   📥 下载量: {downloads:,}")
        print(f"   ❤️  点赞数: {likes}")
        print(f"   📅 创建时间: {created_at}")
        print(f"   🏷️  标签: {', '.join(tags[:5])}")
    
    def save_models_to_file(self, models: List[Dict[str, Any]], filename: str = "text_to_image_models.json"):
        """保存模型列表到文件"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(models, f, indent=2, ensure_ascii=False)
            print(f"💾 模型列表已保存到: {filename}")
        except Exception as e:
            print(f"❌ 保存文件失败: {e}")
    
    def search_models(self, 
                     category: str = 'text-to-image', 
                     max_models: int = 100, 
                     min_downloads: int = 1000):
        """
        搜索并显示模型
        
        Args:
            category: 模型类别
            max_models: 最大模型数量
            min_downloads: 最小下载量要求
        """
        print(f"🚀 开始搜索 Hugging Face {self.supported_categories.get(category, category)} 模型...")
        print(f"📊 最小下载量要求: {min_downloads:,}")
        print(f"📄 最大模型数量: {max_models}")
        
        # 搜索模型
        models = self.search_models_by_category(category, limit=max_models, min_downloads=min_downloads)
        models = models[:10]
        
        print(f"\n📈 总共找到 {len(models)} 个模型")
        
        # 显示前10个模型
        print(f"\n🏆 前10个热门模型:")
        for i, model in enumerate(models[:10], 1):
            print(f"\n{i}. {model['id']}")
            print(f"   📥 下载量: {model['downloads']:,}")
            print(f"   ❤️  点赞数: {model['likes']}")
            print(f"   🏷️  标签: {', '.join(model['tags'][:3])}")
        
        # 保存到文件
        filename = f"{category}_models.json"
        self.save_models_to_file(models, filename)
        
        return models

def main():
    """主函数 - 演示各种搜索功能"""
    finder = HuggingFaceModelFinder()
    
    print("🎨 Hugging Face 大模型查找工具")
    print("=" * 50)
    
    # 显示支持的类别
    print("\n📋 支持的模型类别:")
    categories = finder.get_all_categories()
    for key, value in list(categories.items())[:10]:  # 显示前10个
        print(f"  - {key}: {value}")
    print(f"  ... 还有 {len(categories) - 10} 个类别")
    
    # 搜索文本生成图片模型
    print("\n" + "="*50)
    print("🔍 搜索文本生成图片模型...")
    text_to_image_models = finder.search_models_by_category('text-to-image', limit=20, min_downloads=1000)
    
    # 搜索文本生成模型
    print("\n" + "="*50)
    print("🔍 搜索文本生成模型...")
    text_generation_models = finder.search_models_by_category('text-generation', limit=20, min_downloads=1000)
    
    # 搜索图像分类模型
    print("\n" + "="*50)
    print("🔍 搜索图像分类模型...")
    image_classification_models = finder.search_models_by_category('image-classification', limit=20, min_downloads=1000)
    
    # 显示统计信息
    print("\n" + "="*50)
    print("📊 各类别统计信息:")
    
    categories_to_check = ['text-to-image', 'text-generation', 'image-classification']
    for category in categories_to_check:
        stats = finder.get_category_stats(category)
        print(f"\n{finder.supported_categories.get(category, category)}:")
        print(f"  - 总模型数: {stats['total_models']}")
        print(f"  - 总下载量: {stats['total_downloads']:,}")
        print(f"  - 平均下载量: {stats['avg_downloads']:,.0f}")
        if stats['top_model']:
            print(f"  - 最热门模型: {stats['top_model']['id']}")
    
    print(f"\n🎉 搜索完成！")
    print("\n💡 提示:")
    print("- 各类别模型列表已保存到对应的JSON文件")
    print("- 您可以使用这些模型 ID 来替换当前代码中的模型")
    print("- 建议选择下载量高、评分好的模型")

if __name__ == "__main__":
    main()
