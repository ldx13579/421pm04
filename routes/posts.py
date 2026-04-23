from flask import Blueprint, request, jsonify, session
from flask_login import login_required, current_user
from datetime import datetime
from app import db
from models import Post, Like, Comment, User, Notification
import logging

logger = logging.getLogger(__name__)

posts = Blueprint('posts', __name__)

def handle_db_error(e, operation='操作'):
    db.session.rollback()
    logger.error(f'{operation}失败: {str(e)}', exc_info=True)
    return jsonify({
        'success': False,
        'message': f'{operation}失败，请稍后重试'
    }), 500

@posts.route('', methods=['GET'])
def get_posts():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        post_type = request.args.get('type', None)
        keyword = request.args.get('keyword', None)
        user_id = request.args.get('user_id', None, type=int)
        
        query = Post.query.filter_by(status='approved')
        
        if post_type:
            query = query.filter_by(post_type=post_type)
        
        if keyword:
            query = query.filter(Post.content.contains(keyword))
        
        if user_id:
            query = query.filter_by(user_id=user_id)
        
        query = query.order_by(Post.created_at.desc())
        
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'success': True,
            'data': {
                'posts': [post.to_dict() for post in pagination.items],
                'total': pagination.total,
                'pages': pagination.pages,
                'current_page': page,
                'has_next': pagination.has_next,
                'has_prev': pagination.has_prev
            }
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '获取帖子列表')

@posts.route('/<int:post_id>', methods=['GET'])
def get_post(post_id):
    try:
        post = Post.query.filter_by(id=post_id, status='approved').first_or_404()
        
        post.view_count += 1
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': post.to_dict()
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '获取帖子详情')

@posts.route('', methods=['POST'])
@login_required
def create_post():
    if session.get('user_type') == 'admin':
        return jsonify({'success': False, 'message': '管理员不能发布帖子'}), 403
    
    if current_user.is_banned:
        return jsonify({'success': False, 'message': '您的账号已被封禁，无法发布内容'}), 403
    
    try:
        data = request.get_json() or {}
        
        if not data or not data.get('content'):
            return jsonify({'success': False, 'message': '内容不能为空'}), 400
        
        post_type = data.get('post_type', 'confession')
        if post_type not in ['confession', 'wish', 'tucao']:
            post_type = 'confession'
        
        post = Post(
            user_id=current_user.id,
            content=data.get('content').strip(),
            post_type=post_type,
            is_anonymous=data.get('is_anonymous', False),
            status='approved'
        )
        
        db.session.add(post)
        db.session.commit()
        
        logger.info(f'用户 {current_user.username} 发布了帖子 ID: {post.id}')
        
        return jsonify({
            'success': True,
            'message': '发布成功',
            'data': post.to_dict()
        }), 201
        
    except Exception as e:
        return handle_db_error(e, '发布帖子')

@posts.route('/<int:post_id>', methods=['PUT'])
@login_required
def update_post(post_id):
    if session.get('user_type') == 'admin':
        return jsonify({'success': False, 'message': '管理员不能修改帖子'}), 403
    
    try:
        post = Post.query.get_or_404(post_id)
        
        if post.user_id != current_user.id:
            return jsonify({'success': False, 'message': '您无权修改此帖子'}), 403
        
        data = request.get_json() or {}
        
        if data.get('content'):
            post.content = data.get('content').strip()
        
        if 'is_anonymous' in data:
            post.is_anonymous = data.get('is_anonymous')
        
        post.updated_at = datetime.utcnow()
        db.session.commit()
        
        logger.info(f'用户 {current_user.username} 更新了帖子 ID: {post.id}')
        
        return jsonify({
            'success': True,
            'message': '修改成功',
            'data': post.to_dict()
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '修改帖子')

@posts.route('/<int:post_id>', methods=['DELETE'])
@login_required
def delete_post(post_id):
    if session.get('user_type') == 'admin':
        return jsonify({'success': False, 'message': '请使用管理员后台删除帖子'}), 403
    
    try:
        post = Post.query.get_or_404(post_id)
        
        if post.user_id != current_user.id:
            return jsonify({'success': False, 'message': '您无权删除此帖子'}), 403
        
        post_id_val = post.id
        
        db.session.delete(post)
        db.session.commit()
        
        logger.info(f'用户 {current_user.username} 删除了帖子 ID: {post_id_val}')
        
        return jsonify({'success': True, 'message': '删除成功'}), 200
        
    except Exception as e:
        return handle_db_error(e, '删除帖子')

@posts.route('/<int:post_id>/like', methods=['POST'])
@login_required
def toggle_like(post_id):
    if session.get('user_type') == 'admin':
        return jsonify({'success': False, 'message': '管理员不能点赞'}), 403
    
    try:
        post = Post.query.filter_by(id=post_id, status='approved').first_or_404()
        
        existing_like = Like.query.filter_by(post_id=post_id, user_id=current_user.id).first()
        
        if existing_like:
            db.session.delete(existing_like)
            post.like_count -= 1
            liked = False
        else:
            like = Like(post_id=post_id, user_id=current_user.id)
            db.session.add(like)
            post.like_count += 1
            liked = True
            
            if post.user_id != current_user.id:
                notification = Notification(
                    user_id=post.user_id,
                    from_user_id=current_user.id,
                    notification_type='like',
                    post_id=post.id,
                    content=f'有人点赞了你的帖子'
                )
                db.session.add(notification)
                logger.info(f'创建点赞通知: post_id={post.id}, user_id={post.user_id}, from_user_id={current_user.id}')
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': {
                'liked': liked,
                'like_count': post.like_count
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return handle_db_error(e, '操作点赞')

@posts.route('/<int:post_id>/comments', methods=['GET'])
def get_post_comments(post_id):
    try:
        post = Post.query.filter_by(id=post_id, status='approved').first_or_404()
        
        comments = Comment.query.filter_by(
            post_id=post_id,
            status='approved'
        ).order_by(Comment.created_at.desc()).all()
        
        return jsonify({
            'success': True,
            'data': [comment.to_dict() for comment in comments]
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '获取评论列表')

@posts.route('/my', methods=['GET'])
@login_required
def get_my_posts():
    if session.get('user_type') == 'admin':
        return jsonify({'success': False, 'message': '管理员没有发布的帖子'}), 403
    
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        pagination = Post.query.filter_by(
            user_id=current_user.id
        ).order_by(Post.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'success': True,
            'data': {
                'posts': [post.to_dict() for post in pagination.items],
                'total': pagination.total,
                'pages': pagination.pages,
                'current_page': page
            }
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '获取我的帖子')
