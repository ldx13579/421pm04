from flask import Blueprint, request, jsonify, session
from flask_login import login_required, current_user
from datetime import datetime
from app import db
from models import User, Post, Comment, Report, Announcement, Admin

admin = Blueprint('admin', __name__)

def is_admin():
    return session.get('user_type') == 'admin' and isinstance(current_user, Admin)

@admin.route('/users', methods=['GET'])
@login_required
def get_users():
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    keyword = request.args.get('keyword', None)
    is_banned = request.args.get('is_banned', None)
    
    query = User.query
    
    if keyword:
        query = query.filter(
            db.or_(
                User.username.contains(keyword),
                User.nickname.contains(keyword),
                User.email.contains(keyword)
            )
        )
    
    if is_banned is not None:
        query = query.filter_by(is_banned=is_banned.lower() == 'true')
    
    pagination = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'success': True,
        'data': {
            'users': [user.to_dict() for user in pagination.items],
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': page
        }
    }), 200

@admin.route('/users/<int:user_id>/ban', methods=['POST'])
@login_required
def ban_user(user_id):
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    user = User.query.get_or_404(user_id)
    data = request.get_json()
    
    user.is_banned = True
    user.ban_reason = data.get('reason', '违规操作')
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': '用户已封禁',
        'data': user.to_dict()
    }), 200

@admin.route('/users/<int:user_id>/unban', methods=['POST'])
@login_required
def unban_user(user_id):
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    user = User.query.get_or_404(user_id)
    
    user.is_banned = False
    user.ban_reason = None
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': '用户已解封',
        'data': user.to_dict()
    }), 200

@admin.route('/posts', methods=['GET'])
@login_required
def get_posts_admin():
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    status = request.args.get('status', None)
    post_type = request.args.get('type', None)
    keyword = request.args.get('keyword', None)
    
    query = Post.query
    
    if status:
        query = query.filter_by(status=status)
    
    if post_type:
        query = query.filter_by(post_type=post_type)
    
    if keyword:
        query = query.filter(Post.content.contains(keyword))
    
    pagination = query.order_by(Post.created_at.desc()).paginate(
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

@admin.route('/posts/<int:post_id>/approve', methods=['POST'])
@login_required
def approve_post(post_id):
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    post = Post.query.get_or_404(post_id)
    post.status = 'approved'
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': '帖子已通过审核',
        'data': post.to_dict()
    }), 200

@admin.route('/posts/<int:post_id>/reject', methods=['POST'])
@login_required
def reject_post(post_id):
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    post = Post.query.get_or_404(post_id)
    post.status = 'rejected'
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': '帖子已拒绝',
        'data': post.to_dict()
    }), 200

@admin.route('/posts/<int:post_id>', methods=['DELETE'])
@login_required
def delete_post_admin(post_id):
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    post = Post.query.get_or_404(post_id)
    db.session.delete(post)
    db.session.commit()
    
    return jsonify({'success': True, 'message': '帖子已删除'}), 200

@admin.route('/comments', methods=['GET'])
@login_required
def get_comments_admin():
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    status = request.args.get('status', None)
    
    query = Comment.query
    
    if status:
        query = query.filter_by(status=status)
    
    pagination = query.order_by(Comment.created_at.desc()).paginate(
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

@admin.route('/comments/<int:comment_id>/approve', methods=['POST'])
@login_required
def approve_comment(comment_id):
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    comment = Comment.query.get_or_404(comment_id)
    comment.status = 'approved'
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': '评论已通过审核',
        'data': comment.to_dict()
    }), 200

@admin.route('/comments/<int:comment_id>/reject', methods=['POST'])
@login_required
def reject_comment(comment_id):
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    comment = Comment.query.get_or_404(comment_id)
    comment.status = 'rejected'
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': '评论已拒绝',
        'data': comment.to_dict()
    }), 200

@admin.route('/comments/<int:comment_id>', methods=['DELETE'])
@login_required
def delete_comment_admin(comment_id):
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    comment = Comment.query.get_or_404(comment_id)
    post = Post.query.get(comment.post_id)
    
    if post:
        post.comment_count -= 1
    
    db.session.delete(comment)
    db.session.commit()
    
    return jsonify({'success': True, 'message': '评论已删除'}), 200

@admin.route('/reports', methods=['GET'])
@login_required
def get_reports():
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    status = request.args.get('status', None)
    report_type = request.args.get('type', None)
    
    query = Report.query
    
    if status:
        query = query.filter_by(status=status)
    
    if report_type:
        query = query.filter_by(report_type=report_type)
    
    pagination = query.order_by(Report.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    reports_data = []
    for report in pagination.items:
        report_dict = {
            'id': report.id,
            'user_id': report.user_id,
            'post_id': report.post_id,
            'comment_id': report.comment_id,
            'report_type': report.report_type,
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

@admin.route('/reports/<int:report_id>/resolve', methods=['POST'])
@login_required
def resolve_report(report_id):
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    report = Report.query.get_or_404(report_id)
    
    report.status = 'resolved'
    report.handled_by = current_user.id
    report.handled_at = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': '举报已处理'
    }), 200

@admin.route('/announcements', methods=['GET'])
def get_announcements():
    announcements = Announcement.query.filter_by(
        is_active=True
    ).order_by(Announcement.created_at.desc()).all()
    
    return jsonify({
        'success': True,
        'data': [ann.to_dict() for ann in announcements]
    }), 200

@admin.route('/announcements', methods=['POST'])
@login_required
def create_announcement():
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    data = request.get_json()
    
    if not data or not data.get('title') or not data.get('content'):
        return jsonify({'success': False, 'message': '标题和内容不能为空'}), 400
    
    announcement = Announcement(
        title=data.get('title'),
        content=data.get('content'),
        admin_id=current_user.id,
        is_active=data.get('is_active', True)
    )
    
    db.session.add(announcement)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': '公告发布成功',
        'data': announcement.to_dict()
    }), 201

@admin.route('/announcements/<int:ann_id>', methods=['PUT'])
@login_required
def update_announcement(ann_id):
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    announcement = Announcement.query.get_or_404(ann_id)
    data = request.get_json()
    
    if data.get('title'):
        announcement.title = data.get('title')
    if data.get('content'):
        announcement.content = data.get('content')
    if 'is_active' in data:
        announcement.is_active = data.get('is_active')
    
    announcement.updated_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': '公告更新成功',
        'data': announcement.to_dict()
    }), 200

@admin.route('/announcements/<int:ann_id>', methods=['DELETE'])
@login_required
def delete_announcement(ann_id):
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    announcement = Announcement.query.get_or_404(ann_id)
    db.session.delete(announcement)
    db.session.commit()
    
    return jsonify({'success': True, 'message': '公告已删除'}), 200

@admin.route('/dashboard', methods=['GET'])
@login_required
def get_dashboard_stats():
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    total_users = User.query.count()
    banned_users = User.query.filter_by(is_banned=True).count()
    total_posts = Post.query.count()
    pending_posts = Post.query.filter_by(status='pending').count()
    total_comments = Comment.query.count()
    pending_comments = Comment.query.filter_by(status='pending').count()
    pending_reports = Report.query.filter_by(status='pending').count()
    
    return jsonify({
        'success': True,
        'data': {
            'total_users': total_users,
            'banned_users': banned_users,
            'total_posts': total_posts,
            'pending_posts': pending_posts,
            'total_comments': total_comments,
            'pending_comments': pending_comments,
            'pending_reports': pending_reports
        }
    }), 200
