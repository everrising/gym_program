import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'you-will-never-guess'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///gym.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    LLM_PROVIDER = os.environ.get('LLM_PROVIDER') or 'openai'
    
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
    OPENAI_MODEL = os.environ.get('OPENAI_MODEL') or 'gpt-3.5-turbo'
    OPENAI_BASE_URL = os.environ.get('OPENAI_BASE_URL')
    
    QWEN_API_KEY = os.environ.get('QWEN_API_KEY')
    QWEN_MODEL = os.environ.get('QWEN_MODEL') or 'qwen-turbo'
    QWEN_BASE_URL = os.environ.get('QWEN_BASE_URL') or 'https://dashscope.aliyuncs.com/compatible-mode/v1'
    
    BAIDU_API_KEY = os.environ.get('BAIDU_API_KEY')
    BAIDU_SECRET_KEY = os.environ.get('BAIDU_SECRET_KEY')
    BAIDU_MODEL = os.environ.get('BAIDU_MODEL') or 'ernie-3.5'
    
    ZHIPU_API_KEY = os.environ.get('ZHIPU_API_KEY')
    ZHIPU_MODEL = os.environ.get('ZHIPU_MODEL') or 'glm-4'
    ZHIPU_BASE_URL = os.environ.get('ZHIPU_BASE_URL') or 'https://open.bigmodel.cn/api/paas/v4/'
    
    SCRAPE_DELAY = 2
    
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER') or 'uploads'
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024 
