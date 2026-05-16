from flask import Flask, request, jsonify
import smtplib
from email.message import EmailMessage
import os
import re
from flask_cors import CORS

app = Flask(__name__)

CORS(app, resources={r"/*": {"origins": "*"}})

# =========================
# ENV VARIABLES
# =========================
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
APP_PASSWORD = os.getenv("EMAIL_PASS")

if not SENDER_EMAIL or not APP_PASSWORD:
    raise ValueError("Environment variables not set")


# =========================
# SEND MAIL API
# =========================
@app.route("/send-mail", methods=["POST"])
def send_mail():

    try:

        # =========================
        # GET REQUEST DATA
        # =========================
        data = request.get_json()

        receiver_email = data.get("receiver_email")
        otp = data.get("otp")
        email_type = data.get("email_type", "Normal")

        # =========================
        # VALIDATION
        # =========================
        if not receiver_email or not otp:
            return jsonify({
                "success": False,
                "message": "Missing email or OTP"
            }), 400

        # Email format validation
        email_regex = r"[^@]+@[^@]+\.[^@]+"

        if not re.match(email_regex, receiver_email):
            return jsonify({
                "success": False,
                "message": "Invalid email address"
            }), 400

        # =========================
        # CREATE EMAIL
        # =========================
        msg = EmailMessage()

        msg["Subject"] = "Verification OTP - JSRN Bank"
        msg["From"] = SENDER_EMAIL
        msg["To"] = receiver_email

        # =========================
        # BIRTHDAY EMAIL
        # =========================
        if email_type == "Birthday":

            msg.add_alternative(f"""
            <!DOCTYPE html>
            <html>

            <body style="margin:0;padding:0;background:linear-gradient(135deg,#ff9a9e,#fad0c4);font-family:Arial;">

                <table width="100%" cellpadding="0" cellspacing="0">
                    <tr>
                        <td align="center">

                            <table width="500"
                                   style="background:#ffffff;
                                          border-radius:15px;
                                          padding:30px;
                                          text-align:center;
                                          margin-top:40px;">

                                <tr>
                                    <td>
                                        <h1 style="color:#ff4d6d;">
                                            🎂 Happy Birthday 🎉
                                        </h1>

                                        <h2 style="color:#333;">
                                            JSRN Bank Wishes You!
                                        </h2>
                                    </td>
                                </tr>

                                <tr>
                                    <td style="padding:20px;">

                                        <p style="font-size:16px;color:#555;">
                                            As a special birthday gift 🎁,
                                            here is your OTP:
                                        </p>

                                    </td>
                                </tr>

                                <tr>
                                    <td>

                                        <div style="
                                            display:inline-block;
                                            padding:18px 30px;
                                            font-size:32px;
                                            letter-spacing:8px;
                                            font-weight:bold;
                                            color:#ffffff;
                                            background:linear-gradient(45deg,#ff416c,#ff4b2b);
                                            border-radius:10px;">

                                            {otp}

                                        </div>

                                    </td>
                                </tr>

                                <tr>
                                    <td style="padding-top:20px;">

                                        <p style="color:#777;font-size:14px;">
                                            OTP valid for 5 minutes.
                                        </p>

                                    </td>
                                </tr>

                            </table>

                        </td>
                    </tr>
                </table>

            </body>
            </html>
            """, subtype="html")

        # =========================
        # NORMAL EMAIL
        # =========================
        else:

            msg.add_alternative(f"""
            <!DOCTYPE html>
            <html>

            <body style="
                margin:0;
                padding:0;
                font-family:Arial,Helvetica,sans-serif;
                background-color:#f4f6f9;">

                <table width="100%" cellpadding="0" cellspacing="0"
                       style="padding:30px 0;">

                    <tr>
                        <td align="center">

                            <table width="500"
                                   cellpadding="0"
                                   cellspacing="0"

                                   style="
                                   background:#ffffff;
                                   border-radius:10px;
                                   padding:30px;
                                   box-shadow:0 4px 12px rgba(0,0,0,0.08);">

                                <!-- LOGO -->
                                <tr>
                                    <td align="center"
                                        style="padding-bottom:20px;">

                                        <img
                                            src="https://res.cloudinary.com/dvevvrpvk/image/upload/v1772506894/jsr_muijfd.png"
                                            width="140">

                                        <h1 style="color:#222;">
                                            JSRN Bank
                                        </h1>

                                    </td>
                                </tr>

                                <!-- MESSAGE -->
                                <tr>
                                    <td style="
                                        font-size:16px;
                                        color:#333;
                                        padding-bottom:20px;">

                                        Dear Customer,

                                        <br><br>

                                        Your OTP for verification is:

                                    </td>
                                </tr>

                                <!-- OTP -->
                                <tr>
                                    <td align="center"
                                        style="padding:20px 0;">

                                        <div style="
                                            display:inline-block;
                                            padding:15px 25px;
                                            font-size:30px;
                                            letter-spacing:6px;
                                            font-weight:bold;
                                            color:#e63946;
                                            background:#f1f5ff;
                                            border-radius:8px;">

                                            {otp}

                                        </div>

                                    </td>
                                </tr>

                                <!-- FOOTER -->
                                <tr>
                                    <td style="
                                        font-size:14px;
                                        color:#666;
                                        padding-top:20px;">

                                        OTP valid for 5 minutes.

                                        <br><br>

                                        Do not share this OTP with anyone.

                                    </td>
                                </tr>

                                <tr>
                                    <td style="
                                        font-size:12px;
                                        color:#999;
                                        padding-top:30px;
                                        border-top:1px solid #eee;">

                                        © 2026 JSRN Bank.
                                        All rights reserved.

                                    </td>
                                </tr>

                            </table>

                        </td>
                    </tr>

                </table>

            </body>
            </html>
            """, subtype="html")

        # =========================
        # SEND EMAIL
        # =========================
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as smtp:

            smtp.ehlo()

            smtp.starttls()

            smtp.ehlo()

            smtp.login(SENDER_EMAIL, APP_PASSWORD)

            smtp.send_message(msg)

        return jsonify({
            "success": True,
            "message": f"OTP sent successfully to {receiver_email}"
        }), 200

    except Exception as e:

        print("MAIL ERROR:", str(e))

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# =========================
# RUN APP
# =========================
if __name__ == "__main__":

    port = int(os.environ.get("PORT", 5000))

    app.run(host="0.0.0.0", port=port)
