# app.py — основной Flask приложение и маршруты
import os
from flask import Flask, request, jsonify, g
from dotenv import load_dotenv
from db import engine, SessionLocal, Base
from models import User, Item
from utils import hash_password, verify_password, sanitize_text, is_valid_username, now_iso
from auth import create_token, decode_token
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

load_dotenv()

def create_app():
    app = Flask(__name__)
    app.config["JSON_SORT_KEYS"] = False

    # simple DB init if not exists
    Base.metadata.create_all(bind=engine)

    @app.before_request
    def attach_db():
        g.db: Session = SessionLocal()

    @app.teardown_request
    def remove_db(exc):
        db = getattr(g, "db", None)
        if db is not None:
            db.close()

    # Public: register
    @app.route("/auth/register", methods=["POST"])
    def register():
        payload = request.get_json() or {}
        username = (payload.get("username") or "").strip()
        password = payload.get("password") or ""
        email = payload.get("email")

        if not is_valid_username(username) or len(password) < 6:
            return jsonify({"error": "invalid_input"}), 400

        user = User(username=username, email=email, password_hash=hash_password(password))
        try:
            g.db.add(user)
            g.db.commit()
            return jsonify({"message": "user_created", "user": {"username": sanitize_text(username), "created_at": now_iso()}}), 201
        except IntegrityError:
            g.db.rollback()
            return jsonify({"error": "user_exists"}), 409

    # Public: signin -> returns JWT
    @app.route("/auth/signin", methods=["POST"])
    def signin():
        payload = request.get_json() or {}
        username = (payload.get("username") or "").strip()
        password = payload.get("password") or ""
        user = g.db.query(User).filter(User.username == username).first()
        if not user or not verify_password(password, user.password_hash):
            return jsonify({"error": "invalid_credentials"}), 401
        token = create_token(sub=str(user.id), extra={"username": user.username})
        return jsonify({"access_token": token, "token_type": "bearer"})

    # auth helper
    def require_token():
        auth = request.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            return None, ("missing_token", 401)
        token = auth.split(" ", 1)[1]
        try:
            data = decode_token(token)
            return data, None
        except ValueError as e:
            reason = str(e)
            if reason == "token_expired":
                return None, ("token_expired", 401)
            return None, ("invalid_token", 401)

    # Protected: list items (only for authenticated)
    @app.route("/v1/items", methods=["GET"])
    def list_items():
        data, err = require_token()
        if err:
            return jsonify({"error": err[0]}), err[1]
        items = g.db.query(Item).all()
        safe = []
        for it in items:
            safe.append({
                "id": it.id,
                "title": sanitize_text(it.title),
                "body": sanitize_text(it.body),
                "owner": sanitize_text(it.owner.username)
            })
        return jsonify({"items": safe})

    # Protected: create an item
    @app.route("/v1/items", methods=["POST"])
    def create_item():
        data, err = require_token()
        if err:
            return jsonify({"error": err[0]}), err[1]
        payload = request.get_json() or {}
        title = (payload.get("title") or "").strip()
        body = payload.get("body")
        if not title:
            return jsonify({"error": "title_required"}), 400
        # owner_id from token sub
        owner_id = int(data["sub"])
        item = Item(title=title, body=body, owner_id=owner_id)
        g.db.add(item)
        g.db.commit()
        return jsonify({"message": "item_created", "item_id": item.id}), 201

    # Protected: user profile
    @app.route("/v1/profile", methods=["GET"])
    def profile():
        data, err = require_token()
        if err:
            return jsonify({"error": err[0]}), err[1]
        uid = int(data["sub"])
        user = g.db.query(User).filter(User.id == uid).first()
        if not user:
            return jsonify({"error": "not_found"}), 404
        return jsonify({
            "id": user.id,
            "username": sanitize_text(user.username),
            "email": sanitize_text(user.email) if user.email else None,
            "created_at": user.created_at.isoformat()
        })

    return app

if __name__ == "__main__":
    app = create_app()
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", 5000))
    app.run(host=host, port=port)