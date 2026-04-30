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
