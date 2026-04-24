from flask import Blueprint, request, jsonify, session
from flask_login import login_required, current_user
from datetime import datetime
from app import db
from models import User, Post, Comment, Report, Announcement, Admin
import logging

logger = logging.getLogger(__name__)

admin = Blueprint('admin', __name__)

def is_admin():
    return session.get('user_type') == 'admin' and isinstance(current_user, Admin)

def is_super_admin():
    return is_admin() and current_user.role == 'super_admin'

def handle_db_error(e, operation='操作'):
    db.session.rollback()
    logger.error(f'{operation}失败: {str(e)}', exc_info=True)
    return jsonify({
        'success': False,
        'message': f'{operation}失败，请稍后重试'
    }), 500

@admin.route('/users', methods=['GET'])
@login_required
def get_users():
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    try:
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
        
    except Exception as e:
        return handle_db_error(e, '获取用户列表')

@admin.route('/users/<int:user_id>/ban', methods=['POST'])
@login_required
def ban_user(user_id):
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    try:
        user = User.query.get_or_404(user_id)
        data = request.get_json() or {}
        
        if user.is_banned:
            return jsonify({
                'success': False,
                'message': '该用户已被封禁'
            }), 400
        
        user.is_banned = True
        user.ban_reason = data.get('reason', '违规操作')
        
        db.session.commit()
        
        logger.info(f'管理员 {current_user.username} 封禁了用户 {user.username} (ID: {user.id})')
        
        return jsonify({
            'success': True,
            'message': '用户已封禁',
            'data': user.to_dict()
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '封禁用户')

@admin.route('/users/<int:user_id>/unban', methods=['POST'])
@login_required
def unban_user(user_id):
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    try:
        user = User.query.get_or_404(user_id)
        
        if not user.is_banned:
            return jsonify({
                'success': False,
                'message': '该用户未被封禁'
            }), 400
        
        user.is_banned = False
        user.ban_reason = None
        
        db.session.commit()
        
        logger.info(f'管理员 {current_user.username} 解封了用户 {user.username} (ID: {user.id})')
        
        return jsonify({
            'success': True,
            'message': '用户已解封',
            'data': user.to_dict()
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '解封用户')

@admin.route('/admins', methods=['GET'])
@login_required
def get_admins():
    if not is_super_admin():
        return jsonify({'success': False, 'message': '只有超级管理员可以查看管理员列表'}), 403
    
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        keyword = request.args.get('keyword', None)
        
        query = Admin.query
        
        if keyword:
            query = query.filter(Admin.username.contains(keyword))
        
        pagination = query.order_by(Admin.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'success': True,
            'data': {
                'admins': [admin.to_dict() for admin in pagination.items],
                'total': pagination.total,
                'pages': pagination.pages,
                'current_page': page
            }
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '获取管理员列表')

@admin.route('/admins', methods=['POST'])
@login_required
def create_admin():
    if not is_super_admin():
        return jsonify({'success': False, 'message': '只有超级管理员可以创建新管理员'}), 403
    
    try:
        data = request.get_json() or {}
        
        if not data or not data.get('username') or not data.get('password'):
            return jsonify({
                'success': False,
                'message': '用户名和密码不能为空'
            }), 400
        
        username = data.get('username').strip()
        
        if Admin.query.filter_by(username=username).first():
            return jsonify({
                'success': False,
                'message': '用户名已存在'
            }), 400
        
        role = data.get('role', 'admin')
        if role not in ['admin', 'super_admin']:
            role = 'admin'
        
        new_admin = Admin(
            username=username,
            role=role,
            is_banned=False
        )
        new_admin.set_password(data.get('password'))
        
        db.session.add(new_admin)
        db.session.commit()
        
        logger.info(f'超级管理员 {current_user.username} 创建了新管理员: {username}')
        
        return jsonify({
            'success': True,
            'message': '管理员创建成功',
            'data': new_admin.to_dict()
        }), 201
        
    except Exception as e:
        return handle_db_error(e, '创建管理员')

@admin.route('/admins/<int:admin_id>', methods=['GET'])
@login_required
def get_admin(admin_id):
    if not is_super_admin():
        return jsonify({'success': False, 'message': '只有超级管理员可以查看管理员详情'}), 403
    
    try:
        admin_data = Admin.query.get_or_404(admin_id)
        
        return jsonify({
            'success': True,
            'data': admin_data.to_dict()
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '获取管理员详情')

@admin.route('/admins/<int:admin_id>', methods=['PUT'])
@login_required
def update_admin(admin_id):
    if not is_super_admin():
        return jsonify({'success': False, 'message': '只有超级管理员可以修改管理员信息'}), 403
    
    try:
        admin_data = Admin.query.get_or_404(admin_id)
        data = request.get_json() or {}
        
        if admin_id == current_user.id and 'role' in data:
            return jsonify({
                'success': False,
                'message': '不能修改自己的角色'
            }), 400
        
        if 'role' in data:
            role = data.get('role')
            if role not in ['admin', 'super_admin']:
                return jsonify({
                    'success': False,
                    'message': '无效的角色值'
                }), 400
            admin_data.role = role
        
        if 'is_banned' in data:
            if admin_id == current_user.id:
                return jsonify({
                    'success': False,
                    'message': '不能封禁自己'
                }), 400
            admin_data.is_banned = data.get('is_banned')
        
        if data.get('ban_reason'):
            admin_data.ban_reason = data.get('ban_reason')
        
        if data.get('password'):
            admin_data.set_password(data.get('password'))
        
        db.session.commit()
        
        logger.info(f'超级管理员 {current_user.username} 修改了管理员 ID: {admin_id} 的信息')
        
        return jsonify({
            'success': True,
            'message': '管理员信息更新成功',
            'data': admin_data.to_dict()
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '修改管理员信息')

@admin.route('/admins/<int:admin_id>', methods=['DELETE'])
@login_required
def delete_admin(admin_id):
    if not is_super_admin():
        return jsonify({'success': False, 'message': '只有超级管理员可以删除管理员'}), 403
    
    try:
        if admin_id == current_user.id:
            return jsonify({
                'success': False,
                'message': '不能删除自己的账号'
            }), 400
        
        admin_data = Admin.query.get_or_404(admin_id)
        admin_username = admin_data.username
        
        db.session.delete(admin_data)
        db.session.commit()
        
        logger.info(f'超级管理员 {current_user.username} 删除了管理员: {admin_username}')
        
        return jsonify({
            'success': True,
            'message': '管理员已删除'
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '删除管理员')

@admin.route('/admins/<int:admin_id>/ban', methods=['POST'])
@login_required
def ban_admin(admin_id):
    if not is_super_admin():
        return jsonify({'success': False, 'message': '只有超级管理员可以封禁其他管理员'}), 403
    
    try:
        if admin_id == current_user.id:
            return jsonify({
                'success': False,
                'message': '不能封禁自己'
            }), 400
        
        admin_data = Admin.query.get_or_404(admin_id)
        data = request.get_json() or {}
        
        if admin_data.is_banned:
            return jsonify({
                'success': False,
                'message': '该管理员已被封禁'
            }), 400
        
        admin_data.is_banned = True
        admin_data.ban_reason = data.get('reason', '违规操作')
        
        db.session.commit()
        
        logger.warning(f'超级管理员 {current_user.username} 封禁了管理员 {admin_data.username} (ID: {admin_id})')
        
        return jsonify({
            'success': True,
            'message': '管理员已封禁',
            'data': admin_data.to_dict()
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '封禁管理员')

@admin.route('/admins/<int:admin_id>/unban', methods=['POST'])
@login_required
def unban_admin(admin_id):
    if not is_super_admin():
        return jsonify({'success': False, 'message': '只有超级管理员可以解封其他管理员'}), 403
    
    try:
        admin_data = Admin.query.get_or_404(admin_id)
        
        if not admin_data.is_banned:
            return jsonify({
                'success': False,
                'message': '该管理员未被封禁'
            }), 400
        
        admin_data.is_banned = False
        admin_data.ban_reason = None
        
        db.session.commit()
        
        logger.info(f'超级管理员 {current_user.username} 解封了管理员 {admin_data.username} (ID: {admin_id})')
        
        return jsonify({
            'success': True,
            'message': '管理员已解封',
            'data': admin_data.to_dict()
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '解封管理员')

@admin.route('/posts', methods=['GET'])
@login_required
def get_posts_admin():
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    try:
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
        
    except Exception as e:
        return handle_db_error(e, '获取帖子列表')

@admin.route('/posts/<int:post_id>/approve', methods=['POST'])
@login_required
def approve_post(post_id):
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    try:
        post = Post.query.get_or_404(post_id)
        post.status = 'approved'
        
        db.session.commit()
        
        logger.info(f'管理员 {current_user.username} 审核通过了帖子 ID: {post.id}')
        
        return jsonify({
            'success': True,
            'message': '帖子已通过审核',
            'data': post.to_dict()
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '审核帖子')

@admin.route('/posts/<int:post_id>/reject', methods=['POST'])
@login_required
def reject_post(post_id):
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    try:
        post = Post.query.get_or_404(post_id)
        post.status = 'rejected'
        
        db.session.commit()
        
        logger.info(f'管理员 {current_user.username} 拒绝了帖子 ID: {post.id}')
        
        return jsonify({
            'success': True,
            'message': '帖子已拒绝',
            'data': post.to_dict()
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '拒绝帖子')

@admin.route('/posts/<int:post_id>', methods=['DELETE'])
@login_required
def delete_post_admin(post_id):
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    try:
        post = Post.query.get_or_404(post_id)
        post_id_val = post.id
        post_title = post.content[:50] if post.content else ''
        
        db.session.delete(post)
        db.session.commit()
        
        logger.info(f'管理员 {current_user.username} 删除了帖子 ID: {post_id_val}')
        
        return jsonify({'success': True, 'message': '帖子已删除'}), 200
        
    except Exception as e:
        return handle_db_error(e, '删除帖子')

@admin.route('/comments', methods=['GET'])
@login_required
def get_comments_admin():
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    try:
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
        
    except Exception as e:
        return handle_db_error(e, '获取评论列表')

@admin.route('/comments/<int:comment_id>/approve', methods=['POST'])
@login_required
def approve_comment(comment_id):
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    try:
        comment = Comment.query.get_or_404(comment_id)
        comment.status = 'approved'
        
        db.session.commit()
        
        logger.info(f'管理员 {current_user.username} 审核通过了评论 ID: {comment.id}')
        
        return jsonify({
            'success': True,
            'message': '评论已通过审核',
            'data': comment.to_dict()
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '审核评论')

@admin.route('/comments/<int:comment_id>/reject', methods=['POST'])
@login_required
def reject_comment(comment_id):
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    try:
        comment = Comment.query.get_or_404(comment_id)
        comment.status = 'rejected'
        
        db.session.commit()
        
        logger.info(f'管理员 {current_user.username} 拒绝了评论 ID: {comment.id}')
        
        return jsonify({
            'success': True,
            'message': '评论已拒绝',
            'data': comment.to_dict()
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '拒绝评论')

@admin.route('/comments/<int:comment_id>', methods=['DELETE'])
@login_required
def delete_comment_admin(comment_id):
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    try:
        comment = Comment.query.get_or_404(comment_id)
        comment_id_val = comment.id
        
        post = Post.query.get(comment.post_id)
        if post:
            post.comment_count -= 1
        
        db.session.delete(comment)
        db.session.commit()
        
        logger.info(f'管理员 {current_user.username} 删除了评论 ID: {comment_id_val}')
        
        return jsonify({'success': True, 'message': '评论已删除'}), 200
        
    except Exception as e:
        return handle_db_error(e, '删除评论')

@admin.route('/reports', methods=['GET'])
@login_required
def get_reports():
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    try:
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
        
    except Exception as e:
        return handle_db_error(e, '获取举报列表')

@admin.route('/reports/<int:report_id>/resolve', methods=['POST'])
@login_required
def resolve_report(report_id):
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    try:
        report = Report.query.get_or_404(report_id)
        
        report.status = 'resolved'
        report.handled_by = current_user.id
        report.handled_at = datetime.utcnow()
        
        db.session.commit()
        
        logger.info(f'管理员 {current_user.username} 处理了举报 ID: {report.id}')
        
        return jsonify({
            'success': True,
            'message': '举报已处理'
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '处理举报')

@admin.route('/announcements', methods=['GET'])
def get_announcements():
    try:
        announcements = Announcement.query.filter_by(
            is_active=True
        ).order_by(Announcement.created_at.desc()).all()
        
        return jsonify({
            'success': True,
            'data': [ann.to_dict() for ann in announcements]
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '获取公告列表')

@admin.route('/announcements', methods=['POST'])
@login_required
def create_announcement():
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    try:
        data = request.get_json() or {}
        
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
        
        logger.info(f'管理员 {current_user.username} 创建了公告: {announcement.title}')
        
        return jsonify({
            'success': True,
            'message': '公告发布成功',
            'data': announcement.to_dict()
        }), 201
        
    except Exception as e:
        return handle_db_error(e, '创建公告')

@admin.route('/announcements/<int:ann_id>', methods=['PUT'])
@login_required
def update_announcement(ann_id):
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    try:
        announcement = Announcement.query.get_or_404(ann_id)
        data = request.get_json() or {}
        
        if data.get('title'):
            announcement.title = data.get('title')
        if data.get('content'):
            announcement.content = data.get('content')
        if 'is_active' in data:
            announcement.is_active = data.get('is_active')
        
        announcement.updated_at = datetime.utcnow()
        db.session.commit()
        
        logger.info(f'管理员 {current_user.username} 更新了公告 ID: {announcement.id}')
        
        return jsonify({
            'success': True,
            'message': '公告更新成功',
            'data': announcement.to_dict()
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '更新公告')

@admin.route('/announcements/<int:ann_id>', methods=['DELETE'])
@login_required
def delete_announcement(ann_id):
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    try:
        announcement = Announcement.query.get_or_404(ann_id)
        ann_title = announcement.title
        
        db.session.delete(announcement)
        db.session.commit()
        
        logger.info(f'管理员 {current_user.username} 删除了公告: {ann_title}')
        
        return jsonify({'success': True, 'message': '公告已删除'}), 200
        
    except Exception as e:
        return handle_db_error(e, '删除公告')

@admin.route('/dashboard', methods=['GET'])
@login_required
def get_dashboard_stats():
    if not is_admin():
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    try:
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
        
    except Exception as e:
        return handle_db_error(e, '获取统计数据')
