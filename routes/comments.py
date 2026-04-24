from flask import Blueprint, request, jsonify, session
from flask_login import login_required, current_user
from app import db
from models import Comment, Post, Notification
import logging

logger = logging.getLogger(__name__)

comments = Blueprint('comments', __name__)

def handle_db_error(e, operation='操作'):
    db.session.rollback()
    logger.error(f'{operation}失败: {str(e)}', exc_info=True)
    return jsonify({
        'success': False,
        'message': f'{operation}失败，请稍后重试'
    }), 500

@comments.route('', methods=['POST'])
@login_required
def create_comment():
    if session.get('user_type') == 'admin':
        return jsonify({'success': False, 'message': '管理员不能发布评论'}), 403
    
    if current_user.is_banned:
        return jsonify({'success': False, 'message': '您的账号已被封禁，无法发布评论'}), 403
    
    try:
        data = request.get_json() or {}
        
        if not data or not data.get('post_id') or not data.get('content'):
            return jsonify({'success': False, 'message': '帖子ID和评论内容不能为空'}), 400
        
        post_id = data.get('post_id')
        post = Post.query.filter_by(id=post_id, status='approved').first()
        
        if not post:
            return jsonify({'success': False, 'message': '帖子不存在或未通过审核'}), 404
        
        comment = Comment(
            post_id=post_id,
            user_id=current_user.id,
            content=data.get('content').strip(),
            is_anonymous=data.get('is_anonymous', False),
            status='approved'
        )
        
        db.session.add(comment)
        post.comment_count += 1
        
        if post.user_id != current_user.id:
            notification = Notification(
                user_id=post.user_id,
                from_user_id=current_user.id,
                notification_type='comment',
                post_id=post.id,
                comment_id=comment.id,
                content=f'有人评论了你的帖子'
            )
            db.session.add(notification)
            logger.info(f'创建评论通知: post_id={post.id}, user_id={post.user_id}, from_user_id={current_user.id}')
        
        db.session.commit()
        
        logger.info(f'用户 {current_user.username} 评论了帖子 ID: {post_id}')
        
        return jsonify({
            'success': True,
            'message': '评论发布成功',
            'data': comment.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return handle_db_error(e, '发布评论')

@comments.route('/<int:comment_id>', methods=['GET'])
def get_comment(comment_id):
    try:
        comment = Comment.query.filter_by(id=comment_id, status='approved').first_or_404()
        
        return jsonify({
            'success': True,
            'data': comment.to_dict()
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '获取评论详情')

@comments.route('/<int:comment_id>', methods=['DELETE'])
@login_required
def delete_comment(comment_id):
    if session.get('user_type') == 'admin':
        return jsonify({'success': False, 'message': '请使用管理员后台删除评论'}), 403
    
    try:
        comment = Comment.query.get_or_404(comment_id)
        
        if comment.user_id != current_user.id:
            return jsonify({'success': False, 'message': '您无权删除此评论'}), 403
        
        comment_id_val = comment.id
        
        post = Post.query.get(comment.post_id)
        if post:
            post.comment_count -= 1
        
        db.session.delete(comment)
        db.session.commit()
        
        logger.info(f'用户 {current_user.username} 删除了评论 ID: {comment_id_val}')
        
        return jsonify({'success': True, 'message': '评论删除成功'}), 200
        
    except Exception as e:
        return handle_db_error(e, '删除评论')

@comments.route('/my', methods=['GET'])
@login_required
def get_my_comments():
    if session.get('user_type') == 'admin':
        return jsonify({'success': False, 'message': '管理员没有发布的评论'}), 403
    
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        pagination = Comment.query.filter_by(
            user_id=current_user.id
        ).order_by(Comment.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'success': True,
            'data': {
                'comments': [comment.to_dict() for comment in pagination.items],
                'total': pagination.total,
                'pages': pagination.pages,
                'current_page': page
            }
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '获取我的评论')
