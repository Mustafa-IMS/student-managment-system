from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "student-management-secret-key"

# Sample student records for initial display
students = [
    {"reg_id": "SE-2023-001", "name": "Ayesha Tariq", "department": "Software Engineering", "gpa": 3.85},
    {"reg_id": "SE-2023-014", "name": "Bilal Ahmed", "department": "Software Engineering", "gpa": 3.72},
    {"reg_id": "CS-2023-029", "name": "Zainab Raza", "department": "Computer Science", "gpa": 3.90},
]


@app.route("/", methods=["GET"])
def index():
    query = request.args.get("q", "").strip().lower()
    if query:
        filtered_students = [
            s for s in students
            if query in s["reg_id"].lower()
            or query in s["name"].lower()
            or query in s["department"].lower()
        ]
    else:
        filtered_students = students

    total_students = len(students)
    avg_gpa = round(sum(s["gpa"] for s in students) / total_students, 2) if total_students > 0 else 0.00
    departments = len({s["department"] for s in students})

    return render_template(
        "index.html",
        students=filtered_students,
        total_students=total_students,
        avg_gpa=avg_gpa,
        departments=departments,
        query=query,
        app_version="v1.0 • Flask on Azure App Service",
    )


@app.route("/add", methods=["POST"])
def add_student():
    reg_id = request.form.get("reg_id", "").strip()
    name = request.form.get("name", "").strip()
    department = request.form.get("department", "").strip()
    gpa_raw = request.form.get("gpa", "").strip()

    if not reg_id or not name or not department or not gpa_raw:
        flash("All fields are required.", "error")
        return redirect(url_for("index"))

    try:
        gpa = float(gpa_raw)
        if not (0.0 <= gpa <= 4.0):
            raise ValueError("GPA out of range")
    except ValueError:
        flash("GPA must be a valid number between 0.00 and 4.00.", "error")
        return redirect(url_for("index"))

    if any(s["reg_id"].lower() == reg_id.lower() for s in students):
        flash(f"Student with Registration ID '{reg_id}' already exists.", "error")
        return redirect(url_for("index"))

    students.append({
        "reg_id": reg_id,
        "name": name,
        "department": department,
        "gpa": round(gpa, 2),
    })
    flash(f"Added student {name} ({reg_id}).", "success")
    return redirect(url_for("index"))


@app.route("/delete/<reg_id>", methods=["POST"])
def delete_student(reg_id):
    global students
    students = [s for s in students if s["reg_id"] != reg_id]
    flash(f"Removed record for {reg_id}.", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)