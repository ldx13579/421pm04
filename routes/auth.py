from flask import Blueprint, request, jsonify, session
from flask_login import login_user, logout_user, login_required, current_user
from datetime import datetime
from app import db
from models import User, Admin
import logging

logger = logging.getLogger(__name__)

auth = Blueprint('auth', __name__)

def handle_db_error(e, operation='操作'):
    db.session.rollback()
    logger.error(f'{operation}失败: {str(e)}', exc_info=True)
    return jsonify({
        'success': False,
        'message': f'{operation}失败，请稍后重试'
    }), 500

@auth.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json() or {}
        
        if not data or not data.get('username') or not data.get('password') or not data.get('email'):
            return jsonify({'success': False, 'message': '用户名、密码和邮箱不能为空'}), 400
        
        username = data.get('username').strip()
        email = data.get('email').strip()
        password = data.get('password')
        
        if User.query.filter_by(username=username).first():
            return jsonify({'success': False, 'message': '用户名已存在'}), 400
        
        if User.query.filter_by(email=email).first():
            return jsonify({'success': False, 'message': '邮箱已被注册'}), 400
        
        user = User(
            username=username,
            email=email,
            nickname=data.get('nickname', username)
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        logger.info(f'新用户注册: {username}')
        
        return jsonify({
            'success': True,
            'message': '注册成功',
            'user': user.to_dict()
        }), 201
        
    except Exception as e:
        return handle_db_error(e, '注册')

@auth.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json() or {}
        
        if not data or not data.get('username') or not data.get('password'):
            return jsonify({'success': False, 'message': '用户名和密码不能为空'}), 400
        
        username = data.get('username').strip()
        password = data.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            if user.is_banned:
                return jsonify({
                    'success': False, 
                    'message': '您的账号已被封禁: ' + (user.ban_reason or '')
                }), 403
            
            login_user(user)
            session['user_type'] = 'user'
            
            logger.info(f'用户登录: {username}')
            
            return jsonify({
                'success': True,
                'message': '登录成功',
                'user': user.to_dict(),
                'user_type': 'user'
            }), 200
        
        return jsonify({'success': False, 'message': '用户名或密码错误'}), 401
        
    except Exception as e:
        return handle_db_error(e, '登录')

@auth.route('/admin/login', methods=['POST'])
def admin_login():
    try:
        data = request.get_json() or {}
        
        if not data or not data.get('username') or not data.get('password'):
            return jsonify({'success': False, 'message': '用户名和密码不能为空'}), 400
        
        username = data.get('username').strip()
        password = data.get('password')
        
        admin = Admin.query.filter_by(username=username).first()
        
        if admin and admin.check_password(password):
            if admin.is_banned:
                return jsonify({
                    'success': False, 
                    'message': '您的管理员账号已被封禁: ' + (admin.ban_reason or '')
                }), 403
            
            admin.last_login = datetime.utcnow()
            db.session.commit()
            login_user(admin)
            session['user_type'] = 'admin'
            
            logger.info(f'管理员登录: {username}, 角色: {admin.role}')
            
            return jsonify({
                'success': True,
                'message': '管理员登录成功',
                'user': admin.to_dict(),
                'user_type': 'admin'
            }), 200
        
        return jsonify({'success': False, 'message': '用户名或密码错误'}), 401
        
    except Exception as e:
        return handle_db_error(e, '管理员登录')

@auth.route('/logout', methods=['POST'])
@login_required
def logout():
    try:
        user_type = session.get('user_type', 'user')
        username = current_user.username
        
        logout_user()
        session.pop('user_type', None)
        
        logger.info(f'用户退出登录: {username} (类型: {user_type})')
        
        return jsonify({'success': True, 'message': '已退出登录'}), 200
        
    except Exception as e:
        return handle_db_error(e, '退出登录')

@auth.route('/me', methods=['GET'])
@login_required
def get_current_user():
    try:
        user_type = session.get('user_type', 'user')
        
        if user_type == 'admin' and isinstance(current_user, Admin):
            return jsonify({
                'success': True,
                'user': current_user.to_dict(),
                'user_type': 'admin'
            }), 200
        else:
            return jsonify({
                'success': True,
                'user': current_user.to_dict(),
                'user_type': 'user'
            }), 200
            
    except Exception as e:
        return handle_db_error(e, '获取用户信息')

@auth.route('/profile', methods=['PUT'])
@login_required
def update_profile():
    if session.get('user_type') == 'admin':
        return jsonify({'success': False, 'message': '管理员账号不支持修改资料'}), 403
    
    try:
        data = request.get_json() or {}
        
        allowed_fields = ['nickname', 'bio', 'gender', 'avatar']
        
        for field in allowed_fields:
            if field in data:
                setattr(current_user, field, data[field])
        
        db.session.commit()
        
        logger.info(f'用户更新资料: {current_user.username}')
        
        return jsonify({
            'success': True,
            'message': '资料更新成功',
            'user': current_user.to_dict()
        }), 200
        
    except Exception as e:
        return handle_db_error(e, '更新资料')

@auth.route('/password', methods=['PUT'])
@login_required
def change_password():
    if session.get('user_type') == 'admin':
        return jsonify({'success': False, 'message': '请使用管理员后台修改密码'}), 403
    
    try:
        data = request.get_json() or {}
        
        if not data or not data.get('old_password') or not data.get('new_password'):
            return jsonify({'success': False, 'message': '请输入原密码和新密码'}), 400
        
        if not current_user.check_password(data.get('old_password')):
            return jsonify({'success': False, 'message': '原密码错误'}), 400
        
        current_user.set_password(data.get('new_password'))
        db.session.commit()
        
        logger.info(f'用户修改密码: {current_user.username}')
        
        return jsonify({'success': True, 'message': '密码修改成功'}), 200
        
    except Exception as e:
        return handle_db_error(e, '修改密码')
