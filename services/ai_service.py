import os
from openai import OpenAI
from config import Config

client = None

if Config.OPENAI_API_KEY:
    client = OpenAI(api_key=Config.OPENAI_API_KEY)

def generate_workout_plan(user_profile):
    if not client:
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
    
    try:
        response = client.chat.completions.create(
            model=Config.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "你是一位专业的健身教练，拥有丰富的运动生理学知识和实践经验。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=2000
        )
        
        return response.choices[0].message.content
    except Exception as e:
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
注意：这是基础版计划。如需更个性化的专业计划，请配置OpenAI API密钥启用AI智能计划生成功能。
"""


def evaluate_exercise_difficulty(user_profile, exercise):
    if not client:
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
    
    try:
        response = client.chat.completions.create(
            model=Config.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "你是一位专业的健身教练，拥有丰富的运动生理学知识和实践经验。请严格按照JSON格式返回评估结果。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=500
        )
        
        import json
        result_text = response.choices[0].message.content
        
        json_start = result_text.find('{')
        json_end = result_text.rfind('}') + 1
        if json_start >= 0 and json_end > json_start:
            json_str = result_text[json_start:json_end]
            result = json.loads(json_str)
            return {
                'difficulty_score': float(result.get('difficulty_score', 3.0)),
                'recommendation_score': float(result.get('recommendation_score', 3.0)),
                'difficulty_explanation': result.get('difficulty_explanation', '根据动作难度评估'),
                'recommendation_explanation': result.get('recommendation_explanation', '根据用户情况推荐')
            }
        
        return _generate_fallback_evaluation(user_profile, exercise)
    except Exception as e:
        print(f"AI evaluation error: {e}")
        return _generate_fallback_evaluation(user_profile, exercise)


def _generate_fallback_evaluation(user_profile, exercise):
    base_difficulty = {
        'beginner': 2.0,
        'intermediate': 3.5,
        'advanced': 4.5
    }.get(exercise.difficulty, 3.0)
    
    fitness_level_factor = {
        'beginner': 1.2,
        'intermediate': 1.0,
        'advanced': 0.8
    }.get(user_profile.fitness_level, 1.0)
    
    difficulty_score = min(5.0, max(1.0, base_difficulty * fitness_level_factor))
    
    goals_match = 3.0
    if user_profile.goals:
        lower_goals = user_profile.goals.lower()
        if 'muscle' in lower_goals or 'gain' in lower_goals or '增肌' in lower_goals:
            goals_match = 4.0
        elif 'weight' in lower_goals or 'loss' in lower_goals or '减脂' in lower_goals:
            goals_match = 3.5
        elif 'strength' in lower_goals or '力量' in lower_goals:
            goals_match = 4.5
    
    recommendation_score = min(5.0, max(1.0, goals_match))
    
    difficulty_explanation = f"该动作的基础难度为{base_difficulty:.1f}星，结合您的健身水平调整后为{difficulty_score:.1f}星。"
    recommendation_explanation = f"根据您的健身目标，该动作的推荐程度为{recommendation_score:.1f}星。"
    
    return {
        'difficulty_score': difficulty_score,
        'recommendation_score': recommendation_score,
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
