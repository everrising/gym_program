let muscles = [];
let currentMuscle = null;
const muscleModal = new bootstrap.Modal(document.getElementById('muscleModal'));

document.addEventListener('DOMContentLoaded', function() {
    loadMuscles();
    initEventListeners();
    loadUserProfile();
});

function initEventListeners() {
    document.getElementById('profile-form').addEventListener('submit', saveUserProfile);
    document.getElementById('generate-plan-btn').addEventListener('click', generateWorkoutPlan);
}

async function loadMuscles() {
    try {
        const response = await fetch('/api/muscles/');
        if (response.ok) {
            muscles = await response.json();
            renderMuscleGroups();
            createMuscleHotspots();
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

function createMuscleHotspots() {
    const frontMap = document.getElementById('front-map');
    const backMap = document.getElementById('back-map');
    
    const frontHotspots = [
        { muscle: '胸大肌', coords: '280,150,320,200', shape: 'rect' },
        { muscle: '三角肌', coords: '240,140,280,170', shape: 'rect' },
        { muscle: '肱二头肌', coords: '200,200,220,260', shape: 'rect' },
        { muscle: '腹肌', coords: '280,220,320,280', shape: 'rect' },
        { muscle: '股四头肌', coords: '260,350,300,430', shape: 'rect' },
        { muscle: '小腿肌', coords: '280,450,300,500', shape: 'rect' }
    ];
    
    const backHotspots = [
        { muscle: '背阔肌', coords: '280,250,320,300', shape: 'rect' },
        { muscle: '三角肌', coords: '240,140,280,170', shape: 'rect' },
        { muscle: '肱三头肌', coords: '200,260,220,320', shape: 'rect' },
        { muscle: '臀大肌', coords: '280,310,320,350', shape: 'rect' },
        { muscle: '腘绳肌', coords: '300,350,340,430', shape: 'rect' },
        { muscle: '小腿肌', coords: '280,450,300,500', shape: 'rect' }
    ];
    
    frontHotspots.forEach(hotspot => {
        const muscle = muscles.find(m => m.name === hotspot.muscle);
        if (muscle) {
            const area = document.createElement('area');
            area.shape = hotspot.shape;
            area.coords = hotspot.coords;
            area.title = muscle.name;
            area.style.cursor = 'pointer';
            area.addEventListener('click', (e) => {
                e.preventDefault();
                showMuscleDetail(muscle.id);
            });
            frontMap.appendChild(area);
        }
    });
    
    backHotspots.forEach(hotspot => {
        const muscle = muscles.find(m => m.name === hotspot.muscle);
        if (muscle) {
            const area = document.createElement('area');
            area.shape = hotspot.shape;
            area.coords = hotspot.coords;
            area.title = muscle.name;
            area.style.cursor = 'pointer';
            area.addEventListener('click', (e) => {
                e.preventDefault();
                showMuscleDetail(muscle.id);
            });
            backMap.appendChild(area);
        }
    });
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
            <div class="card exercise-card">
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
    }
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
                populateProfileForm(data);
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
        showToast('个人档案已保存！', 'success');
    })
    .catch(error => {
        console.error('Error saving profile:', error);
        showToast('保存失败，请重试', 'error');
    });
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
