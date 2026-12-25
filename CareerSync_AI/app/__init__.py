from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from config import Config
import os

db=SQLAlchemy()
def create_app():
    app=Flask(__name__); app.config.from_object(Config)
    os.makedirs(app.config["UPLOAD_FOLDER"],exist_ok=True); os.makedirs(os.path.dirname(app.config["SQLALCHEMY_DATABASE_URI"].replace("sqlite:///","")),exist_ok=True)
    db.init_app(app)
    from app.routes import main
    app.register_blueprint(main)
    with app.app_context():
        db.create_all()
        from app.models import User
        demos=[("Demo Student","student@careersync.demo","Student@123","student","Computer Applications"),("Demo Faculty","faculty@careersync.demo","Faculty@123","faculty","Computer Applications"),("Placement Officer","placement@careersync.demo","Placement@123","placement","Training & Placement")]
        for name,email,password,role,dept in demos:
            if not User.query.filter_by(email=email).first():
                u=User(name=name,email=email,role=role,department=dept); u.set_password(password); db.session.add(u)
        db.session.commit()
    return app
