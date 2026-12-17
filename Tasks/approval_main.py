
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from app.approval import (
    initialize_approval_table,
    get_drafts,
    get_draft,
    get_rejected_drafts,
    record_decision
)

app = Flask(__name__)
app.secret_key = "sales-outreach-approval-key"


@app.route("/")
def dashboard():
    drafts = get_drafts()
    return render_template("drafts.html", drafts=drafts)


@app.route("/approve/<int:draft_id>", methods=["POST"])
def approve(draft_id):
    reviewer = request.form.get("reviewer", "").strip()

    try:
        record_decision(
            draft_id=draft_id,
            reviewer=reviewer,
            decision="APPROVED",
            reason="Approved without changes"
        )
        flash("Email approved successfully.")
    except ValueError as error:
        flash(str(error))

    return redirect(url_for("dashboard"))


@app.route("/edit/<int:draft_id>")
def edit_draft(draft_id):
    draft = get_draft(draft_id)

    if draft is None:
        flash("Draft not found.")
        return redirect(url_for("dashboard"))

    return render_template("edit_draft.html", draft=draft)


@app.route("/edit-approve/<int:draft_id>", methods=["POST"])
def edit_and_approve(draft_id):
    reviewer = request.form.get("reviewer", "").strip()
    subject = request.form.get("subject", "").strip()
    body = request.form.get("body", "").strip()

    if not subject or not body:
        flash("Subject and body are required.")
        return redirect(url_for("edit_draft", draft_id=draft_id))

    try:
        record_decision(
            draft_id=draft_id,
            reviewer=reviewer,
            decision="APPROVED",
            reason="Edited and approved",
            subject=subject,
            body=body
        )
        flash("Edited email approved successfully.")
    except ValueError as error:
        flash(str(error))

    return redirect(url_for("dashboard"))


@app.route("/reject/<int:draft_id>", methods=["POST"])
def reject(draft_id):
    reviewer = request.form.get("reviewer", "").strip()
    reason = request.form.get("reason", "").strip()

    try:
        record_decision(
            draft_id=draft_id,
            reviewer=reviewer,
            decision="REJECTED",
            reason=reason
        )
        flash("Email rejected successfully.")
    except ValueError as error:
        flash(str(error))

    return redirect(url_for("dashboard"))


@app.route("/rejected")
def rejected():
    drafts = get_rejected_drafts()
    return render_template("rejected.html", drafts=drafts)


if __name__ == "__main__":
    initialize_approval_table()

    print("Sales Outreach Approval Dashboard")
    print("Open: http://127.0.0.1:5000")

    app.run(debug=True)
