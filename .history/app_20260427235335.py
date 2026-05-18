@app.route("/make_payment", methods=["GET", "POST"])
@login_required
def make_payment():
    if "user" not in session:
        return redirect("/")

    if request.method == "POST":
        merchant_upi = request.form.get("merchant_upi")
        amount = request.form.get("amount")

        if not merchant_upi or not amount:
            flash("All fields are required", "danger")
            return redirect("/make_payment")

        # ---------------- ML INPUT ----------------
        now = datetime.datetime.now()

        input_data = pd.DataFrame([{
            "trans_hour": now.hour,
            "trans_day": now.day,
            "trans_month": now.month,
            "trans_year": now.year,
            "category": "general",
            "age": 25,
            "trans_amount": float(amount),
            "states": "Maharashtra",
            "zip": 411001,
            "upi_number": str(merchant_upi)
        }])

        # ---------------- CHECK MERCHANT FRAUD FLAG ----------------
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True, buffered=True)

        cursor.execute(
            "SELECT fraud_flag FROM merchants WHERE merchant_upi = %s",
            (merchant_upi,)
        )
        merchant = cursor.fetchone()

        cursor.close()
        conn.close()

        # ---------------- DECIDE STATUS ----------------
        status = "SAFE"
        fraud_pred = 0
        probability = 0

        # 🚨 1. DB FLAG HAS HIGHEST PRIORITY
        if merchant and merchant["fraud_flag"] == 1:
            status = "RISKY"

        else:
            try:
                # 🔮 ML PREDICTION
                fraud_pred = fraud_model.predict(input_data)[0]
                probability = fraud_model.predict_proba(input_data)[0][1] * 100
                probability = round(probability, 2)

                print("INPUT:", input_data)
                print("PREDICTION:", fraud_pred)
                print("PROBABILITY:", probability)

                if fraud_pred == 1:
                    status = "RISKY"
                else:
                    status = "SAFE"

            except Exception as e:
                print("ML ERROR:", str(e))
                status = "SAFE"

        # ---------------- RISKY CONFIRMATION ----------------
        if status == "RISKY":
            session["pending_txn"] = {
                "sender_upi": session["user"]["mobile"],
                "merchant_upi": merchant_upi,
                "amount": amount,
                "status": status,
                "probability": probability
            }

            flash(f"⚠️ Risky Transaction ({probability}%) - Confirm to proceed", "danger")
            return redirect("/confirm_payment")

        # ---------------- SAFE TRANSACTION ----------------
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO transactions
            (sender_upi, merchant_upi, amount, status)
            VALUES (%s, %s, %s, %s)
            """,
            (
                session["user"]["mobile"],
                merchant_upi,
                amount,
                "SAFE"
            )
        )

        conn.commit()
        cursor.close()
        conn.close()

        session["txn_result"] = "SAFE"
        flash(f"✅ Payment Successful (Risk: {probability}%)", "success")

        return redirect("/dashboard")

    return render_template("make_payment.html")