from app import create_app, db
from models import Admin, User, Post, Comment, Announcement
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    db.create_all()
    
    if not Admin.query.filter_by(username='admin').first():
        admin = Admin(
            username='admin',
            password_hash=generate_password_hash('admin123')
        )
        db.session.add(admin)
        db.session.commit()
        print('默认管理员账号已创建: admin / admin123')
    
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
