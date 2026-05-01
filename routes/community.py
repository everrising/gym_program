from flask import Blueprint, request, jsonify, session, g
from extensions import db
from models.community import (
    CommunityUser,
    Post,
    PostImage,
    Comment,
    Like,
    CommentLike,
    Follow,
    Tag,
    PostTag
)
from services.ai_service import summarize_video_content
from models.exercise import Exercise
from functools import wraps
import os
import uuid
from datetime import datetime, timedelta
from werkzeug.utils import secure_filename
from config import Config

community = Blueprint('community', __name__, url_prefix='/api/community')

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_current_user():
    user_id = session.get('community_user_id')
    if user_id:
        return CommunityUser.query.get(user_id)
    return None

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user = get_current_user()
        if not user:
            return jsonify({'error': '请先登录'}), 401
        g.current_user = user
        return f(*args, **kwargs)
    return decorated_function


@community.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '')
    
    if not username or not password:
        return jsonify({'error': '用户名和密码不能为空'}), 400
    
    if len(username) < 3 or len(username) > 20:
        return jsonify({'error': '用户名长度必须在3-20个字符之间'}), 400
    
    if len(password) < 6:
        return jsonify({'error': '密码长度至少6个字符'}), 400
    
    if CommunityUser.query.filter_by(username=username).first():
        return jsonify({'error': '用户名已存在'}), 400
    
    if email and CommunityUser.query.filter_by(email=email).first():
        return jsonify({'error': '邮箱已被注册'}), 400
    
    user = CommunityUser(
        username=username,
        email=email or None,
        display_name=username
    )
    user.set_password(password)
    
    db.session.add(user)
    db.session.commit()
    
    session['community_user_id'] = user.id
    
    return jsonify({
        'message': '注册成功',
        'user': user.to_dict()
    }), 201


@community.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    username = data.get('username', '').strip()
    password = data.get('password', '')
    
    if not username or not password:
        return jsonify({'error': '用户名和密码不能为空'}), 400
    
    user = CommunityUser.query.filter_by(username=username).first()
    
    if not user or not user.check_password(password):
        return jsonify({'error': '用户名或密码错误'}), 401
    
    if not user.is_active:
        return jsonify({'error': '账户已被禁用'}), 403
    
    session['community_user_id'] = user.id
    
    return jsonify({
        'message': '登录成功',
        'user': user.to_dict()
    })


@community.route('/logout', methods=['POST'])
def logout():
    session.pop('community_user_id', None)
    return jsonify({'message': '已登出'})


@community.route('/me', methods=['GET'])
@login_required
def get_current_user_info():
    user = g.current_user
    return jsonify(user.to_dict(include_email=True))


@community.route('/me', methods=['PUT'])
@login_required
def update_profile():
    user = g.current_user
    data = request.get_json()
    
    allowed_fields = ['display_name', 'bio', 'avatar', 'fitness_level', 'primary_goal']
    
    for field in allowed_fields:
        if field in data:
            setattr(user, field, data[field])
    
    db.session.commit()
    
    return jsonify({
        'message': '个人资料已更新',
        'user': user.to_dict(include_email=True)
    })


@community.route('/users/<username>', methods=['GET'])
def get_user_profile(username):
    user = CommunityUser.query.filter_by(username=username).first()
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    current_user = get_current_user()
    
    data = user.to_dict()
    
    if current_user and current_user.id != user.id:
        data['is_following'] = current_user.is_following(user)
    
    return jsonify(data)


@community.route('/users/<username>/follow', methods=['POST'])
@login_required
def follow_user(username):
    current_user = g.current_user
    user_to_follow = CommunityUser.query.filter_by(username=username).first()
    
    if not user_to_follow:
        return jsonify({'error': '用户不存在'}), 404
    
    if current_user.id == user_to_follow.id:
        return jsonify({'error': '不能关注自己'}), 400
    
    if current_user.is_following(user_to_follow):
        return jsonify({'message': '已经关注该用户'})
    
    current_user.follow(user_to_follow)
    db.session.commit()
    
    return jsonify({'message': '关注成功'})


@community.route('/users/<username>/follow', methods=['DELETE'])
@login_required
def unfollow_user(username):
    current_user = g.current_user
    user_to_unfollow = CommunityUser.query.filter_by(username=username).first()
    
    if not user_to_unfollow:
        return jsonify({'error': '用户不存在'}), 404
    
    if not current_user.is_following(user_to_unfollow):
        return jsonify({'message': '未关注该用户'})
    
    current_user.unfollow(user_to_unfollow)
    db.session.commit()
    
    return jsonify({'message': '已取消关注'})


@community.route('/users/<username>/posts', methods=['GET'])
def get_user_posts(username):
    user = CommunityUser.query.filter_by(username=username).first()
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = Post.query.filter_by(user_id=user.id)\
        .order_by(Post.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    current_user = get_current_user()
    
    posts = []
    for post in pagination.items:
        posts.append(post.to_dict(current_user=current_user))
    
    return jsonify({
        'posts': posts,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })


@community.route('/users/<username>/followers', methods=['GET'])
def get_followers(username):
    user = CommunityUser.query.filter_by(username=username).first()
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = Follow.query.filter_by(following_id=user.id)\
        .order_by(Follow.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    followers = []
    for follow in pagination.items:
        follower = CommunityUser.query.get(follow.follower_id)
        if follower:
            followers.append(follower.to_dict())
    
    return jsonify({
        'followers': followers,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })


@community.route('/users/<username>/following', methods=['GET'])
def get_following(username):
    user = CommunityUser.query.filter_by(username=username).first()
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = Follow.query.filter_by(follower_id=user.id)\
        .order_by(Follow.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    following = []
    for follow in pagination.items:
        following_user = CommunityUser.query.get(follow.following_id)
        if following_user:
            following.append(following_user.to_dict())
    
    return jsonify({
        'following': following,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })


@community.route('/feed', methods=['GET'])
@login_required
def get_feed():
    current_user = g.current_user
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    following_ids = [f.following_id for f in current_user.following]
    following_ids.append(current_user.id)
    
    pagination = Post.query.filter(Post.user_id.in_(following_ids))\
        .order_by(Post.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    posts = []
    for post in pagination.items:
        posts.append(post.to_dict(current_user=current_user))
    
    return jsonify({
        'posts': posts,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })


@community.route('/posts', methods=['GET'])
def get_all_posts():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = Post.query\
        .order_by(Post.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    current_user = get_current_user()
    
    posts = []
    for post in pagination.items:
        posts.append(post.to_dict(current_user=current_user))
    
    return jsonify({
        'posts': posts,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })


@community.route('/posts', methods=['POST'])
@login_required
def create_post():
    current_user = g.current_user
    
    content = request.form.get('content', '').strip()
    images = request.files.getlist('images')
    
    if not content and not images:
        return jsonify({'error': '帖子内容或图片不能为空'}), 400
    
    post = Post(
        user_id=current_user.id,
        content=content
    )
    db.session.add(post)
    db.session.flush()
    
    if images:
        upload_folder = os.path.join('static', 'uploads', 'posts')
        os.makedirs(upload_folder, exist_ok=True)
        
        for i, image in enumerate(images):
            if image and allowed_file(image.filename):
                filename = secure_filename(image.filename)
                unique_filename = f"{uuid.uuid4().hex}_{filename}"
                filepath = os.path.join(upload_folder, unique_filename)
                image.save(filepath)
                
                post_image = PostImage(
                    post_id=post.id,
                    image_url=f'/static/uploads/posts/{unique_filename}',
                    image_path=filepath,
                    order=i
                )
                db.session.add(post_image)
    
    db.session.commit()
    
    return jsonify({
        'message': '发帖成功',
        'post': post.to_dict(current_user=current_user)
    }), 201


@community.route('/posts/<int:post_id>', methods=['GET'])
def get_post(post_id):
    post = Post.query.get(post_id)
    
    if not post:
        return jsonify({'error': '帖子不存在'}), 404
    
    current_user = get_current_user()
    
    return jsonify(post.to_dict(current_user=current_user))


@community.route('/posts/<int:post_id>', methods=['PUT'])
@login_required
def update_post(post_id):
    current_user = g.current_user
    post = Post.query.get(post_id)
    
    if not post:
        return jsonify({'error': '帖子不存在'}), 404
    
    if post.user_id != current_user.id and not current_user.is_admin:
        return jsonify({'error': '无权限编辑此帖子'}), 403
    
    data = request.get_json()
    content = data.get('content', '').strip()
    
    if not content:
        return jsonify({'error': '帖子内容不能为空'}), 400
    
    post.content = content
    db.session.commit()
    
    return jsonify({
        'message': '帖子已更新',
        'post': post.to_dict(current_user=current_user)
    })


@community.route('/posts/<int:post_id>', methods=['DELETE'])
@login_required
def delete_post(post_id):
    current_user = g.current_user
    post = Post.query.get(post_id)
    
    if not post:
        return jsonify({'error': '帖子不存在'}), 404
    
    if post.user_id != current_user.id and not current_user.is_admin:
        return jsonify({'error': '无权限删除此帖子'}), 403
    
    db.session.delete(post)
    db.session.commit()
    
    return jsonify({'message': '帖子已删除'})


@community.route('/posts/<int:post_id>/like', methods=['POST'])
@login_required
def like_post(post_id):
    current_user = g.current_user
    post = Post.query.get(post_id)
    
    if not post:
        return jsonify({'error': '帖子不存在'}), 404
    
    if current_user.has_liked_post(post):
        return jsonify({'message': '已经点赞'})
    
    current_user.like_post(post)
    db.session.commit()
    
    return jsonify({'message': '点赞成功'})


@community.route('/posts/<int:post_id>/like', methods=['DELETE'])
@login_required
def unlike_post(post_id):
    current_user = g.current_user
    post = Post.query.get(post_id)
    
    if not post:
        return jsonify({'error': '帖子不存在'}), 404
    
    if not current_user.has_liked_post(post):
        return jsonify({'message': '未点赞'})
    
    current_user.unlike_post(post)
    db.session.commit()
    
    return jsonify({'message': '已取消点赞'})


@community.route('/posts/<int:post_id>/comments', methods=['GET'])
def get_comments(post_id):
    post = Post.query.get(post_id)
    
    if not post:
        return jsonify({'error': '帖子不存在'}), 404
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = Comment.query.filter_by(
        post_id=post_id,
        parent_id=None,
        is_deleted=False
    ).order_by(Comment.created_at.desc())\
     .paginate(page=page, per_page=per_page, error_out=False)
    
    current_user = get_current_user()
    
    comments = []
    for comment in pagination.items:
        comments.append(comment.to_dict(current_user=current_user))
    
    return jsonify({
        'comments': comments,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })


@community.route('/posts/<int:post_id>/comments', methods=['POST'])
@login_required
def create_comment(post_id):
    current_user = g.current_user
    post = Post.query.get(post_id)
    
    if not post:
        return jsonify({'error': '帖子不存在'}), 404
    
    data = request.get_json()
    content = data.get('content', '').strip()
    parent_id = data.get('parent_id')
    
    if not content:
        return jsonify({'error': '评论内容不能为空'}), 400
    
    if parent_id:
        parent_comment = Comment.query.get(parent_id)
        if not parent_comment or parent_comment.post_id != post_id:
            return jsonify({'error': '父评论不存在'}), 404
    
    comment = Comment(
        post_id=post_id,
        user_id=current_user.id,
        content=content,
        parent_id=parent_id
    )
    db.session.add(comment)
    db.session.commit()
    
    return jsonify({
        'message': '评论成功',
        'comment': comment.to_dict(current_user=current_user)
    }), 201


@community.route('/comments/<int:comment_id>', methods=['PUT'])
@login_required
def update_comment(comment_id):
    current_user = g.current_user
    comment = Comment.query.get(comment_id)
    
    if not comment:
        return jsonify({'error': '评论不存在'}), 404
    
    if comment.user_id != current_user.id and not current_user.is_admin:
        return jsonify({'error': '无权限编辑此评论'}), 403
    
    data = request.get_json()
    content = data.get('content', '').strip()
    
    if not content:
        return jsonify({'error': '评论内容不能为空'}), 400
    
    comment.content = content
    db.session.commit()
    
    return jsonify({
        'message': '评论已更新',
        'comment': comment.to_dict(current_user=current_user)
    })


@community.route('/comments/<int:comment_id>', methods=['DELETE'])
@login_required
def delete_comment(comment_id):
    current_user = g.current_user
    comment = Comment.query.get(comment_id)
    
    if not comment:
        return jsonify({'error': '评论不存在'}), 404
    
    if comment.user_id != current_user.id and not current_user.is_admin:
        return jsonify({'error': '无权限删除此评论'}), 403
    
    comment.is_deleted = True
    db.session.commit()
    
    return jsonify({'message': '评论已删除'})


@community.route('/comments/<int:comment_id>/like', methods=['POST'])
@login_required
def like_comment(comment_id):
    current_user = g.current_user
    comment = Comment.query.get(comment_id)
    
    if not comment:
        return jsonify({'error': '评论不存在'}), 404
    
    existing = CommentLike.query.filter_by(
        user_id=current_user.id,
        comment_id=comment_id
    ).first()
    
    if existing:
        return jsonify({'message': '已经点赞'})
    
    like = CommentLike(
        user_id=current_user.id,
        comment_id=comment_id
    )
    db.session.add(like)
    db.session.commit()
    
    return jsonify({'message': '点赞成功'})


@community.route('/comments/<int:comment_id>/like', methods=['DELETE'])
@login_required
def unlike_comment(comment_id):
    current_user = g.current_user
    
    like = CommentLike.query.filter_by(
        user_id=current_user.id,
        comment_id=comment_id
    ).first()
    
    if not like:
        return jsonify({'message': '未点赞'})
    
    db.session.delete(like)
    db.session.commit()
    
    return jsonify({'message': '已取消点赞'})


@community.route('/exercises/<int:exercise_id>/summarize', methods=['POST'])
@login_required
def summarize_exercise_video(exercise_id):
    exercise = Exercise.query.get(exercise_id)
    
    if not exercise:
        return jsonify({'error': '动作不存在'}), 404
    
    result = summarize_video_content(
        exercise_name=exercise.name,
        video_description=exercise.description or '',
        steps=exercise.steps or '',
        tips=exercise.tips or ''
    )
    
    return jsonify(result)


@community.route('/search/users', methods=['GET'])
def search_users():
    query = request.args.get('q', '').strip()
    
    if not query:
        return jsonify({'users': []})
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = CommunityUser.query.filter(
        CommunityUser.username.ilike(f'%{query}%') |
        CommunityUser.display_name.ilike(f'%{query}%')
    ).paginate(page=page, per_page=per_page, error_out=False)
    
    current_user = get_current_user()
    
    users = []
    for user in pagination.items:
        user_data = user.to_dict()
        if current_user and current_user.id != user.id:
            user_data['is_following'] = current_user.is_following(user)
        users.append(user_data)
    
    return jsonify({
        'users': users,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })


@community.route('/search/posts', methods=['GET'])
def search_posts():
    query = request.args.get('q', '').strip()
    
    if not query:
        return jsonify({'posts': []})
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = Post.query.filter(
        Post.content.ilike(f'%{query}%')
    ).order_by(Post.created_at.desc())\
     .paginate(page=page, per_page=per_page, error_out=False)
    
    current_user = get_current_user()
    
    posts = []
    for post in pagination.items:
        posts.append(post.to_dict(current_user=current_user))
    
    return jsonify({
        'posts': posts,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })


@community.route('/trending', methods=['GET'])
def get_trending():
    days = request.args.get('days', 7, type=int)
    limit = request.args.get('limit', 10, type=int)
    
    since_date = datetime.utcnow() - timedelta(days=days)
    
    trending_posts = db.session.query(
        Post,
        (Post.likes.count() + Post.comments.count() * 0.5).label('score')
    ).filter(Post.created_at >= since_date)\
     .order_by(db.desc('score'))\
     .limit(limit)\
     .all()
    
    current_user = get_current_user()
    
    posts = []
    for post, score in trending_posts:
        post_data = post.to_dict(current_user=current_user)
        post_data['trending_score'] = score
        posts.append(post_data)
    
    return jsonify({
        'trending_posts': posts,
        'period_days': days
    })
