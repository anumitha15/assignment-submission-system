from flask import Flask, request, jsonify, render_template
import boto3
import uuid
from flask_cors import CORS
from datetime import datetime
from boto3.dynamodb.conditions import Key

app = Flask(
    __name__,
    template_folder="templates",
    static_folder="static",
    static_url_path="/static"
)
CORS(app)

# ---------------- AWS CONFIG ----------------
S3_BUCKET = "submissionbuc"
S3_REGION = "eu-north-1"
DYNAMO_REGION = "ap-south-1"

s3 = boto3.client("s3", region_name=S3_REGION)
dynamodb = boto3.resource("dynamodb", region_name=DYNAMO_REGION)
table = dynamodb.Table("submissions")


# ---------------- PAGES ----------------
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/register")                          # FIX: was duplicate with POST /register
def register_page():
    return render_template("register.html")

@app.route("/dashboard/<student_id>")
def dashboard_page(student_id):                  # FIX: was missing the parameter
    return render_template("dashboard.html", student_id=student_id)

@app.route("/submit-page")
def submit_page():
    return render_template("submit.html")


# ---------------- REGISTER ----------------
# ✅ Combine both GET and POST into one function
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")

    # POST logic
    data = request.json

    if not data or not all(k in data for k in ["name", "email", "password", "role"]):
        return jsonify({"error": "Missing required fields"}), 400

    student_id = str(uuid.uuid4())

    table.put_item(
        Item={
            "student_id": student_id,
            "submission_id": "USER",
            "name": data["name"],
            "email": data["email"],
            "password": data["password"],
            "role": data["role"]
        }
    )

    return jsonify({
        "message": "User registered",
        "student_id": student_id
    })

# ---------------- LOGIN ----------------
@app.route("/login", methods=["POST"])
def login():
    data = request.json

    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"message": "Missing email or password"}), 400

    response = table.scan()
    items = response.get("Items", [])

    user = next(
        (item for item in items
         if item.get("email") == email and item.get("password") == password),
        None
    )

    if not user:
        return jsonify({"message": "Invalid credentials"}), 401

    return jsonify({
        "message": "Login successful",
        "student_id": user["student_id"],
        "role": user["role"]
    })


# ---------------- UPLOAD ----------------
@app.route("/submit", methods=["POST"])
def submit():
    try:
        file = request.files.get("file")
        student_id = request.form.get("student_id")
        assignment_id = request.form.get("assignment_id")

        if not file or not student_id or not assignment_id:
            return jsonify({"error": "Missing file, student_id or assignment_id"}), 400

        submission_id = str(uuid.uuid4())
        filename = f"{student_id}/{assignment_id}/{submission_id}_{file.filename}"

        s3.upload_fileobj(
            Fileobj=file,
            Bucket=S3_BUCKET,
            Key=filename,
            ExtraArgs={"ContentType": file.content_type or "application/octet-stream"}
        )

        file_url = f"https://{S3_BUCKET}.s3.{S3_REGION}.amazonaws.com/{filename}"

        table.put_item(
            Item={
                "student_id": student_id,
                "submission_id": submission_id,
                "assignment_id": assignment_id,
                "file_url": file_url,
                "s3_key": filename,
                "status": "Submitted",
                "submitted_at": datetime.utcnow().isoformat()
            }
        )

        return jsonify({
            "message": "Upload successful",
            "submission_id": submission_id,
            "file_url": file_url
        })

    except Exception as e:
        print("UPLOAD ERROR:", str(e))
        return jsonify({"error": str(e)}), 500


# ---------------- DASHBOARD API ----------------
@app.route("/api/dashboard/<student_id>", methods=["GET"])
def dashboard_api(student_id):
    try:
        response = table.query(
            KeyConditionExpression=Key("student_id").eq(student_id)
        )

        items = response.get("Items", [])
        valid_items = []

        for item in items:
            try:
                key = item.get("s3_key")
                if not key:
                    continue

                s3.head_object(Bucket=S3_BUCKET, Key=key)

                item["file_url"] = s3.generate_presigned_url(
                    "get_object",
                    Params={"Bucket": S3_BUCKET, "Key": key},
                    ExpiresIn=3600
                )

                valid_items.append(item)

            except Exception:
                continue

        valid_items.sort(key=lambda x: x.get("submitted_at", ""), reverse=True)
        return jsonify(valid_items)

    except Exception as e:
        print("DASHBOARD ERROR:", str(e))
        return jsonify({"error": str(e)}), 500


# ---------------- TEACHER VIEW ----------------
@app.route("/all-submissions", methods=["GET"])
def all_submissions():
    try:
        response = table.scan()
        items = response.get("Items", [])
        return jsonify(items)

    except Exception as e:
        print("ALL SUBMISSIONS ERROR:", str(e))
        return jsonify({"error": str(e)}), 500


# ---------------- UPDATE STATUS ----------------
@app.route("/update-status", methods=["POST"])
def update_status():
    try:
        data = request.json
        student_id = data.get("student_id")
        submission_id = data.get("submission_id")
        status = data.get("status")

        if not student_id or not submission_id or not status:
            return jsonify({"error": "Missing fields"}), 400

        table.update_item(
            Key={"student_id": student_id, "submission_id": submission_id},
            UpdateExpression="SET #s = :s",
            ExpressionAttributeNames={"#s": "status"},
            ExpressionAttributeValues={":s": status}
        )

        return jsonify({"message": "Status updated"})

    except Exception as e:
        print("UPDATE ERROR:", str(e))
        return jsonify({"error": str(e)}), 500


# ---------------- HEALTH ----------------
@app.route("/health")
def health():
    return jsonify({"message": "Backend running"})


# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8001, debug=True)

