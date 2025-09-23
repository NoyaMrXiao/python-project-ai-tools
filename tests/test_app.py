"""
应用测试
"""
import unittest
import os
import sys

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app


class TestApp(unittest.TestCase):
    """应用测试类"""
    
    def setUp(self):
        """测试前准备"""
        self.app = create_app('testing')
        self.client = self.app.test_client()
    
    def test_index_page(self):
        """测试主页"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('AI背景移除工具', response.get_data(as_text=True))
    
    def test_text_to_image_page(self):
        """测试文本生成图片页面"""
        response = self.client.get('/text-to-image')
        self.assertEqual(response.status_code, 200)
        self.assertIn('AI文本生成图片', response.get_data(as_text=True))
    
    def test_system_info_api(self):
        """测试系统信息API"""
        response = self.client.get('/api/system-info')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn('success', data)


if __name__ == '__main__':
    unittest.main()
