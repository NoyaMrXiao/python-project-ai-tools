"""
页面路由
"""
from flask import render_template
from . import main_bp


@main_bp.route('/')
def index():
    """主页面 - 背景移除工具"""
    return render_template('index.html')


@main_bp.route('/text-to-image')
def text_to_image():
    """文本生成图片页面"""
    return render_template('text_to_image.html')


@main_bp.route('/text-to-audio')
def text_to_audio():
    """文本转语音页面"""
    return render_template('text_to_audio.html')
