import os
import json
import base64
from config import Config

def get_llm_client():
    provider = Config.LLM_PROVIDER.lower()
    
    if provider == 'openai':
        return OpenAIClient()
    elif provider == 'qwen':
        return QwenClient()
    elif provider == 'baidu':
        return BaiduClient()
    elif provider == 'zhipu':
        return ZhipuClient()
    else:
        return OpenAIClient()


class BaseLLMClient:
    def __init__(self):
        self.available = False
        self._check_availability()
    
    def _check_availability(self):
        raise NotImplementedError
    
    def chat(self, messages, model=None, temperature=0.7, max_tokens=2000):
        raise NotImplementedError
    
    def generate_text(self, system_prompt, user_prompt, temperature=0.7, max_tokens=2000):
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        return self.chat(messages, temperature=temperature, max_tokens=max_tokens)
    
    def analyze_image(self, image_path, prompt, exercise_type=''):
        raise NotImplementedError


class OpenAIClient(BaseLLMClient):
    def __init__(self):
        self.client = None
        self.model = Config.OPENAI_MODEL
        super().__init__()
    
    def _check_availability(self):
        if Config.OPENAI_API_KEY:
            try:
                from openai import OpenAI
                kwargs = {'api_key': Config.OPENAI_API_KEY}
                if Config.OPENAI_BASE_URL:
                    kwargs['base_url'] = Config.OPENAI_BASE_URL
                self.client = OpenAI(**kwargs)
                self.available = True
            except ImportError:
                self.available = False
        else:
            self.available = False
    
    def chat(self, messages, model=None, temperature=0.7, max_tokens=2000):
        if not self.available:
            return None
        
        try:
            response = self.client.chat.completions.create(
                model=model or self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"OpenAI chat error: {e}")
            return None
    
    def analyze_image(self, image_path, prompt, exercise_type=''):
        if not self.available:
            return None
        
        try:
            with open(image_path, 'rb') as image_file:
                base64_image = base64.b64encode(image_file.read()).decode('utf-8')
            
            messages = [
                {"role": "system", "content": "你是一位专业的健身教练，拥有丰富的运动生理学知识和实践经验。"},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ]
            
            return self.chat(messages, max_tokens=1000)
        except Exception as e:
            print(f"OpenAI image analysis error: {e}")
            return None


class QwenClient(BaseLLMClient):
    def __init__(self):
        self.client = None
        self.model = Config.QWEN_MODEL
        super().__init__()
    
    def _check_availability(self):
        if Config.QWEN_API_KEY:
            try:
                from openai import OpenAI
                self.client = OpenAI(
                    api_key=Config.QWEN_API_KEY,
                    base_url=Config.QWEN_BASE_URL
                )
                self.available = True
            except ImportError:
                self.available = False
        else:
            self.available = False
    
    def chat(self, messages, model=None, temperature=0.7, max_tokens=2000):
        if not self.available:
            return None
        
        try:
            response = self.client.chat.completions.create(
                model=model or self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Qwen chat error: {e}")
            return None
    
    def analyze_image(self, image_path, prompt, exercise_type=''):
        if not self.available:
            return None
        
        try:
            with open(image_path, 'rb') as image_file:
                base64_image = base64.b64encode(image_file.read()).decode('utf-8')
            
            messages = [
                {"role": "system", "content": "你是一位专业的健身教练，拥有丰富的运动生理学知识和实践经验。"},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ]
            
            return self.chat(messages, max_tokens=1000)
        except Exception as e:
            print(f"Qwen image analysis error: {e}")
            return None


class ZhipuClient(BaseLLMClient):
    def __init__(self):
        self.client = None
        self.model = Config.ZHIPU_MODEL
        super().__init__()
    
    def _check_availability(self):
        if Config.ZHIPU_API_KEY:
            try:
                from openai import OpenAI
                self.client = OpenAI(
                    api_key=Config.ZHIPU_API_KEY,
                    base_url=Config.ZHIPU_BASE_URL
                )
                self.available = True
            except ImportError:
                self.available = False
        else:
            self.available = False
    
    def chat(self, messages, model=None, temperature=0.7, max_tokens=2000):
        if not self.available:
            return None
        
        try:
            response = self.client.chat.completions.create(
                model=model or self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Zhipu chat error: {e}")
            return None
    
    def analyze_image(self, image_path, prompt, exercise_type=''):
        if not self.available:
            return None
        
        try:
            with open(image_path, 'rb') as image_file:
                base64_image = base64.b64encode(image_file.read()).decode('utf-8')
            
            messages = [
                {"role": "system", "content": "你是一位专业的健身教练，拥有丰富的运动生理学知识和实践经验。"},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ]
            
            return self.chat(messages, max_tokens=1000)
        except Exception as e:
            print(f"Zhipu image analysis error: {e}")
            return None


class BaiduClient(BaseLLMClient):
    def __init__(self):
        self.access_token = None
        self.model = Config.BAIDU_MODEL
        super().__init__()
    
    def _check_availability(self):
        if Config.BAIDU_API_KEY and Config.BAIDU_SECRET_KEY:
            self._get_access_token()
            self.available = self.access_token is not None
        else:
            self.available = False
    
    def _get_access_token(self):
        import requests
        try:
            url = "https://aip.baidubce.com/oauth/2.0/token"
            params = {
                'grant_type': 'client_credentials',
                'client_id': Config.BAIDU_API_KEY,
                'client_secret': Config.BAIDU_SECRET_KEY
            }
            response = requests.post(url, params=params)
            result = response.json()
            self.access_token = result.get('access_token')
        except Exception as e:
            print(f"Baidu access token error: {e}")
            self.access_token = None
    
    def chat(self, messages, model=None, temperature=0.7, max_tokens=2000):
        if not self.available or not self.access_token:
            return None
        
        import requests
        try:
            model_map = {
                'ernie-3.5': 'ernie-3.5-8k',
                'ernie-4.0': 'ernie-4.0-8k',
                'ernie-speed': 'ernie-speed-128k'
            }
            endpoint = model_map.get(model or self.model, 'ernie-3.5-8k')
            
            url = f"https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat/{endpoint}?access_token={self.access_token}"
            
            payload = {
                'messages': messages,
                'temperature': temperature,
                'max_output_tokens': max_tokens
            }
            
            response = requests.post(url, json=payload)
            result = response.json()
            
            return result.get('result')
        except Exception as e:
            print(f"Baidu chat error: {e}")
            return None
    
    def analyze_image(self, image_path, prompt, exercise_type=''):
        if not self.available or not self.access_token:
            return None
        
        import requests
        try:
            with open(image_path, 'rb') as image_file:
                base64_image = base64.b64encode(image_file.read()).decode('utf-8')
            
            url = f"https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat/ernie-3.5-8k?access_token={self.access_token}"
            
            messages = [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    ]
                }
            ]
            
            payload = {
                'messages': messages,
                'temperature': 0.7,
                'max_output_tokens': 1000
            }
            
            response = requests.post(url, json=payload)
            result = response.json()
            
            return result.get('result')
        except Exception as e:
            print(f"Baidu image analysis error: {e}")
            return None


_llm_client = None

def get_client():
    global _llm_client
    if _llm_client is None:
        _llm_client = get_llm_client()
    return _llm_client


def generate_workout_plan(user_profile):
    client = get_client()
    
    if not client.available:
        return _generate_fallback_plan(user_profile)
    
    bmi = user_profile.get_bmi()
    bmi_status = _get_bmi_status(bmi)
    
    prompt = f"""
你是一位专业的健身教练和运动生理学家。请根据以下用户信息，制定一份详细、科学的个性化健身计划。

用户信息：
- 姓名：{user_profile.name or '未提供'}
- 年龄：{user_profile.age or '未提供'}岁
- 性别：{user_profile.gender or '未提供'}
- 身高：{user_profile.height or '未提供'}cm
- 体重：{user_profile.weight or '未提供'}kg
- BMI：{bmi if bmi else '未计算'} ({bmi_status})
- 健身水平：{user_profile.fitness_level or '未提供'}
- 健身目标：{user_profile.goals or '未提供'}
- 可用器材：{user_profile.available_equipment or '未提供'}
- 健康状况/限制：{user_profile.health_conditions or '无特殊状况'}
- 期望锻炼频率：{user_profile.workout_frequency or '未提供'}

请制定一份详细的健身计划，包括以下内容：
1. 健康分析和风险提示
2. 目标设定建议
3. 每周锻炼计划（具体到每天的训练内容）
4. 每个锻炼动作的详细说明（组数、次数、休息时间）
5. 饮食和营养建议
6. 恢复和休息建议
7. 安全注意事项

请用中文回复，格式清晰，内容详细。
"""
    
    system_prompt = "你是一位专业的健身教练，拥有丰富的运动生理学知识和实践经验。"
    result = client.generate_text(system_prompt, prompt, max_tokens=2000)
    
    if result:
        return result
    return _generate_fallback_plan(user_profile)


def _get_bmi_status(bmi):
    if not bmi:
        return "未知"
    if bmi < 18.5:
        return "体重偏轻"
    elif bmi < 24:
        return "体重正常"
    elif bmi < 28:
        return "体重偏重"
    else:
        return "肥胖"


def _generate_fallback_plan(user_profile):
    bmi = user_profile.get_bmi()
    bmi_status = _get_bmi_status(bmi)
    
    return f"""
## 个性化健身计划（基础版）

### 1. 基本信息分析
- 年龄：{user_profile.age or '未提供'}岁
- 性别：{user_profile.gender or '未提供'}
- BMI：{bmi if bmi else '未计算'} ({bmi_status})
- 健身水平：{user_profile.fitness_level or '未提供'}
- 健身目标：{user_profile.goals or '未提供'}

### 2. 一般建议

#### 热身运动（每次训练前）
- 轻度有氧运动（慢跑、跳绳或开合跳）：5-10分钟
- 动态拉伸：针对即将训练的肌肉群

#### 冷却运动（每次训练后）
- 静态拉伸：每个动作保持20-30秒
- 轻度有氧运动：2-5分钟

### 3. 建议的锻炼频率
根据您的情况，建议每周锻炼3-5天，每天30-60分钟。

### 4. 基础训练计划

#### 周一：上肢训练
1. 俯卧撑：3组，每组8-15次
2. 哑铃弯举：3组，每组10-12次
3. 哑铃肩推：3组，每组10-12次
4. 俯身划船：3组，每组10-12次

#### 周三：下肢训练
1. 深蹲：3组，每组10-15次
2. 弓步蹲：3组，每组每侧10-12次
3. 小腿提踵：3组，每组15-20次
4. 臀桥：3组，每组10-15次

#### 周五：核心和全身训练
1. 平板支撑：3组，每组20-60秒
2. 卷腹：3组，每组15-20次
3. 超人式：3组，每组每侧10次
4. 开合跳：3组，每组30秒

### 5. 饮食建议
- 保持充足的水分摄入，每天2-3升
- 均衡饮食：蛋白质（鸡胸肉、鱼、蛋、豆制品）、碳水化合物（全谷物、蔬果）、健康脂肪（坚果、橄榄油）
- 控制糖分和加工食品摄入

### 6. 安全注意事项
- 循序渐进，不要过度训练
- 如感到疼痛或不适，请立即停止
- 保证充足的休息和睡眠（每晚7-9小时）
- 如果有健康问题，请咨询医生后再开始锻炼

---
注意：这是基础版计划。如需更个性化的专业计划，请配置大模型API密钥启用AI智能计划生成功能。
"""


def evaluate_exercise_difficulty(user_profile, exercise):
    client = get_client()
    
    if not client.available:
        return _generate_fallback_evaluation(user_profile, exercise)
    
    bmi = user_profile.get_bmi()
    bmi_status = _get_bmi_status(bmi)
    
    prompt = f"""
你是一位专业的健身教练和运动生理学家。请根据以下用户信息和锻炼动作信息，评估该动作的难度以及对该用户的推荐程度。

用户信息：
- 姓名：{user_profile.name or '未提供'}
- 年龄：{user_profile.age or '未提供'}岁
- 性别：{user_profile.gender or '未提供'}
- 身高：{user_profile.height or '未提供'}cm
- 体重：{user_profile.weight or '未提供'}kg
- BMI：{bmi if bmi else '未计算'} ({bmi_status})
- 健身水平：{user_profile.fitness_level or '未提供'}
- 健身目标：{user_profile.goals or '未提供'}
- 可用器材：{user_profile.available_equipment or '未提供'}
- 健康状况/限制：{user_profile.health_conditions or '无特殊状况'}
- 期望锻炼频率：{user_profile.workout_frequency or '未提供'}

锻炼动作信息：
- 动作名称：{exercise.name}
- 英文名称：{exercise.english_name or '未提供'}
- 难度等级：{exercise.difficulty or '未提供'}
- 所需器材：{exercise.equipment or '未提供'}
- 动作描述：{exercise.description or '未提供'}
- 动作步骤：{exercise.steps or '未提供'}
- 技巧提示：{exercise.tips or '未提供'}

请以JSON格式返回以下评估结果（不要包含其他文字，只返回JSON）：
{{
    "difficulty_score": 1.0-5.0之间的浮点数,
    "recommendation_score": 1.0-5.0之间的浮点数,
    "difficulty_explanation": "解释为什么给出这个难度评分的简短文字（中文）",
    "recommendation_explanation": "解释为什么给出这个推荐评分的简短文字（中文）"
}}

评分标准：
- 1.0-2.0: 非常简单/强烈不推荐
- 2.0-3.0: 比较简单/不推荐
- 3.0-4.0: 中等难度/一般推荐
- 4.0-5.0: 比较困难/强烈推荐

注意：评估难度时要考虑用户的健身水平和身体状况，评估推荐程度时要考虑用户的健身目标和可用器材。
"""
    
    system_prompt = "你是一位专业的健身教练，拥有丰富的运动生理学知识和实践经验。请严格按照JSON格式返回评估结果。"
    result = client.generate_text(system_prompt, prompt, max_tokens=500)
    
    if result:
        try:
            json_start = result.find('{')
            json_end = result.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                json_str = result[json_start:json_end]
                parsed = json.loads(json_str)
                return {
                    'difficulty_score': float(parsed.get('difficulty_score', 3.0)),
                    'recommendation_score': float(parsed.get('recommendation_score', 3.0)),
                    'difficulty_explanation': parsed.get('difficulty_explanation', '根据动作难度评估'),
                    'recommendation_explanation': parsed.get('recommendation_explanation', '根据用户情况推荐')
                }
        except Exception as e:
            print(f"AI evaluation parse error: {e}")
    
    return _generate_fallback_evaluation(user_profile, exercise)


def _generate_fallback_evaluation(user_profile, exercise):
    explanations = []
    rec_explanations = []
    
    base_difficulty = {
        'beginner': 2.0,
        'intermediate': 3.5,
        'advanced': 4.5
    }.get(exercise.difficulty, 3.0)
    
    difficulty_score = base_difficulty
    explanations.append(f"动作基础难度：{base_difficulty:.1f}星")
    
    fitness_level_factor = 1.0
    if user_profile.fitness_level:
        if user_profile.fitness_level == 'beginner':
            fitness_level_factor = 1.3
            explanations.append("您是初学者，难度+30%")
        elif user_profile.fitness_level == 'intermediate':
            fitness_level_factor = 1.0
            explanations.append("您是中级健身者，难度不变")
        elif user_profile.fitness_level == 'advanced':
            fitness_level_factor = 0.7
            explanations.append("您是高级健身者，难度-30%")
    
    difficulty_score = difficulty_score * fitness_level_factor
    
    if user_profile.age:
        if user_profile.age < 18:
            difficulty_score *= 1.1
            explanations.append("年龄较小，难度+10%")
        elif user_profile.age > 50:
            difficulty_score *= 1.15
            explanations.append("年龄较大，难度+15%")
        elif user_profile.age > 65:
            difficulty_score *= 1.2
            explanations.append("年龄较大，难度+20%")
    
    bmi = user_profile.get_bmi()
    if bmi:
        if bmi < 18.5:
            difficulty_score *= 1.1
            explanations.append("体重偏轻，难度+10%")
        elif bmi >= 28:
            difficulty_score *= 1.2
            explanations.append("体重偏重，难度+20%")
        elif bmi >= 24:
            difficulty_score *= 1.1
            explanations.append("体重略重，难度+10%")
    
    equipment_available = True
    if exercise.equipment and user_profile.available_equipment:
        exercise_equipment = str(exercise.equipment).lower()
        user_equipment = str(user_profile.available_equipment).lower()
        
        required_items = []
        if '哑铃' in exercise_equipment or 'dumbbell' in exercise_equipment:
            required_items.append('哑铃')
        if '杠铃' in exercise_equipment or 'barbell' in exercise_equipment:
            required_items.append('杠铃')
        if '跑步机' in exercise_equipment or 'treadmill' in exercise_equipment:
            required_items.append('跑步机')
        if '单杠' in exercise_equipment or 'pull-up' in exercise_equipment:
            required_items.append('单杠')
        if '双杠' in exercise_equipment:
            required_items.append('双杠')
        
        missing_items = []
        for item in required_items:
            if item not in user_equipment:
                missing_items.append(item)
        
        if missing_items:
            equipment_available = False
            difficulty_score *= 1.25
            explanations.append(f"缺少器材：{', '.join(missing_items)}，难度+25%")
    
    if user_profile.health_conditions and len(str(user_profile.health_conditions).strip()) > 0:
        difficulty_score *= 1.15
        explanations.append("有健康限制，难度+15%")
    
    difficulty_score = min(5.0, max(1.0, difficulty_score))
    
    recommendation_score = 3.0
    
    if user_profile.goals:
        goals = str(user_profile.goals).lower()
        
        exercise_difficulty_level = exercise.difficulty or 'intermediate'
        
        if 'muscle' in goals or 'gain' in goals or '增肌' in goals:
            if exercise_difficulty_level in ['intermediate', 'advanced']:
                recommendation_score = 4.5
                rec_explanations.append("增肌目标适合中高级难度动作，推荐度+1.5星")
            else:
                recommendation_score = 4.0
                rec_explanations.append("增肌目标适合力量训练，推荐度+1.0星")
        
        elif 'weight' in goals or 'loss' in goals or '减脂' in goals:
            recommendation_score = 4.0
            rec_explanations.append("减脂目标适合各类训练，推荐度+1.0星")
        
        elif 'strength' in goals or '力量' in goals:
            if exercise_difficulty_level == 'advanced':
                recommendation_score = 4.8
                rec_explanations.append("力量目标适合高级难度动作，推荐度+1.8星")
            elif exercise_difficulty_level == 'intermediate':
                recommendation_score = 4.2
                rec_explanations.append("力量目标适合中高级难度动作，推荐度+1.2星")
            else:
                recommendation_score = 3.5
                rec_explanations.append("力量目标可逐步提升难度，推荐度+0.5星")
        
        elif 'endurance' in goals or '耐力' in goals:
            recommendation_score = 3.8
            rec_explanations.append("耐力目标适合持续训练，推荐度+0.8星")
        
        elif 'flexibility' in goals or '柔韧' in goals:
            recommendation_score = 3.5
            rec_explanations.append("柔韧性目标可搭配拉伸训练，推荐度+0.5星")
        
        elif 'general' in goals or '综合' in goals:
            recommendation_score = 4.0
            rec_explanations.append("综合健身目标适合各类动作，推荐度+1.0星")
    
    if user_profile.fitness_level:
        exercise_difficulty_level = exercise.difficulty or 'intermediate'
        
        if user_profile.fitness_level == 'beginner':
            if exercise_difficulty_level == 'beginner':
                recommendation_score += 0.3
                rec_explanations.append("初级动作适合初学者，推荐度+0.3星")
            elif exercise_difficulty_level == 'intermediate':
                recommendation_score -= 0.2
                rec_explanations.append("中级动作对初学者有挑战，推荐度-0.2星")
            elif exercise_difficulty_level == 'advanced':
                recommendation_score -= 0.5
                rec_explanations.append("高级动作不适合初学者，推荐度-0.5星")
        
        elif user_profile.fitness_level == 'intermediate':
            if exercise_difficulty_level == 'intermediate':
                recommendation_score += 0.3
                rec_explanations.append("中级动作适合中级健身者，推荐度+0.3星")
            elif exercise_difficulty_level == 'advanced':
                recommendation_score += 0.1
                rec_explanations.append("高级动作可挑战提升，推荐度+0.1星")
        
        elif user_profile.fitness_level == 'advanced':
            if exercise_difficulty_level == 'advanced':
                recommendation_score += 0.4
                rec_explanations.append("高级动作适合高级健身者，推荐度+0.4星")
            elif exercise_difficulty_level == 'beginner':
                recommendation_score -= 0.3
                rec_explanations.append("初级动作对高级健身者过于简单，推荐度-0.3星")
    
    if not equipment_available:
        recommendation_score -= 0.5
        rec_explanations.append("缺少所需器材，推荐度-0.5星")
    
    if user_profile.age:
        if user_profile.age > 50 and exercise.difficulty == 'advanced':
            recommendation_score -= 0.3
            rec_explanations.append("年龄较大者建议避免过于困难的动作，推荐度-0.3星")
    
    if user_profile.health_conditions and len(str(user_profile.health_conditions).strip()) > 0:
        if exercise.difficulty in ['intermediate', 'advanced']:
            recommendation_score -= 0.4
            rec_explanations.append("有健康限制者建议选择较简单的动作，推荐度-0.4星")
    
    recommendation_score = min(5.0, max(1.0, recommendation_score))
    
    difficulty_explanation = " | ".join(explanations) if explanations else "基于动作基础难度评估"
    recommendation_explanation = " | ".join(rec_explanations) if rec_explanations else "基于默认推荐评估"
    
    return {
        'difficulty_score': round(difficulty_score, 1),
        'recommendation_score': round(recommendation_score, 1),
        'difficulty_explanation': difficulty_explanation,
        'recommendation_explanation': recommendation_explanation
    }


def batch_evaluate_exercises(user_profile, exercises):
    results = []
    for exercise in exercises:
        evaluation = evaluate_exercise_difficulty(user_profile, exercise)
        results.append({
            'exercise_id': exercise.id,
            'exercise_name': exercise.name,
            **evaluation
        })
    return results


def analyze_action_image(image_path, exercise_type=''):
    exercise_names = {
        'bench_press': '杠铃卧推',
        'squat': '深蹲',
        'deadlift': '硬拉',
        'pull_up': '引体向上',
        'push_up': '俯卧撑',
        'shoulder_press': '肩推',
        'bicep_curl': '弯举',
        'tricep_extension': '三头伸展',
        'lunge': '弓步',
        'plank': '平板支撑'
    }
    
    exercise_name = exercise_names.get(exercise_type, '')
    
    basic_validation = _basic_image_validation(image_path)
    if not basic_validation['valid']:
        return {
            'is_valid': False,
            'error_type': 'basic_validation',
            'error_message': basic_validation['message'],
            'simulation_mode': False
        }
    
    client = get_client()
    
    if client.available:
        return _analyze_with_ai(image_path, exercise_type, exercise_name, client)
    
    return _generate_fallback_analysis(exercise_name, basic_validation)


def _basic_image_validation(image_path):
    try:
        from PIL import Image
        
        with Image.open(image_path) as img:
            width, height = img.size
            
            if width < 100 or height < 100:
                return {
                    'valid': False,
                    'message': f'图片尺寸过小 ({width}x{height})，请上传更清晰的健身动作照片'
                }
            
            if width > 8000 or height > 8000:
                return {
                    'valid': False,
                    'message': '图片尺寸过大，请压缩后再上传'
                }
            
            aspect_ratio = max(width, height) / min(width, height)
            if aspect_ratio > 10:
                return {
                    'valid': False,
                    'message': '图片比例异常，看起来不像是正常的健身动作照片'
                }
            
            return {
                'valid': True,
                'width': width,
                'height': height,
                'format': img.format
            }
            
    except ImportError:
        file_size = os.path.getsize(image_path)
        
        if file_size < 10 * 1024:
            return {
                'valid': False,
                'message': '文件过小，看起来不像是正常的健身动作照片'
            }
        
        if file_size > 20 * 1024 * 1024:
            return {
                'valid': False,
                'message': '文件过大，请压缩后再上传'
            }
        
        return {
            'valid': True,
            'file_size': file_size
        }
    except Exception as e:
        return {
            'valid': False,
            'message': f'无法读取图片文件: {str(e)}'
        }


def _analyze_with_ai(image_path, exercise_type, exercise_name, client):
    prompt = f"""你是一位专业的健身教练和运动生理学家。首先，请判断这张图片是否真的是健身动作照片。

重要：首先进行内容验证：
1. 如果图片显示的不是人在做健身动作（比如是风景、动物、食物、文字截图、卡通图等），请标记为无效图片
2. 如果图片模糊不清、过于抽象，无法判断是否是健身动作，请标记为无效
3. 只有当图片清晰显示一个人在进行具体的健身锻炼动作时，才进行详细分析

{'用户选择分析的动作类型是：' + exercise_name if exercise_name else ''}

请以JSON格式返回以下分析结果（只返回JSON，不要包含其他文字）：

情况1：图片不是健身动作（无效图片）：
{{
    "is_valid": false,
    "error_type": "content_validation",
    "error_message": "请描述为什么这不是健身动作照片，例如：'这是一张风景照片，不是健身动作'、'图片模糊不清，无法判断是否是健身动作'等",
    "simulation_mode": false
}}

情况2：图片是有效的健身动作：
{{
    "is_valid": true,
    "exercise_name": "识别到的动作名称",
    "accuracy_score": 0-100之间的数字，表示动作准确率,
    "overall_assessment": "整体评估的简短文字（中文）",
    "issues": [
        {{"area": "问题区域", "description": "具体问题描述"}},
        {{"area": "问题区域", "description": "具体问题描述"}}
    ],
    "suggestions": [
        "改进建议1",
        "改进建议2"
    ],
    "simulation_mode": false
}}

评分标准（仅针对有效健身动作）：
- 90-100分：动作非常标准，几乎没有问题
- 70-89分：动作基本标准，有一些小问题需要改进
- 50-69分：动作有明显问题，需要注意改进
- 30-49分：动作问题较多，建议先学习基础动作
- 0-29分：动作存在安全风险，建议停止练习并学习正确姿势"""
    
    try:
        result = client.analyze_image(image_path, prompt, exercise_type)
        
        if result:
            json_start = result.find('{')
            json_end = result.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                json_str = result[json_start:json_end]
                parsed = json.loads(json_str)
                
                is_valid = parsed.get('is_valid', True)
                
                if not is_valid:
                    return {
                        'is_valid': False,
                        'error_type': parsed.get('error_type', 'content_validation'),
                        'error_message': parsed.get('error_message', '图片内容不符合健身动作分析要求'),
                        'simulation_mode': False
                    }
                
                return {
                    'is_valid': True,
                    'exercise_name': parsed.get('exercise_name', exercise_name or '未知动作'),
                    'accuracy_score': int(parsed.get('accuracy_score', 70)),
                    'overall_assessment': parsed.get('overall_assessment', '动作分析完成'),
                    'issues': parsed.get('issues', []),
                    'suggestions': parsed.get('suggestions', []),
                    'simulation_mode': False
                }
        
        return {
            'is_valid': False,
            'error_type': 'ai_error',
            'error_message': 'AI分析返回格式异常，请稍后重试',
            'simulation_mode': False
        }
    
    except Exception as e:
        print(f"AI analysis error: {e}")
        return {
            'is_valid': False,
            'error_type': 'ai_error',
            'error_message': f'AI分析过程中出错: {str(e)}',
            'simulation_mode': False
        }


def _generate_fallback_analysis(exercise_name, basic_validation=None):
    return {
        'is_valid': True,
        'simulation_mode': True,
        'exercise_name': exercise_name or '健身动作',
        'accuracy_score': 0,
        'overall_assessment': '⚠️ 模拟模式：当前未配置AI图像分析功能，无法进行真正的图像验证和动作分析。',
        'issues': [],
        'suggestions': [
            '请在 .env 文件中配置相应的 API 密钥以启用真正的AI图像分析功能',
            '支持的大模型提供商：OpenAI、通义千问（阿里云）、文心一言（百度）、智谱AI',
            '配置后，系统将能够验证图片是否真的是健身动作照片'
        ],
        'warning': '这是模拟模式，不代表真正的图像分析结果'
    }


def generate_heatmap_data(data):
    fatigue_level = data.get('fatigue_level', 2)
    muscles = data.get('muscles', [])
    duration_minutes = data.get('duration_minutes', 0)
    notes = data.get('notes', '')
    
    muscle_fatigue = {}
    
    muscle_relations = {
        '胸大肌': ['胸大肌'],
        '背阔肌': ['背阔肌'],
        '三角肌': ['三角肌'],
        '肱二头肌': ['肱二头肌', '肱三头肌'],
        '腹肌': ['腹肌'],
        '股四头肌': ['股四头肌', '腘绳肌', '臀大肌', '小腿肌'],
        '臀大肌': ['臀大肌', '股四头肌', '腘绳肌'],
        '小腿肌': ['小腿肌', '股四头肌', '腘绳肌']
    }
    
    base_fatigue = {
        1: 1,
        2: 2,
        3: 3,
        4: 4,
        5: 5
    }.get(fatigue_level, 2)
    
    duration_factor = 1.0
    if duration_minutes:
        if duration_minutes > 90:
            duration_factor = 1.3
        elif duration_minutes > 60:
            duration_factor = 1.15
        elif duration_minutes > 45:
            duration_factor = 1.05
    
    for primary_muscle in muscles:
        related_muscles = muscle_relations.get(primary_muscle, [primary_muscle])
        
        for i, muscle in enumerate(related_muscles):
            intensity = base_fatigue
            if i > 0:
                intensity = max(1, base_fatigue - 1)
            
            intensity = min(5, round(intensity * duration_factor))
            
            if muscle in muscle_fatigue:
                muscle_fatigue[muscle]['level'] = min(5, max(muscle_fatigue[muscle]['level'], intensity))
            else:
                muscle_fatigue[muscle] = {
                    'level': intensity,
                    'primary': i == 0
                }
    
    return {
        'muscle_fatigue': muscle_fatigue,
        'overall_fatigue': fatigue_level,
        'duration_minutes': duration_minutes,
        'notes': notes,
        'timestamp': data.get('date')
    }


def summarize_video_content(exercise_name, video_description='', steps='', tips=''):
    client = get_client()
    
    if not client.available:
        return _generate_fallback_video_summary(exercise_name, video_description, steps, tips)
    
    prompt = f"""
你是一位专业的健身教练和视频内容分析专家。请根据以下关于健身动作的信息，为这个动作的教学视频生成一份详细的总结讲解。

动作名称：{exercise_name}
{('动作描述：' + video_description) if video_description else ''}
{('动作步骤：' + steps) if steps else ''}
{('技巧提示：' + tips) if tips else ''}

请生成一份详细的视频总结，需要包含以下内容：

1. 【动作概述】简要介绍这个动作主要锻炼哪些肌肉群，以及这个动作的特点和优势
2. 【准备阶段】在开始动作前需要做哪些准备（姿势、呼吸、器材设置等）
3. 【动作阶段】详细讲解每个动作阶段的要点：
   - 离心阶段（下放/伸展）的动作要领和注意事项
   - 向心阶段（收缩/发力）的动作要领和注意事项
   - 顶峰收缩的要点
4. 【常见错误】列出初学者容易犯的错误以及如何避免
5. 【呼吸技巧】讲解在动作过程中应该如何配合呼吸
6. 【进阶技巧】对于有一定基础的练习者，有哪些可以提升效果的技巧

请用中文回复，语言要专业但易懂，适合健身学习者阅读。格式要清晰，使用小标题组织内容。
"""
    
    system_prompt = "你是一位专业的健身教练，拥有丰富的运动生理学知识和教学经验。"
    result = client.generate_text(system_prompt, prompt, max_tokens=1500)
    
    if result:
        return {
            'success': True,
            'summary': result,
            'exercise_name': exercise_name
        }
    
    return _generate_fallback_video_summary(exercise_name, video_description, steps, tips)


def _generate_fallback_video_summary(exercise_name, video_description='', steps='', tips=''):
    summary = f"""
## 🎬 {exercise_name} - 动作教学视频总结

### 【动作概述】
{exercise_name}是一个经典的力量训练动作，主要锻炼目标肌肉群。这个动作对于增强肌肉力量、改善身体形态、提升运动表现都有很好的效果。

### 【准备阶段】
1. 选择合适的重量：新手建议从轻重量开始，重点掌握正确的动作形式
2. 调整姿势：确保身体处于稳定的起始位置
3. 热身准备：在开始正式训练前，先做几组轻重量的热身组

### 【动作阶段】

#### 离心阶段（下放/伸展）
- 控制速度：缓慢下放，感受目标肌肉的拉伸
- 保持控制：不要让重量自由下落，全程保持肌肉张力
- 注意幅度：下放至合适的位置，不要过度伸展造成关节压力

#### 向心阶段（收缩/发力）
- 集中发力：用目标肌肉的力量将重量推/拉起
- 保持稳定：身体其他部位保持稳定，不要借力摆动
- 顶峰收缩：在动作最高点暂停1-2秒，感受肌肉的收缩

### 【常见错误】
1. **借力摆动**：使用身体的摆动来完成动作，减少了目标肌肉的参与
   - 解决方法：降低重量，专注于肌肉发力

2. **动作幅度过大或过小**
   - 解决方法：找到合适的动作范围，保证肌肉充分拉伸和收缩

3. **呼吸不正确**
   - 解决方法：发力时呼气，还原时吸气

4. **核心不稳定**
   - 解决方法：全程收紧核心，保持身体稳定

### 【呼吸技巧】
- **发力阶段**（向心收缩）：呼气
- **还原阶段**（离心伸展）：吸气
- **顶峰收缩**：短暂憋气或保持呼吸

### 【进阶技巧】
1. **递减组**：完成一组后，立即减轻重量继续做，增加肌肉刺激
2. **超级组**：将两个针对不同肌肉群的动作组合在一起，提高训练效率
3. **暂停训练**：在动作的关键位置暂停2-3秒，增加肌肉张力时间
4. **离心强调**：放慢离心阶段的速度（3-4秒），增加肌肉微损伤促进生长

---
💡 **提示**：配置大模型API后，可以获得更详细、更个性化的动作分析总结！
"""
    
    return {
        'success': True,
        'summary': summary,
        'exercise_name': exercise_name,
        'fallback': True
    }
