from app import create_app, db
from models import Admin, User, Post, Comment, Announcement, Notification, Report, Like
from werkzeug.security import generate_password_hash
from sqlalchemy import inspect

app = create_app()

def add_column_if_missing(table_name, column_name, column_definition):
    try:
        with db.engine.connect() as conn:
            inspector = inspect(db.engine)
            columns = [col['name'] for col in inspector.get_columns(table_name)]
            
            if column_name not in columns:
                conn.execute(db.text(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_definition}"))
                conn.commit()
                print(f"已添加字段: {table_name}.{column_name}")
                return True
    except Exception as e:
        print(f"添加字段 {table_name}.{column_name} 时发生错误: {e}")
    return False

with app.app_context():
    db.create_all()
    
    add_column_if_missing('admins', 'role', 'VARCHAR(20) DEFAULT "admin"')
    add_column_if_missing('admins', 'is_banned', 'BOOLEAN DEFAULT 0')
    add_column_if_missing('admins', 'ban_reason', 'VARCHAR(256)')
    
    add_column_if_missing('announcements', 'is_pinned', 'BOOLEAN DEFAULT 0')
    
    admin = Admin.query.filter_by(username='admin').first()
    if not admin:
        admin = Admin(
            username='admin',
            password_hash=generate_password_hash('admin123'),
            role='super_admin',
            is_banned=False
        )
        db.session.add(admin)
        db.session.commit()
        print('默认管理员账号已创建: admin / admin123 (角色: super_admin)')
    else:
        if not admin.role or admin.role == 'admin':
            admin.role = 'super_admin'
            db.session.commit()
            print('默认管理员已升级为超级管理员')
        if admin.is_banned:
            admin.is_banned = False
            admin.ban_reason = None
            db.session.commit()
            print('已解除默认管理员的封禁状态')
    
    if not Announcement.query.first():
        admin = Admin.query.filter_by(username='admin').first()
        if admin:
            announcement = Announcement(
                title='欢迎使用校园表白墙',
                content='欢迎来到校园表白墙！在这里你可以发布表白、祝福和吐槽，勇敢表达你的心意。',
                admin_id=admin.id,
                is_active=True
            )
            db.session.add(announcement)
            db.session.commit()
            print('默认公告已创建')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
