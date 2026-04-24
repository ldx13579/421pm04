from flask import Blueprint, request, jsonify, session
from flask_login import login_required, current_user
from datetime import datetime
from app import db
from models import Post, Comment, Report, Notification, User
import logging

logger = logging.getLogger(__name__)

user_routes = Blueprint('user', __name__)

def handle_db_error(e, operation='操作'):
    db.session.rollback()
    logger.error(f'{operation}失败: {str(e)}', exc_info=True)
    return jsonify({
        'success': False,
        'message': f'{operation}失败，请稍后重试'
    }), 500

def create_notification(user_id, notification_type, from_user_id=None, post_id=None, comment_id=None, content=None):
    try:
        if from_user_id and from_user_id == user_id:
            return
        
        notification = Notification(
            user_id=user_id,
            from_user_id=from_user_id,
            notification_type=notification_type,
            post_id=post_id,
            comment_id=comment_id,
            content=content
        )
        db.session.add(notification)
        db.session.commit()
        logger.info(f'创建通知: user_id={user_id}, type={notification_type}')
    except Exception as e:
        logger.error(f'创建通知失败: {str(e)}')
        db.session.rollback()

@user_routes.route('/reports', methods=['POST'])
@login_required
def create_report():
    if session.get('user_type') == 'admin':
        return jsonify({'success': False, 'message': '管理员不能举报'}), 403
    
    try:
        data = request.get_json() or {}
        
        if not data:
            return jsonify({'success': False, 'message': '请提供举报信息'}), 400
        
        report_type = data.get('report_type')
        if report_type not in ['post', 'comment']:
            return jsonify({'success': False, 'message': '无效的举报类型'}), 400
        
        target_id = data.get('target_id')
        if not target_id:
            return jsonify({'success': False, 'message': '请提供举报目标ID'}), 400
        
        reason = data.get('reason')
        if not reason:
            return jsonify({'success': False, 'message': '请选择举报原因'}), 400
        
        if report_type == 'post':
            post = Post.query.filter_by(id=target_id, status='approved').first()
            if not post:
                return jsonify({'success': False, 'message': '帖子不存在或未通过审核'}), 404
            
            existing_report = Report.query.filter_by(
                user_id=current_user.id,
                post_id=target_id,
                report_type='post'
            ).first()
            if existing_report:
                return jsonify({'success': False, 'message': '您已举报过该帖子'}), 400
            
            report = Report(
                user_id=current_user.id,
                post_id=target_id,
                report_type='post',
                reason=reason,
                description=data.get('description')
            )
        else:
            comment = Comment.query.filter_by(id=target_id, status='approved').first()
            if not comment:
                return jsonify({'success': False, 'message': '评论不存在或未通过审核'}), 404
            
            existing_report = Report.query.filter_by(
                user_id=current_user.id,
                comment_id=target_id,
                report_type='comment'
            ).first()
            if existing_report:
                return jsonify({'success': False, 'message': '您已举报过该评论'}), 400
            
            report = Report(
                user_id=current_user.id,
                comment_id=target_id,
                report_type='comment',
                reason=reason,
                description=data.get('description')
            )
        
        db.session.add(report)
        db.session.commit()
        
        logger.info(f'用户 {current_user.username} 举报了 {report_type}: {target_id}')
        
        return jsonify({
            'success': True,
            'message': '举报已提交，感谢您的反馈'
        }), 201
        
    except Exception as e:
        return handle_db_error(e, '提交举报')

@user_routes.route('/reports/my', methods=['GET'])
@login_required
def get_my_reports():
    if session.get('user_type') == 'admin':
        return jsonify({'success': False, 'message': '管理员没有举报记录'}), 403
    
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        pagination = Report.query.filter_by(
            user_id=current_user.id
        ).order_by(Report.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        reports_data = []
        for report in pagination.items:
            report_dict = {
                'id': report.id,
                'report_type': report.report_type,
                'post_id': report.post_id,
                'comment_id': report.comment_id,
                'reason': report.reason,
                'description': report.description,
                'status': report.status,
                'created_at': report.created_at.strftime('%Y-%m-%d %H:%M:%S')
            }
            reports_data.append(report_dict)
        
        return jsonify({
            'success': True,
            'data': {
                'reports': reports_data,
                'total': pagination.total,
                'pages': pagination.pages,
                'current_page': page
            }
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '获取举报记录')

@user_routes.route('/posts/hot', methods=['GET'])
def get_hot_posts():
    try:
        limit = request.args.get('limit', 10, type=int)
        limit = min(max(limit, 1), 50)
        
        posts = Post.query.filter_by(
            status='approved'
        ).order_by(
            Post.like_count.desc(),
            Post.view_count.desc(),
            Post.created_at.desc()
        ).limit(limit).all()
        
        return jsonify({
            'success': True,
            'data': {
                'posts': [post.to_dict() for post in posts],
                'count': len(posts)
            }
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '获取热门帖子')

@user_routes.route('/notifications', methods=['GET'])
@login_required
def get_notifications():
    if session.get('user_type') == 'admin':
        return jsonify({'success': False, 'message': '管理员没有通知'}), 403
    
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        is_read = request.args.get('is_read', None)
        
        query = Notification.query.filter_by(user_id=current_user.id)
        
        if is_read is not None:
            query = query.filter_by(is_read=is_read.lower() == 'true')
        
        pagination = query.order_by(
            Notification.created_at.desc()
        ).paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'success': True,
            'data': {
                'notifications': [n.to_dict() for n in pagination.items],
                'total': pagination.total,
                'pages': pagination.pages,
                'current_page': page
            }
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '获取通知列表')

@user_routes.route('/notifications/unread/count', methods=['GET'])
@login_required
def get_unread_count():
    if session.get('user_type') == 'admin':
        return jsonify({'success': True, 'data': {'count': 0}}), 200
    
    try:
        count = Notification.query.filter_by(
            user_id=current_user.id,
            is_read=False
        ).count()
        
        return jsonify({
            'success': True,
            'data': {'count': count}
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '获取未读通知数量')

@user_routes.route('/notifications/<int:notification_id>/read', methods=['POST'])
@login_required
def mark_as_read(notification_id):
    if session.get('user_type') == 'admin':
        return jsonify({'success': False, 'message': '管理员没有通知'}), 403
    
    try:
        notification = Notification.query.get_or_404(notification_id)
        
        if notification.user_id != current_user.id:
            return jsonify({'success': False, 'message': '无权操作该通知'}), 403
        
        notification.is_read = True
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '已标记为已读'
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '标记通知已读')

@user_routes.route('/notifications/read-all', methods=['POST'])
@login_required
def mark_all_as_read():
    if session.get('user_type') == 'admin':
        return jsonify({'success': True, 'message': '没有需要标记的通知'}), 200
    
    try:
        count = Notification.query.filter_by(
            user_id=current_user.id,
            is_read=False
        ).update({'is_read': True})
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'已标记 {count} 条通知为已读',
            'data': {'count': count}
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '标记全部已读')

@user_routes.route('/notifications/<int:notification_id>', methods=['DELETE'])
@login_required
def delete_notification(notification_id):
    if session.get('user_type') == 'admin':
        return jsonify({'success': False, 'message': '管理员没有通知'}), 403
    
    try:
        notification = Notification.query.get_or_404(notification_id)
        
        if notification.user_id != current_user.id:
            return jsonify({'success': False, 'message': '无权操作该通知'}), 403
        
        db.session.delete(notification)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '通知已删除'
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '删除通知')
