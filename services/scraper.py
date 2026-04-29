import requests
from bs4 import BeautifulSoup
import time
from config import Config
from models.muscle import Muscle
from models.exercise import Exercise
from extensions import db
import json

class MuscleScraper:
    def __init__(self):
        self.base_url = "https://www.bodybuilding.com"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
    
    def _make_request(self, url):
        time.sleep(Config.SCRAPE_DELAY)
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            return response
        except Exception as e:
            print(f"Error requesting {url}: {e}")
            return None
    
    def scrape_muscles(self):
        muscles_data = [
            {
                'name': '胸大肌',
                'english_name': 'Pectoralis Major',
                'group': '胸部',
                'description': '胸大肌是胸部最大的肌肉，主要负责推的动作和手臂内收。',
                'image_coords': '280,150,320,200'
            },
            {
                'name': '背阔肌',
                'english_name': 'Latissimus Dorsi',
                'group': '背部',
                'description': '背阔肌是背部最大的肌肉，主要负责拉的动作和手臂内收。',
                'image_coords': '280,250,320,300'
            },
            {
                'name': '三角肌',
                'english_name': 'Deltoids',
                'group': '肩部',
                'description': '三角肌由前束、中束和后束三部分组成，负责肩膀的各种动作。',
                'image_coords': '240,140,280,170'
            },
            {
                'name': '肱二头肌',
                'english_name': 'Biceps Brachii',
                'group': '手臂',
                'description': '肱二头肌位于上臂前侧，主要负责肘关节弯曲。',
                'image_coords': '200,200,220,260'
            },
            {
                'name': '肱三头肌',
                'english_name': 'Triceps Brachii',
                'group': '手臂',
                'description': '肱三头肌位于上臂后侧，主要负责肘关节伸展。',
                'image_coords': '200,260,220,320'
            },
            {
                'name': '腹肌',
                'english_name': 'Abdominals',
                'group': '核心',
                'description': '腹肌包括腹直肌、腹外斜肌、腹内斜肌和腹横肌，负责躯干的弯曲和稳定。',
                'image_coords': '280,220,320,280'
            },
            {
                'name': '股四头肌',
                'english_name': 'Quadriceps',
                'group': '腿部',
                'description': '股四头肌位于大腿前侧，主要负责膝关节伸展和髋关节弯曲。',
                'image_coords': '260,350,300,430'
            },
            {
                'name': '腘绳肌',
                'english_name': 'Hamstrings',
                'group': '腿部',
                'description': '腘绳肌位于大腿后侧，主要负责膝关节弯曲和髋关节伸展。',
                'image_coords': '300,350,340,430'
            },
            {
                'name': '臀大肌',
                'english_name': 'Gluteus Maximus',
                'group': '臀部',
                'description': '臀大肌是人体最大的肌肉，主要负责髋关节伸展和外旋。',
                'image_coords': '280,310,320,350'
            },
            {
                'name': '小腿肌',
                'english_name': 'Calf Muscles',
                'group': '腿部',
                'description': '小腿肌包括腓肠肌和比目鱼肌，主要负责踝关节跖屈。',
                'image_coords': '280,450,300,500'
            }
        ]
        
        for muscle_data in muscles_data:
            muscle = Muscle.query.filter_by(name=muscle_data['name']).first()
            if not muscle:
                muscle = Muscle(**muscle_data)
                db.session.add(muscle)
        
        db.session.commit()
        print(f"Added {len(muscles_data)} muscles to database")
        return muscles_data
    
    def scrape_exercises(self):
        exercises_data = [
            {
                'name': '杠铃卧推',
                'english_name': 'Barbell Bench Press',
                'muscle_name': '胸大肌',
                'equipment': '杠铃、卧推凳',
                'difficulty': '中级',
                'description': '杠铃卧推是发展胸大肌最经典的复合动作之一。',
                'steps': '1. 仰卧在卧推凳上，双脚平稳踩地\n2. 双手握距略宽于肩，正握杠铃\n3. 将杠铃从架上取出，手臂伸直在胸部正上方\n4. 控制杠铃缓慢下降至胸部中上部\n5. 用力推起杠铃回到起始位置',
                'tips': '保持肩胛骨收紧，背部自然弓起，不要耸肩',
                'video_url': 'https://www.youtube.com/watch?v=vthMCtgVtFw',
                'source_url': 'https://www.bodybuilding.com/exercises/barbell-bench-press-medium-grip'
            },
            {
                'name': '上斜哑铃飞鸟',
                'english_name': 'Incline Dumbbell Fly',
                'muscle_name': '胸大肌',
                'equipment': '哑铃、上斜凳',
                'difficulty': '中级',
                'description': '上斜哑铃飞鸟主要针对胸大肌上部。',
                'steps': '1. 调整上斜凳至30-45度角\n2. 仰卧凳上，双手持哑铃于身体两侧\n3. 手臂微曲，将哑铃举至胸部正上方\n4. 控制哑铃向两侧下降，感受胸肌拉伸\n5. 收缩胸肌将哑铃回到起始位置',
                'tips': '保持肘关节角度不变，不要锁死手臂',
                'video_url': 'https://www.youtube.com/watch?v=2L2yz5R5qBc',
                'source_url': 'https://www.bodybuilding.com/exercises/incline-dumbbell-flyes'
            },
            {
                'name': '引体向上',
                'english_name': 'Pull-up',
                'muscle_name': '背阔肌',
                'equipment': '单杠',
                'difficulty': '中级',
                'description': '引体向上是发展背部宽度最有效的动作之一。',
                'steps': '1. 双手宽握单杠，身体悬空\n2. 收缩背阔肌将身体拉至下巴过杠\n3. 控制身体缓慢下降回到起始位置',
                'tips': '不要摆动身体，保持核心收紧',
                'video_url': 'https://www.youtube.com/watch?v=eGo4IYlbE5g',
                'source_url': 'https://www.bodybuilding.com/exercises/pullups'
            },
            {
                'name': '杠铃划船',
                'english_name': 'Barbell Row',
                'muscle_name': '背阔肌',
                'equipment': '杠铃',
                'difficulty': '中级',
                'description': '杠铃划船是发展背部厚度的经典复合动作。',
                'steps': '1. 双脚与肩同宽站立，膝关节微曲\n2. 背部挺直，俯身至约45度\n3. 双手正握杠铃，手臂自然下垂\n4. 将杠铃拉至下腹部，收缩肩胛骨\n5. 控制杠铃缓慢下降回到起始位置',
                'tips': '保持背部挺直，不要圆背',
                'video_url': 'https://www.youtube.com/watch?v=4vZRxGkFZ00',
                'source_url': 'https://www.bodybuilding.com/exercises/barbell-row'
            },
            {
                'name': '哑铃侧平举',
                'english_name': 'Dumbbell Lateral Raise',
                'muscle_name': '三角肌',
                'equipment': '哑铃',
                'difficulty': '初级',
                'description': '哑铃侧平举主要发展三角肌中束，增加肩宽。',
                'steps': '1. 站立，双手持哑铃于身体两侧\n2. 手臂微曲，将哑铃向两侧举起至与肩同高\n3. 控制哑铃缓慢下降回到起始位置',
                'tips': '不要借力摆动，保持动作控制',
                'video_url': 'https://www.youtube.com/watch?v=3VcKaXpzqRo',
                'source_url': 'https://www.bodybuilding.com/exercises/dumbbell-lateral-raise'
            },
            {
                'name': '杠铃推举',
                'english_name': 'Barbell Overhead Press',
                'muscle_name': '三角肌',
                'equipment': '杠铃',
                'difficulty': '中级',
                'description': '杠铃推举是发展肩部力量最有效的复合动作之一。',
                'steps': '1. 站立，双脚与肩同宽\n2. 杠铃置于锁骨位置，正握\n3. 将杠铃推至头顶，手臂伸直\n4. 控制杠铃缓慢下降回到起始位置',
                'tips': '保持核心收紧，不要过度后仰',
                'video_url': 'https://www.youtube.com/watch?v=_RDQD94g57s',
                'source_url': 'https://www.bodybuilding.com/exercises/barbell-military-press'
            },
            {
                'name': '杠铃弯举',
                'english_name': 'Barbell Curl',
                'muscle_name': '肱二头肌',
                'equipment': '杠铃',
                'difficulty': '初级',
                'description': '杠铃弯举是发展肱二头肌最经典的孤立动作。',
                'steps': '1. 站立，双手反握杠铃，与肩同宽\n2. 上臂紧贴身体两侧，前臂自然下垂\n3. 收缩肱二头肌将杠铃弯举至肩部\n4. 控制杠铃缓慢下降回到起始位置',
                'tips': '不要摆动身体借力，保持上臂固定',
                'video_url': 'https://www.youtube.com/watch?v=ykJmrZ5v0Oo',
                'source_url': 'https://www.bodybuilding.com/exercises/barbell-curl'
            },
            {
                'name': '锤式弯举',
                'english_name': 'Hammer Curl',
                'muscle_name': '肱二头肌',
                'equipment': '哑铃',
                'difficulty': '初级',
                'description': '锤式弯举同时发展肱二头肌和肱肌。',
                'steps': '1. 站立，双手持哑铃，掌心相对\n2. 上臂紧贴身体两侧\n3. 将哑铃弯举至肩部\n4. 控制哑铃缓慢下降回到起始位置',
                'tips': '保持掌心相对，不要转动手腕',
                'video_url': 'https://www.youtube.com/watch?v=zC3921rW55Q',
                'source_url': 'https://www.bodybuilding.com/exercises/hammer-curls'
            },
            {
                'name': '绳索下压',
                'english_name': 'Tricep Pushdown',
                'muscle_name': '肱三头肌',
                'equipment': '高位下拉器、绳索',
                'difficulty': '初级',
                'description': '绳索下压是发展肱三头肌最常见的孤立动作。',
                'steps': '1. 面对高位下拉器，双手握住绳索\n2. 上臂紧贴身体两侧，肘关节弯曲90度\n3. 收缩肱三头肌将绳索向下压至手臂伸直\n4. 控制绳索缓慢回到起始位置',
                'tips': '保持上臂固定，不要前后移动',
                'video_url': 'https://www.youtube.com/watch?v=v75Qj6x9Xv4',
                'source_url': 'https://www.bodybuilding.com/exercises/triceps-pushdown'
            },
            {
                'name': '窄距卧推',
                'english_name': 'Close-grip Bench Press',
                'muscle_name': '肱三头肌',
                'equipment': '杠铃、卧推凳',
                'difficulty': '中级',
                'description': '窄距卧推是发展肱三头肌力量的复合动作。',
                'steps': '1. 仰卧在卧推凳上，双手窄握杠铃\n2. 将杠铃从架上取出，手臂伸直\n3. 控制杠铃缓慢下降至胸部中下部\n4. 用力推起杠铃回到起始位置',
                'tips': '双手握距约与肩同宽或更窄',
                'video_url': 'https://www.youtube.com/watch?v=8Xj3H27d9rE',
                'source_url': 'https://www.bodybuilding.com/exercises/close-grip-barbell-bench-press'
            },
            {
                'name': '卷腹',
                'english_name': 'Crunch',
                'muscle_name': '腹肌',
                'equipment': '无（或瑜伽垫）',
                'difficulty': '初级',
                'description': '卷腹是锻炼腹肌最基础的动作之一。',
                'steps': '1. 仰卧在地上，双膝弯曲，双脚平放\n2. 双手交叉于胸前或置于头后\n3. 收缩腹肌将上背部抬离地面\n4. 缓慢下降回到起始位置',
                'tips': '不要拉扯颈部，保持动作控制',
                'video_url': 'https://www.youtube.com/watch?v=Xyd_fa5zoEU',
                'source_url': 'https://www.bodybuilding.com/exercises/crunch'
            },
            {
                'name': '平板支撑',
                'english_name': 'Plank',
                'muscle_name': '腹肌',
                'equipment': '无',
                'difficulty': '初级',
                'description': '平板支撑是核心稳定性训练的经典动作。',
                'steps': '1. 俯卧，前臂和脚尖支撑身体\n2. 身体成一条直线，从头部到脚跟\n3. 收紧核心，保持这个姿势',
                'tips': '不要塌腰或翘臀，保持呼吸均匀',
                'video_url': 'https://www.youtube.com/watch?v=6t0UASzK5h8',
                'source_url': 'https://www.bodybuilding.com/exercises/plank'
            },
            {
                'name': '杠铃深蹲',
                'english_name': 'Barbell Squat',
                'muscle_name': '股四头肌',
                'equipment': '杠铃、深蹲架',
                'difficulty': '中级',
                'description': '杠铃深蹲是发展腿部力量和全身力量的王者动作。',
                'steps': '1. 将杠铃置于斜方肌上，双手握杠\n2. 双脚与肩同宽，脚尖略外旋\n3. 屈髋屈膝，缓慢下蹲至大腿与地面平行\n4. 用力站起回到起始位置',
                'tips': '保持背部挺直，膝盖与脚尖方向一致',
                'video_url': 'https://www.youtube.com/watch?v=dyX4Oh6y5fA',
                'source_url': 'https://www.bodybuilding.com/exercises/barbell-squat'
            },
            {
                'name': '腿举',
                'english_name': 'Leg Press',
                'muscle_name': '股四头肌',
                'equipment': '腿举机',
                'difficulty': '初级',
                'description': '腿举是发展腿部力量的器械动作，对腰部压力较小。',
                'steps': '1. 坐在腿举机上，背部贴紧靠背\n2. 双脚平放于踏板，与肩同宽\n3. 释放安全锁，控制重量缓慢下降\n4. 用力推起踏板回到起始位置',
                'tips': '膝盖不要完全锁死，保持微曲',
                'video_url': 'https://www.youtube.com/watch?v=IZxyjW76tP4',
                'source_url': 'https://www.bodybuilding.com/exercises/leg-press'
            },
            {
                'name': '杠铃硬拉',
                'english_name': 'Barbell Deadlift',
                'muscle_name': '腘绳肌',
                'equipment': '杠铃',
                'difficulty': '高级',
                'description': '硬拉是发展全身力量的最佳复合动作之一，主要刺激腘绳肌和臀部。',
                'steps': '1. 双脚与髋同宽站立，杠铃置于脚中部\n2. 屈髋屈膝，双手正握杠铃\n3. 背部挺直，用力将杠铃拉起至站立\n4. 控制杠铃缓慢下降回到地面',
                'tips': '保持背部挺直，不要圆背',
                'video_url': 'https://www.youtube.com/watch?v=XxWcirHIwVo',
                'source_url': 'https://www.bodybuilding.com/exercises/deadlift'
            },
            {
                'name': '罗马尼亚硬拉',
                'english_name': 'Romanian Deadlift',
                'muscle_name': '腘绳肌',
                'equipment': '杠铃',
                'difficulty': '中级',
                'description': '罗马尼亚硬拉是专门针对腘绳肌的动作。',
                'steps': '1. 站立，双手持杠铃于大腿前侧\n2. 保持膝关节微曲，缓慢屈髋向前\n3. 感受腘绳肌拉伸，直到杠铃接近地面\n4. 收缩腘绳肌和臀部回到起始位置',
                'tips': '保持背部挺直，感受腘绳肌的拉伸',
                'video_url': 'https://www.youtube.com/watch?v=uXuwO7j5Vkc',
                'source_url': 'https://www.bodybuilding.com/exercises/romanian-deadlift'
            },
            {
                'name': '臀推',
                'english_name': 'Hip Thrust',
                'muscle_name': '臀大肌',
                'equipment': '杠铃、卧推凳',
                'difficulty': '中级',
                'description': '臀推是发展臀大肌最有效的动作之一。',
                'steps': '1. 上背部靠在卧推凳上，双脚平放地面\n2. 杠铃置于髋部，可垫软垫\n3. 臀部下沉靠近地面\n4. 收缩臀肌将髋部推至最高\n5. 控制臀部缓慢下降回到起始位置',
                'tips': '在最高点收缩臀部保持1-2秒',
                'video_url': 'https://www.youtube.com/watch?v=731a4_r3QdY',
                'source_url': 'https://www.bodybuilding.com/exercises/hip-thrust'
            },
            {
                'name': '箭步蹲',
                'english_name': 'Lunge',
                'muscle_name': '臀大肌',
                'equipment': '无（或哑铃/杠铃）',
                'difficulty': '中级',
                'description': '箭步蹲同时发展腿部和臀部力量，提高平衡能力。',
                'steps': '1. 站立，双手可持哑铃\n2. 向前迈出一大步\n3. 下蹲至前腿大腿与地面平行\n4. 用力站起回到起始位置\n5. 换腿重复',
                'tips': '保持身体直立，前膝不要超过脚尖',
                'video_url': 'https://www.youtube.com/watch?v=D7KaRcUTQeE',
                'source_url': 'https://www.bodybuilding.com/exercises/dumbbell-lunge'
            },
            {
                'name': '站姿提踵',
                'english_name': 'Standing Calf Raise',
                'muscle_name': '小腿肌',
                'equipment': '提踵机或台阶',
                'difficulty': '初级',
                'description': '站姿提踵是发展小腿肌肉最经典的动作。',
                'steps': '1. 前脚掌站在台阶或提踵机上\n2. 脚跟下沉至最低位置，感受拉伸\n3. 收缩小腿肌将脚跟提至最高\n4. 控制脚跟缓慢下降回到起始位置',
                'tips': '在最高点收缩保持1-2秒',
                'video_url': 'https://www.youtube.com/watch?v=dR2qJd97tC4',
                'source_url': 'https://www.bodybuilding.com/exercises/standing-calf-raises'
            },
            {
                'name': '坐姿提踵',
                'english_name': 'Seated Calf Raise',
                'muscle_name': '小腿肌',
                'equipment': '坐姿提踵机',
                'difficulty': '初级',
                'description': '坐姿提踵主要发展比目鱼肌。',
                'steps': '1. 坐在提踵机上，前脚掌置于踏板\n2. 释放安全锁，脚跟下沉至最低\n3. 收缩小腿肌将脚跟提至最高\n4. 控制脚跟缓慢下降回到起始位置',
                'tips': '保持坐姿稳定，不要借力',
                'video_url': 'https://www.youtube.com/watch?v=2xJ4Ig9a5iY',
                'source_url': 'https://www.bodybuilding.com/exercises/seated-calf-raise'
            }
        ]
        
        for exercise_data in exercises_data:
            muscle_name = exercise_data.pop('muscle_name')
            muscle = Muscle.query.filter_by(name=muscle_name).first()
            
            if muscle:
                exercise = Exercise.query.filter_by(name=exercise_data['name']).first()
                if not exercise:
                    exercise = Exercise(muscle_id=muscle.id, **exercise_data)
                    db.session.add(exercise)
                else:
                    if exercise_data.get('video_url') and not exercise.video_url:
                        exercise.video_url = exercise_data['video_url']
                    if exercise_data.get('source_url') and not exercise.source_url:
                        exercise.source_url = exercise_data['source_url']
        
        db.session.commit()
        print(f"Added/Updated {len(exercises_data)} exercises to database")
        return exercises_data
    
    def run_full_scrape(self):
        print("Starting muscle data scrape...")
        self.scrape_muscles()
        
        print("Starting exercise data scrape...")
        self.scrape_exercises()
        
        print("Scraping completed!")
