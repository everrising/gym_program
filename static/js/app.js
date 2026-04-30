let muscles = [];
let currentMuscle = null;
let userProfile = null;
const muscleModal = new bootstrap.Modal(document.getElementById('muscleModal'));
const workoutLogModal = new bootstrap.Modal(document.getElementById('workoutLogModal'));
const videoModal = new bootstrap.Modal(document.getElementById('videoModal'));

function generateStarRating(score, className = '') {
    const fullStars = Math.floor(score);
    const partialPercent = (score - fullStars) * 100;
    const emptyStars = 5 - fullStars - (partialPercent > 0 ? 1 : 0);
    
    let html = `<div class="star-rating ${className}">`;
    
    for (let i = 0; i < fullStars; i++) {
        html += `<span class="star filled"></span>`;
    }
    
    if (partialPercent > 0) {
        html += `<span class="star partial" style="--fill-percent: ${partialPercent}%"></span>`;
    }
    
    for (let i = 0; i < emptyStars; i++) {
        html += `<span class="star"></span>`;
    }
    
    html += `</div>`;
    return html;
}

function createEvaluationHTML(evaluation) {
    if (!evaluation) {
        return `
            <div class="evaluation-placeholder">
                <i class="bi bi-stars"></i>
                <p>填写个人档案后可查看个性化评估</p>
            </div>
        `;
    }
    
    return `
        <div class="evaluation-container">
            <div class="evaluation-header">
                <span><i class="bi bi-bar-chart me-2"></i>个性化评估</span>
            </div>
            <div class="evaluation-grid">
                <div class="evaluation-item">
                    <span class="evaluation-label">难度评估：</span>
                    <div class="evaluation-value-wrapper">
                        ${generateStarRating(evaluation.difficulty_score, 'difficulty-stars')}
                        <span class="evaluation-score">${evaluation.difficulty_score.toFixed(1)}</span>
                    </div>
                </div>
                <div class="evaluation-item">
                    <span class="evaluation-label">推荐程度：</span>
                    <div class="evaluation-value-wrapper">
                        ${generateStarRating(evaluation.recommendation_score, 'recommendation-stars')}
                        <span class="evaluation-score">${evaluation.recommendation_score.toFixed(1)}</span>
                    </div>
                </div>
            </div>
            <div class="evaluation-explanation">
                <p><strong>难度说明：</strong>${evaluation.difficulty_explanation}</p>
                <p class="mb-0"><strong>推荐说明：</strong>${evaluation.recommendation_explanation}</p>
            </div>
        </div>
    `;
}

function createLoadingEvaluationHTML() {
    return `
        <div class="loading-evaluation">
            <div class="spinner-border text-primary spinner-border-sm" role="status"></div>
            <p class="mt-2 mb-0">正在获取个性化评估...</p>
        </div>
    `;
}

function createErrorEvaluationHTML(message) {
    return `
        <div class="evaluation-error">
            <i class="bi bi-exclamation-triangle me-2"></i>
            ${message || '获取评估失败，请稍后重试'}
        </div>
    `;
}

function createInfoEvaluationHTML(message) {
    return `
        <div class="evaluation-info">
            <i class="bi bi-info-circle me-2"></i>
            ${message}
        </div>
    `;
}

document.addEventListener('DOMContentLoaded', function() {
    loadMuscles();
    initEventListeners();
    loadUserProfile();
    loadWorkoutLogs();
    setDefaultDate();
    initVideoModal();
    initActionAnalysis();
    initMuscleHeatmap();
});

function initEventListeners() {
    document.getElementById('profile-form').addEventListener('submit', saveUserProfile);
    document.getElementById('generate-plan-btn').addEventListener('click', generateWorkoutPlan);
    document.getElementById('workout-log-form').addEventListener('submit', submitWorkoutLog);
    document.getElementById('refresh-logs-btn').addEventListener('click', loadWorkoutLogs);
}

function initVideoModal() {
    const videoModalEl = document.getElementById('videoModal');
    videoModalEl.addEventListener('hidden.bs.modal', function () {
        const videoContainer = document.getElementById('video-container');
        videoContainer.innerHTML = '';
    });
}

function playVideo(videoUrl, exerciseName) {
    const videoTitle = document.getElementById('video-title');
    const videoContainer = document.getElementById('video-container');
    
    videoTitle.textContent = exerciseName + ' - 教学视频';
    videoContainer.innerHTML = getVideoEmbed(videoUrl, true);
    videoModal.show();
}

async function loadMuscles() {
    try {
        const response = await fetch('/api/muscles/');
        if (response.ok) {
            muscles = await response.json();
            renderMuscleGroups();
            initMuscleClickHandlers();
        } else {
            console.error('Failed to load muscles');
        }
    } catch (error) {
        console.error('Error loading muscles:', error);
    }
}

function renderMuscleGroups() {
    const container = document.getElementById('muscle-groups');
    const groups = {};
    
    muscles.forEach(muscle => {
        if (!groups[muscle.group]) {
            groups[muscle.group] = [];
        }
        groups[muscle.group].push(muscle);
    });
    
    container.innerHTML = '';
    
    Object.keys(groups).forEach(group => {
        const col = document.createElement('div');
        col.className = 'col-md-3 mb-3';
        
        const groupMuscles = groups[group].map(muscle => `
            <div class="card muscle-card mb-2" onclick="showMuscleDetail(${muscle.id})">
                <div class="card-body py-2 px-3">
                    <div class="muscle-group-badge group-${group}">${group}</div>
                    <h6 class="card-title mb-0">${muscle.name}</h6>
                    <small class="text-muted">${muscle.english_name || ''}</small>
                </div>
            </div>
        `).join('');
        
        col.innerHTML = groupMuscles;
        container.appendChild(col);
    });
}

function initMuscleClickHandlers() {
    const muscleAreas = document.querySelectorAll('.muscle-area');
    
    muscleAreas.forEach(area => {
        area.addEventListener('click', function(e) {
            e.preventDefault();
            const muscleName = this.getAttribute('data-muscle-name');
            if (muscleName) {
                const muscle = muscles.find(m => m.name === muscleName);
                if (muscle) {
                    showMuscleDetail(muscle.id);
                } else {
                    console.warn(`Muscle not found: ${muscleName}`);
                    showToast(`未找到肌肉数据: ${muscleName}`, 'info');
                }
            }
        });
        
        area.addEventListener('mouseenter', function() {
            this.style.transform = 'scale(1.02)';
            this.style.filter = 'brightness(1.15)';
            this.style.opacity = '0.95';
        });
        
        area.addEventListener('mouseleave', function() {
            this.style.transform = 'scale(1)';
            this.style.filter = 'brightness(1)';
            this.style.opacity = '';
        });
    });
    
    console.log(`Initialized ${muscleAreas.length} muscle click handlers`);
}

async function showMuscleDetail(muscleId) {
    try {
        const response = await fetch(`/api/muscles/${muscleId}`);
        if (response.ok) {
            const data = await response.json();
            currentMuscle = data;
            renderMuscleModal(data);
            muscleModal.show();
        } else {
            console.error('Failed to load muscle details');
        }
    } catch (error) {
        console.error('Error loading muscle details:', error);
    }
}

function renderMuscleModal(data) {
    document.getElementById('muscleModalLabel').textContent = data.name;
    
    const muscleInfo = document.getElementById('muscle-info');
    muscleInfo.innerHTML = `
        <div class="row">
            <div class="col-md-8">
                <h4>${data.name} <small class="text-muted">${data.english_name || ''}</small></h4>
                <span class="muscle-group-badge group-${data.group}">${data.group}</span>
                <p class="mt-3">${data.description || '暂无描述'}</p>
            </div>
            <div class="col-md-4">
                <div class="card bg-light">
                    <div class="card-body text-center">
                        <h6 class="card-subtitle mb-2 text-muted">相关锻炼动作</h6>
                        <h3 class="card-title mb-0">${data.exercises.length}</h3>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    const exercisesList = document.getElementById('exercises-list');
    if (data.exercises.length === 0) {
        exercisesList.innerHTML = '<p class="text-muted">暂无相关锻炼动作</p>';
    } else {
        exercisesList.innerHTML = data.exercises.map(exercise => `
            <div class="card exercise-card" id="exercise-${exercise.id}">
                <div class="card-header d-flex justify-content-between align-items-center">
                    <div>
                        <strong>${exercise.name}</strong>
                        <small class="text-muted ms-2">${exercise.english_name || ''}</small>
                    </div>
                    <span class="badge difficulty-badge diff-${exercise.difficulty || 'beginner'}">
                        ${getDifficultyText(exercise.difficulty)}
                    </span>
                </div>
                <div class="card-body">
                    <div id="evaluation-container-${exercise.id}" class="evaluation-area">
                        ${createEvaluationHTML(null)}
                    </div>
                    
                    ${exercise.video_url ? `
                        <div class="video-button-container mb-3">
                            <button class="btn btn-outline-danger btn-lg w-100 video-play-btn" 
                                    onclick="playVideo('${exercise.video_url}', '${exercise.name}')">
                                <i class="bi bi-play-circle-fill me-2"></i>
                                🎬 观看教学视频
                                <span class="badge bg-danger ms-2">NEW</span>
                            </button>
                        </div>
                    ` : ''}
                    
                    ${exercise.description ? `<p class="card-text">${exercise.description}</p>` : ''}
                    
                    ${exercise.equipment ? `
                        <div class="mb-2">
                            <strong>所需器材：</strong>
                            <span class="text-muted">${exercise.equipment}</span>
                        </div>
                    ` : ''}
                    
                    ${exercise.steps ? `
                        <div class="mb-2">
                            <strong>动作步骤：</strong>
                            <div class="mt-1">
                                ${formatSteps(exercise.steps)}
                            </div>
                        </div>
                    ` : ''}
                    
                    ${exercise.tips ? `
                        <div class="alert alert-info py-2 mb-0">
                            <strong>💡 技巧提示：</strong> ${exercise.tips}
                        </div>
                    ` : ''}
                    
                    ${exercise.source_url ? `
                        <div class="mt-2">
                            <a href="${exercise.source_url}" target="_blank" class="btn btn-outline-primary btn-sm">
                                查看详细教程 →
                            </a>
                        </div>
                    ` : ''}
                </div>
            </div>
        `).join('');
        
        if (userProfile) {
            loadAndDisplayEvaluations(data.id, data.exercises);
        }
    }
}

async function loadAndDisplayEvaluations(muscleId, exercises) {
    for (const exercise of exercises) {
        const container = document.getElementById(`evaluation-container-${exercise.id}`);
        if (container) {
            container.innerHTML = createLoadingEvaluationHTML();
        }
    }
    
    try {
        const response = await fetch(`/api/muscles/${muscleId}/evaluations`);
        
        if (response.ok) {
            const data = await response.json();
            
            if (data.evaluations && data.evaluations.length > 0) {
                for (const evaluation of data.evaluations) {
                    const container = document.getElementById(`evaluation-container-${evaluation.exercise_id}`);
                    if (container) {
                        container.innerHTML = createEvaluationHTML(evaluation);
                    }
                }
            }
        } else if (response.status === 400) {
            const errorData = await response.json();
            for (const exercise of exercises) {
                const container = document.getElementById(`evaluation-container-${exercise.id}`);
                if (container) {
                    container.innerHTML = createInfoEvaluationHTML(errorData.message || '请先填写个人档案以获取个性化评估');
                }
            }
        } else {
            const errorData = await response.json();
            for (const exercise of exercises) {
                const container = document.getElementById(`evaluation-container-${exercise.id}`);
                if (container) {
                    container.innerHTML = createErrorEvaluationHTML(errorData.message || '获取评估失败');
                }
            }
        }
    } catch (error) {
        console.error('Error loading evaluations:', error);
        for (const exercise of exercises) {
            const container = document.getElementById(`evaluation-container-${exercise.id}`);
            if (container) {
                container.innerHTML = createErrorEvaluationHTML('获取评估时出现错误，请稍后重试');
            }
        }
    }
}

function getVideoEmbed(videoUrl) {
    if (!videoUrl) return '';
    
    const youtubeMatch = videoUrl.match(/(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([a-zA-Z0-9_-]{11})/);
    if (youtubeMatch) {
        return `<iframe src="https://www.youtube.com/embed/${youtubeMatch[1]}" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>`;
    }
    
    const bilibiliMatch = videoUrl.match(/bilibili\.com\/video\/(BV[a-zA-Z0-9]+)/);
    if (bilibiliMatch) {
        return `<iframe src="//player.bilibili.com/player.html?bvid=${bilibiliMatch[1]}&page=1" scrolling="no" border="0" frameborder="no" framespacing="0" allowfullscreen="true"></iframe>`;
    }
    
    return `<a href="${videoUrl}" target="_blank" class="btn btn-outline-primary">
        <i class="bi bi-play-circle"></i> 观看教学视频
    </a>`;
}

function getDifficultyText(difficulty) {
    const map = {
        'beginner': '初级',
        'intermediate': '中级',
        'advanced': '高级'
    };
    return map[difficulty] || '初级';
}

function formatSteps(steps) {
    if (!steps) return '';
    
    const lines = steps.trim().split('\n');
    if (lines.length > 1) {
        return `<ul class="list-unstyled mb-0">${lines.map(line => 
            `<li class="mb-1">${line.replace(/^\d+\.\s*/, '')}</li>`
        ).join('')}</ul>`;
    }
    return steps;
}

function loadUserProfile() {
    fetch('/api/user/profile')
        .then(response => {
            if (response.ok) {
                return response.json();
            }
            return null;
        })
        .then(data => {
            if (data) {
                userProfile = data;
                populateProfileForm(data);
            } else {
                userProfile = null;
            }
        })
        .catch(error => console.error('Error loading profile:', error));
}

function populateProfileForm(data) {
    const fields = ['name', 'age', 'gender', 'height', 'weight', 
                    'fitness_level', 'goals', 'workout_frequency', 
                    'available_equipment', 'health_conditions'];
    
    fields.forEach(field => {
        const element = document.getElementById(field);
        if (element && data[field] !== null && data[field] !== undefined) {
            element.value = data[field];
        }
    });
}

function saveUserProfile(event) {
    event.preventDefault();
    
    const formData = {
        name: document.getElementById('name').value || null,
        age: document.getElementById('age').value ? parseInt(document.getElementById('age').value) : null,
        gender: document.getElementById('gender').value || null,
        height: document.getElementById('height').value ? parseFloat(document.getElementById('height').value) : null,
        weight: document.getElementById('weight').value ? parseFloat(document.getElementById('weight').value) : null,
        fitness_level: document.getElementById('fitness_level').value || null,
        goals: document.getElementById('goals').value || null,
        workout_frequency: document.getElementById('workout_frequency').value || null,
        available_equipment: document.getElementById('available_equipment').value || null,
        health_conditions: document.getElementById('health_conditions').value || null
    };
    
    fetch('/api/user/profile', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(formData)
    })
    .then(response => response.json())
    .then(data => {
        userProfile = data;
        showToast('个人档案已保存！现在可以查看个性化动作评估了。', 'success');
        
        if (currentMuscle) {
            refreshEvaluationsInModal();
        }
    })
    .catch(error => {
        console.error('Error saving profile:', error);
        showToast('保存失败，请重试', 'error');
    });
}

function refreshEvaluationsInModal() {
    if (!currentMuscle || !currentMuscle.exercises) return;
    
    const exercises = currentMuscle.exercises;
    for (const exercise of exercises) {
        const container = document.getElementById(`evaluation-container-${exercise.id}`);
        if (container) {
            container.innerHTML = createLoadingEvaluationHTML();
        }
    }
    
    loadAndDisplayEvaluations(currentMuscle.id, exercises);
}

async function generateWorkoutPlan() {
    const loadingEl = document.getElementById('plan-loading');
    const resultEl = document.getElementById('plan-result');
    const btn = document.getElementById('generate-plan-btn');
    
    loadingEl.style.display = 'block';
    resultEl.style.display = 'none';
    btn.disabled = true;
    
    try {
        const response = await fetch('/api/user/generate-plan', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        if (response.ok) {
            const data = await response.json();
            
            if (typeof marked !== 'undefined') {
                resultEl.innerHTML = marked.parse(data.plan);
            } else {
                resultEl.innerHTML = `<pre>${data.plan}</pre>`;
            }
            
            loadingEl.style.display = 'none';
            resultEl.style.display = 'block';
        } else {
            const errorData = await response.json();
            resultEl.innerHTML = `<div class="alert alert-danger">${errorData.error}</div>`;
            loadingEl.style.display = 'none';
            resultEl.style.display = 'block';
        }
    } catch (error) {
        console.error('Error generating plan:', error);
        resultEl.innerHTML = `<div class="alert alert-danger">生成计划时出错：${error.message}</div>`;
        loadingEl.style.display = 'none';
        resultEl.style.display = 'block';
    }
    
    btn.disabled = false;
}

function showToast(message, type = 'info') {
    const toastContainer = document.createElement('div');
    toastContainer.className = 'position-fixed bottom-0 end-0 p-3';
    toastContainer.style.zIndex = '11';
    
    const bgColor = type === 'success' ? 'bg-success' : type === 'error' ? 'bg-danger' : 'bg-info';
    
    toastContainer.innerHTML = `
        <div class="toast ${bgColor} text-white" role="alert">
            <div class="toast-body">
                ${message}
            </div>
        </div>
    `;
    
    document.body.appendChild(toastContainer);
    
    const toast = new bootstrap.Toast(toastContainer.querySelector('.toast'));
    toast.show();
    
    setTimeout(() => {
        toastContainer.remove();
    }, 5000);
}

function setDefaultDate() {
    const today = new Date();
    const dateStr = today.toISOString().split('T')[0];
    document.getElementById('log-date').value = dateStr;
}

async function submitWorkoutLog(event) {
    event.preventDefault();
    
    const formData = {
        date: document.getElementById('log-date').value,
        workout_plan: document.getElementById('log-workout-plan').value,
        exercises_completed: document.getElementById('log-exercises-completed').value || null,
        duration_minutes: document.getElementById('log-duration').value ? parseInt(document.getElementById('log-duration').value) : null,
        calories_burned: document.getElementById('log-calories').value ? parseInt(document.getElementById('log-calories').value) : null,
        notes: document.getElementById('log-notes').value || null
    };
    
    try {
        const response = await fetch('/api/workout/logs', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });
        
        if (response.ok) {
            const data = await response.json();
            showToast('打卡成功！💪', 'success');
            workoutLogModal.hide();
            document.getElementById('workout-log-form').reset();
            setDefaultDate();
            loadWorkoutLogs();
        } else {
            const errorData = await response.json();
            showToast(errorData.error || '打卡失败，请重试', 'error');
        }
    } catch (error) {
        console.error('Error submitting workout log:', error);
        showToast('打卡失败，请重试', 'error');
    }
}

async function loadWorkoutLogs() {
    try {
        const response = await fetch('/api/workout/logs');
        if (response.ok) {
            const logs = await response.json();
            renderWorkoutLogs(logs);
        } else {
            console.error('Failed to load workout logs');
        }
    } catch (error) {
        console.error('Error loading workout logs:', error);
    }
}

function renderWorkoutLogs(logs) {
    const container = document.getElementById('workout-logs-container');
    
    if (logs.length === 0) {
        container.innerHTML = `
            <div class="alert alert-info text-center">
                暂无打卡记录，点击"今日打卡"开始记录您的锻炼！
            </div>
        `;
        return;
    }
    
    container.innerHTML = logs.map(log => `
        <div class="card workout-log-card mb-3">
            <div class="card-header d-flex justify-content-between align-items-center">
                <div>
                    <strong>📅 ${formatDate(log.date)}</strong>
                </div>
                <div class="d-flex gap-2">
                    ${log.duration_minutes ? `<span class="badge bg-secondary">⏱️ ${log.duration_minutes}分钟</span>` : ''}
                    ${log.calories_burned ? `<span class="badge bg-warning text-dark">🔥 ${log.calories_burned}卡路里</span>` : ''}
                    <button class="btn btn-sm btn-outline-danger" onclick="deleteWorkoutLog(${log.id})">
                        删除
                    </button>
                </div>
            </div>
            <div class="card-body">
                <div class="mb-2">
                    <strong>锻炼计划：</strong>
                    <p class="mb-1">${log.workout_plan}</p>
                </div>
                ${log.exercises_completed ? `
                    <div class="mb-2">
                        <strong>完成的动作：</strong>
                        <p class="mb-1 text-muted">${log.exercises_completed}</p>
                    </div>
                ` : ''}
                ${log.notes ? `
                    <div>
                        <strong>备注：</strong>
                        <p class="mb-0 text-muted">${log.notes}</p>
                    </div>
                ` : ''}
            </div>
        </div>
    `).join('');
}

function formatDate(dateStr) {
    const date = new Date(dateStr);
    const year = date.getFullYear();
    const month = date.getMonth() + 1;
    const day = date.getDate();
    const weekDays = ['周日', '周一', '周二', '周三', '周四', '周五', '周六'];
    const weekDay = weekDays[date.getDay()];
    return `${year}年${month}月${day}日 ${weekDay}`;
}

async function deleteWorkoutLog(logId) {
    if (!confirm('确定要删除这条打卡记录吗？')) {
        return;
    }
    
    try {
        const response = await fetch(`/api/workout/logs/${logId}`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            showToast('记录已删除', 'success');
            loadWorkoutLogs();
        } else {
            showToast('删除失败，请重试', 'error');
        }
    } catch (error) {
        console.error('Error deleting workout log:', error);
        showToast('删除失败，请重试', 'error');
    }
}

let selectedFile = null;

function initActionAnalysis() {
    const uploadArea = document.getElementById('upload-area');
    const fileInput = document.getElementById('file-upload');
    const chooseFileBtn = document.getElementById('choose-file-btn');
    const removeFileBtn = document.getElementById('remove-file-btn');
    const analyzeBtn = document.getElementById('analyze-btn');
    
    if (chooseFileBtn) {
        chooseFileBtn.addEventListener('click', function() {
            fileInput.click();
        });
    }
    
    if (fileInput) {
        fileInput.addEventListener('change', function(e) {
            if (e.target.files.length > 0) {
                handleFileSelection(e.target.files[0]);
            }
        });
    }
    
    if (uploadArea) {
        uploadArea.addEventListener('dragover', function(e) {
            e.preventDefault();
            uploadArea.style.borderColor = '#0d6efd';
            uploadArea.style.backgroundColor = '#f0f7ff';
        });
        
        uploadArea.addEventListener('dragleave', function(e) {
            e.preventDefault();
            uploadArea.style.borderColor = '';
            uploadArea.style.backgroundColor = '';
        });
        
        uploadArea.addEventListener('drop', function(e) {
            e.preventDefault();
            uploadArea.style.borderColor = '';
            uploadArea.style.backgroundColor = '';
            
            if (e.dataTransfer.files.length > 0) {
                handleFileSelection(e.dataTransfer.files[0]);
            }
        });
    }
    
    if (removeFileBtn) {
        removeFileBtn.addEventListener('click', function() {
            clearFileSelection();
        });
    }
    
    if (analyzeBtn) {
        analyzeBtn.addEventListener('click', analyzeAction);
    }
}

function handleFileSelection(file) {
    const allowedTypes = ['image/jpeg', 'image/png', 'image/gif', 'video/mp4', 'video/quicktime', 'video/x-msvideo'];
    const filePreview = document.getElementById('file-preview');
    const fileInfo = document.getElementById('file-info');
    const analyzeBtn = document.getElementById('analyze-btn');
    
    if (!allowedTypes.includes(file.type) && !file.type.startsWith('image/') && !file.type.startsWith('video/')) {
        showToast('不支持的文件类型，请上传图片或视频', 'error');
        return;
    }
    
    const maxSize = 50 * 1024 * 1024;
    if (file.size > maxSize) {
        showToast('文件过大，最大支持50MB', 'error');
        return;
    }
    
    selectedFile = file;
    
    const fileType = file.type.startsWith('image/') ? '图片' : '视频';
    const fileSizeMB = (file.size / (1024 * 1024)).toFixed(2);
    
    fileInfo.innerHTML = `
        <strong>${file.name}</strong><br>
        <small class="text-muted">${fileType} - ${fileSizeMB} MB</small>
    `;
    
    filePreview.style.display = 'block';
    analyzeBtn.disabled = false;
}

function clearFileSelection() {
    const fileInput = document.getElementById('file-upload');
    const filePreview = document.getElementById('file-preview');
    const analyzeBtn = document.getElementById('analyze-btn');
    
    selectedFile = null;
    fileInput.value = '';
    filePreview.style.display = 'none';
    analyzeBtn.disabled = true;
}

async function analyzeAction() {
    if (!selectedFile) {
        showToast('请先选择文件', 'error');
        return;
    }
    
    const analyzeBtn = document.getElementById('analyze-btn');
    const analysisResult = document.getElementById('analysis-result');
    const exerciseType = document.getElementById('exercise-type').value;
    
    analyzeBtn.disabled = true;
    analyzeBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>分析中...';
    
    analysisResult.innerHTML = `
        <div class="text-center py-5">
            <div class="spinner-border text-primary" role="status"></div>
            <p class="mt-3 text-muted">AI正在分析您的动作，请稍候...</p>
        </div>
    `;
    
    const formData = new FormData();
    formData.append('file', selectedFile);
    formData.append('exercise_type', exerciseType);
    
    try {
        const response = await fetch('/api/action/analyze', {
            method: 'POST',
            body: formData
        });
        
        if (response.ok) {
            const data = await response.json();
            renderAnalysisResult(data);
        } else {
            const errorData = await response.json();
            analysisResult.innerHTML = `
                <div class="alert alert-danger">
                    <h6><i class="bi bi-exclamation-triangle me-2"></i>分析失败</h6>
                    <p class="mb-0">${errorData.error || '无法完成分析，请稍后重试'}</p>
                </div>
            `;
        }
    } catch (error) {
        console.error('Error analyzing action:', error);
        analysisResult.innerHTML = `
            <div class="alert alert-danger">
                <h6><i class="bi bi-exclamation-triangle me-2"></i>网络错误</h6>
                <p class="mb-0">请检查网络连接后重试</p>
            </div>
        `;
    }
    
    analyzeBtn.disabled = false;
    analyzeBtn.innerHTML = '<i class="bi bi-robot me-2"></i>开始分析';
}

function renderAnalysisResult(data) {
    const analysisResult = document.getElementById('analysis-result');
    
    if (data.is_valid === false) {
        let errorTitle = '图片验证失败';
        let errorIcon = 'bi-exclamation-triangle';
        let borderColor = 'danger';
        let headerColor = 'danger';
        
        if (data.error_type === 'basic_validation') {
            errorTitle = '文件验证失败';
        } else if (data.error_type === 'content_validation') {
            errorTitle = '内容验证失败';
        } else if (data.error_type === 'ai_error') {
            errorTitle = 'AI分析错误';
            errorIcon = 'bi-x-circle';
        }
        
        analysisResult.innerHTML = `
            <div class="card border-${borderColor}">
                <div class="card-header bg-${headerColor} text-white">
                    <h6 class="mb-0"><i class="bi ${errorIcon} me-2"></i>${errorTitle}</h6>
                </div>
                <div class="card-body">
                    <div class="alert alert-danger mb-0">
                        <h6 class="alert-heading">无法进行动作分析</h6>
                        <p class="mb-0">${data.error_message || '上传的图片不符合健身动作分析要求'}</p>
                    </div>
                    <div class="mt-3">
                        <h6><i class="bi bi-info-circle text-info me-2"></i>请确保：</h6>
                        <ul class="list-group list-group-flush mt-2">
                            <li class="list-group-item">
                                <i class="bi bi-check-circle text-success me-2"></i>
                                图片清晰显示一个人在进行具体的健身锻炼动作
                            </li>
                            <li class="list-group-item">
                                <i class="bi bi-check-circle text-success me-2"></i>
                                不是风景、动物、食物、文字截图、卡通图等无关图片
                            </li>
                            <li class="list-group-item">
                                <i class="bi bi-check-circle text-success me-2"></i>
                                图片尺寸合适（建议 300x300 像素以上）
                            </li>
                            <li class="list-group-item">
                                <i class="bi bi-check-circle text-success me-2"></i>
                                图片不是模糊不清或过于抽象的
                            </li>
                        </ul>
                    </div>
                </div>
            </div>
        `;
        return;
    }
    
    if (data.simulation_mode === true) {
        analysisResult.innerHTML = `
            <div class="card border-warning">
                <div class="card-header bg-warning text-dark">
                    <h6 class="mb-0"><i class="bi bi-exclamation-triangle me-2"></i>模拟模式</h6>
                </div>
                <div class="card-body">
                    <div class="alert alert-warning mb-0">
                        <h6 class="alert-heading">⚠️ 当前为模拟模式</h6>
                        <p class="mb-2">${data.overall_assessment || '未配置AI图像分析功能，无法进行真正的图像验证和动作分析。'}</p>
                    </div>
                    
                    ${data.suggestions && data.suggestions.length > 0 ? `
                        <div class="mt-3">
                            <h6><i class="bi bi-gear text-info me-2"></i>如何启用真正的AI分析：</h6>
                            <ul class="list-group list-group-flush mt-2">
                                ${data.suggestions.map(suggestion => `
                                    <li class="list-group-item">
                                        <i class="bi bi-arrow-right-circle text-primary me-2"></i>
                                        ${suggestion}
                                    </li>
                                `).join('')}
                            </ul>
                        </div>
                    ` : ''}
                    
                    <div class="mt-3 p-3 bg-light rounded">
                        <h6 class="mb-2"><i class="bi bi-lightbulb text-warning me-2"></i>模拟模式说明：</h6>
                        <p class="text-muted mb-0 small">
                            在模拟模式下，系统无法：<br>
                            1. 验证图片是否真的是健身动作照片<br>
                            2. 分析动作的准确性和姿势问题<br>
                            3. 提供个性化的改进建议<br>
                            请配置OpenAI API密钥以获得完整功能。
                        </p>
                    </div>
                </div>
            </div>
        `;
        return;
    }
    
    let scoreColor = 'success';
    if (data.accuracy_score < 60) {
        scoreColor = 'danger';
    } else if (data.accuracy_score < 80) {
        scoreColor = 'warning';
    }
    
    let issuesHtml = '';
    if (data.issues && data.issues.length > 0) {
        issuesHtml = `
            <div class="mt-3">
                <h6><i class="bi bi-exclamation-circle text-warning me-2"></i>发现的问题：</h6>
                <ul class="list-group list-group-flush">
                    ${data.issues.map(issue => `
                        <li class="list-group-item">
                            <div class="d-flex align-items-start">
                                <i class="bi bi-dash-circle text-danger me-2 mt-1"></i>
                                <div>
                                    <strong>${issue.area || '问题'}</strong>
                                    <p class="mb-0 text-muted">${issue.description || issue}</p>
                                </div>
                            </div>
                        </li>
                    `).join('')}
                </ul>
            </div>
        `;
    }
    
    let suggestionsHtml = '';
    if (data.suggestions && data.suggestions.length > 0) {
        suggestionsHtml = `
            <div class="mt-3">
                <h6><i class="bi bi-lightbulb text-info me-2"></i>改进建议：</h6>
                <ul class="list-group list-group-flush">
                    ${data.suggestions.map(suggestion => `
                        <li class="list-group-item">
                            <div class="d-flex align-items-start">
                                <i class="bi bi-check-circle text-success me-2 mt-1"></i>
                                <span>${suggestion}</span>
                            </div>
                        </li>
                    `).join('')}
                </ul>
            </div>
        `;
    }
    
    analysisResult.innerHTML = `
        <div class="card border-${scoreColor}">
            <div class="card-header bg-${scoreColor} text-white">
                <h6 class="mb-0">分析结果</h6>
            </div>
            <div class="card-body">
                <div class="text-center mb-3">
                    <div class="display-4 text-${scoreColor} fw-bold">${data.accuracy_score || 0}%</div>
                    <p class="text-muted mb-0">动作准确率</p>
                </div>
                
                ${data.exercise_name ? `
                    <div class="alert alert-info">
                        <strong>识别动作：</strong>${data.exercise_name}
                    </div>
                ` : ''}
                
                ${data.overall_assessment ? `
                    <div class="mb-3">
                        <h6><i class="bi bi-chat-square-text me-2"></i>整体评估：</h6>
                        <p class="text-muted mb-0">${data.overall_assessment}</p>
                    </div>
                ` : ''}
                
                ${issuesHtml}
                ${suggestionsHtml}
            </div>
        </div>
    `;
}

let currentHeatmapView = 'back';
let heatmapData = null;

function initMuscleHeatmap() {
    const generateBtn = document.getElementById('generate-heatmap-btn');
    const frontViewBtn = document.getElementById('front-view-btn');
    const backViewBtn = document.getElementById('back-view-btn');
    const workoutDate = document.getElementById('workout-date');
    
    if (workoutDate) {
        const today = new Date().toISOString().split('T')[0];
        workoutDate.value = today;
    }
    
    if (generateBtn) {
        generateBtn.addEventListener('click', generateHeatmap);
    }
    
    if (frontViewBtn) {
        frontViewBtn.addEventListener('click', function() {
            currentHeatmapView = 'front';
            updateHeatmapView();
        });
    }
    
    if (backViewBtn) {
        backViewBtn.addEventListener('click', function() {
            currentHeatmapView = 'back';
            updateHeatmapView();
        });
    }
}

async function generateHeatmap() {
    const fatigueLevel = document.querySelector('input[name="fatigue-level"]:checked');
    const generateBtn = document.getElementById('generate-heatmap-btn');
    
    if (!fatigueLevel) {
        showToast('请选择整体疲惫程度', 'error');
        return;
    }
    
    const selectedMuscles = [];
    const muscleCheckboxes = document.querySelectorAll('#muscle-heatmap input[type="checkbox"]:checked');
    muscleCheckboxes.forEach(checkbox => {
        selectedMuscles.push(checkbox.value);
    });
    
    if (selectedMuscles.length === 0) {
        showToast('请至少选择一个主要锻炼部位', 'error');
        return;
    }
    
    generateBtn.disabled = true;
    generateBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>生成中...';
    
    const formData = {
        date: document.getElementById('workout-date').value,
        duration_minutes: document.getElementById('workout-duration').value ? parseInt(document.getElementById('workout-duration').value) : null,
        fatigue_level: parseInt(fatigueLevel.value),
        muscles: selectedMuscles,
        notes: document.getElementById('workout-notes').value || null
    };
    
    try {
        const response = await fetch('/api/heatmap/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });
        
        if (response.ok) {
            heatmapData = await response.json();
            renderHeatmap();
        } else {
            const errorData = await response.json();
            showToast(errorData.error || '生成热力图失败', 'error');
        }
    } catch (error) {
        console.error('Error generating heatmap:', error);
        showToast('生成热力图时出错，请重试', 'error');
    }
    
    generateBtn.disabled = false;
    generateBtn.innerHTML = '<i class="bi bi-fire me-2"></i>生成肌肉热力图';
}

function renderHeatmap() {
    const heatmapContainer = document.getElementById('heatmap-container');
    const heatmapLegend = document.getElementById('heatmap-legend');
    const frontViewBtn = document.getElementById('front-view-btn');
    const backViewBtn = document.getElementById('back-view-btn');
    
    frontViewBtn.disabled = false;
    backViewBtn.disabled = false;
    heatmapLegend.style.display = 'block';
    
    updateHeatmapView();
}

function updateHeatmapView() {
    if (!heatmapData) return;
    
    const heatmapContainer = document.getElementById('heatmap-container');
    const frontViewBtn = document.getElementById('front-view-btn');
    const backViewBtn = document.getElementById('back-view-btn');
    
    if (currentHeatmapView === 'front') {
        frontViewBtn.className = 'btn btn-primary btn-sm';
        backViewBtn.className = 'btn btn-outline-secondary btn-sm';
    } else {
        frontViewBtn.className = 'btn btn-outline-primary btn-sm';
        backViewBtn.className = 'btn btn-secondary btn-sm';
    }
    
    const muscleFatigue = heatmapData.muscle_fatigue || {};
    
    heatmapContainer.innerHTML = `
        <div class="muscle-diagram position-relative" id="heatmap-${currentHeatmapView}-view">
            ${getSvgWithHeatmap(currentHeatmapView, muscleFatigue)}
        </div>
        
        <div class="mt-3">
            <h6><i class="bi bi-info-circle me-2"></i>疲劳程度说明：</h6>
            <div class="row">
                ${Object.entries(muscleFatigue).map(([muscle, data]) => `
                    <div class="col-md-4 mb-2">
                        <div class="d-flex align-items-center">
                            <div class="me-2" style="width: 20px; height: 20px; background-color: ${getHeatmapColor(data.level)}; border-radius: 4px;"></div>
                            <span>${muscle}：${getFatigueLevelText(data.level)}</span>
                        </div>
                    </div>
                `).join('')}
            </div>
        </div>
    `;
}

function getSvgWithHeatmap(view, muscleFatigue) {
    const frontMuscles = {
        '胸大肌': ['muscle-pectoralis-major', 'muscle-pectoralis-minor-left', 'muscle-pectoralis-minor-right', 'muscle-serratus-anterior-left', 'muscle-serratus-anterior-right'],
        '三角肌': ['muscle-deltoids-left', 'muscle-deltoids-right'],
        '肱二头肌': ['muscle-biceps-left', 'muscle-biceps-right'],
        '腹肌': ['muscle-abdominals', 'muscle-obliques-left', 'muscle-obliques-right'],
        '股四头肌': ['muscle-quadriceps-left', 'muscle-quadriceps-right'],
        '小腿肌': ['muscle-calf-left', 'muscle-calf-right', 'muscle-tibialis-anterior-left', 'muscle-tibialis-anterior-right']
    };
    
    const backMuscles = {
        '背阔肌': ['muscle-trapezius', 'muscle-latissimus-dorsi-left', 'muscle-latissimus-dorsi-right', 'muscle-latissimus-dorsi-main', 'muscle-erector-spinae', 'muscle-rhomboids', 'muscle-infraspinatus-left', 'muscle-infraspinatus-right', 'muscle-teres-major-left', 'muscle-teres-major-right', 'muscle-levator-scapulae-left', 'muscle-levator-scapulae-right'],
        '三角肌': ['muscle-deltoids-back-left', 'muscle-deltoids-back-right'],
        '肱三头肌': ['muscle-triceps-left', 'muscle-triceps-right'],
        '臀大肌': ['muscle-gluteus-maximus-left', 'muscle-gluteus-maximus-right', 'muscle-gluteus-medius-left', 'muscle-gluteus-medius-right'],
        '腘绳肌': ['muscle-hamstrings-left', 'muscle-hamstrings-right', 'muscle-biceps-femoris-left', 'muscle-biceps-femoris-right'],
        '小腿肌': ['muscle-calf-back-left', 'muscle-calf-back-right', 'muscle-gastrocnemius-left', 'muscle-gastrocnemius-right', 'muscle-soleus-left', 'muscle-soleus-right']
    };
    
    const muscleMap = view === 'front' ? frontMuscles : backMuscles;
    
    let svgContent = view === 'front' 
        ? document.getElementById('front-body-svg')?.outerHTML 
        : document.getElementById('back-body-svg')?.outerHTML;
    
    if (!svgContent) {
        return `
            <div class="alert alert-info text-center">
                <i class="bi bi-thermometer" style="font-size: 3rem;"></i>
                <p class="mt-2 mb-0">热力图已生成，切换视图查看前后对比</p>
            </div>
        `;
    }
    
    const parser = new DOMParser();
    const doc = parser.parseFromString(svgContent, 'image/svg+xml');
    const svg = doc.querySelector('svg');
    
    Object.entries(muscleMap).forEach(([muscleName, elementIds]) => {
        const fatigueData = muscleFatigue[muscleName];
        const color = fatigueData ? getHeatmapColor(fatigueData.level) : '#90EE90';
        const opacity = fatigueData ? 0.7 + (fatigueData.level * 0.075) : 0.4;
        
        elementIds.forEach(id => {
            const element = svg.getElementById(id);
            if (element) {
                const shapes = element.querySelectorAll('ellipse, rect, path');
                shapes.forEach(shape => {
                    shape.style.fill = color;
                    shape.style.opacity = opacity;
                });
            }
        });
    });
    
    return svg.outerHTML;
}

function getHeatmapColor(level) {
    const colors = {
        1: '#90EE90',
        2: '#FFFF00',
        3: '#FFA500',
        4: '#FF4500',
        5: '#8B0000'
    };
    return colors[level] || colors[1];
}

function getFatigueLevelText(level) {
    const texts = {
        1: '轻松',
        2: '轻度疲劳',
        3: '中度疲劳',
        4: '重度疲劳',
        5: '精疲力竭'
    };
    return texts[level] || '未知';
}
