from flask import Blueprint, jsonify, request
from werkzeug.utils import secure_filename
import os
from services.ai_service import analyze_action_image, generate_heatmap_data
from config import Config

analysis = Blueprint('analysis', __name__, url_prefix='/api')

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'mp4', 'mov', 'avi', 'webm'}
UPLOAD_FOLDER = 'uploads'

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def ensure_upload_folder():
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)

@analysis.route('/action/analyze', methods=['POST'])
def analyze_action():
    if 'file' not in request.files:
        return jsonify({'error': '没有选择文件'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': '没有选择文件'}), 400
    
    exercise_type = request.form.get('exercise_type', '')
    
    if file and allowed_file(file.filename):
        ensure_upload_folder()
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        try:
            result = analyze_action_image(filepath, exercise_type)
            
            if os.path.exists(filepath):
                os.remove(filepath)
            
            return jsonify(result)
        except Exception as e:
            if os.path.exists(filepath):
                os.remove(filepath)
            return jsonify({'error': f'分析失败: {str(e)}'}), 500
    
    return jsonify({'error': '不支持的文件类型'}), 400

@analysis.route('/heatmap/generate', methods=['POST'])
def generate_heatmap():
    data = request.get_json()
    
    if not data:
        return jsonify({'error': '缺少请求数据'}), 400
    
    fatigue_level = data.get('fatigue_level')
    muscles = data.get('muscles', [])
    
    if not fatigue_level:
        return jsonify({'error': '请选择疲惫程度'}), 400
    
    if not muscles or len(muscles) == 0:
        return jsonify({'error': '请至少选择一个锻炼部位'}), 400
    
    try:
        result = generate_heatmap_data(data)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': f'生成热力图失败: {str(e)}'}), 500
