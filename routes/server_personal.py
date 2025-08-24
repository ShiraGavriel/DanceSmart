from flask import Blueprint, request, jsonify
from DataBase.user_management import UserManager

server_personal = Blueprint("server_personal", __name__)

def register_routes(app, db):
    user_manager = UserManager(db)
    @app.route("/Sign_Up", methods=["POST"])
    def Sign_Up():
        data = request.json
        firstname = data.get("firstname")
        lastname = data.get("lastname")
        gmail = data.get("gmail")
        password = data.get("password")

        if not firstname or not lastname or not password or not gmail:
            return jsonify({"error": "Missing details"}), 400

        try:
            status = user_manager.sign_up_user(firstname, lastname, password, gmail)
            return jsonify({
                "message": "Registration successful!",
                "user": {
                    "id": status,
                    "firstname": firstname,
                    "email": gmail
                }
            }), 201
        except ValueError as e:
            return jsonify({"error": str(e)}), 409  # 409 = Conflict
        except Exception as e:
            return jsonify({"error": "server error", "details": str(e)}), 500



    @app.route("/Login", methods=["POST"])
    def Login():
        data = request.json
        gmail = data.get("gmail")
        password = data.get("password")

        if not gmail or not password:
            return jsonify({"error": "Missing details"}), 400

        try:
            user = user_manager.login_user(gmail, password)
            return jsonify({"message": "Login successful", "user": user}), 200
        except ValueError as e:
            return jsonify({"error": str(e)}), 401
