"""同じ取引が初めて支払い済みになったときだけ課金する版。"""


def receive(db, key, status, yen):
    # 台帳と明細を一緒に確定する。明細を書けなければ台帳も元に戻る。
    with db:
        change = db.execute(
            """
            INSERT INTO payments (organization_id, subscription_id, transaction_id, status)
            VALUES (?, ?, ?, ?)
            ON CONFLICT (organization_id, subscription_id, transaction_id)
            DO UPDATE SET status = excluded.status
            WHERE payments.status = 'pending' AND excluded.status = 'paid'
            """,
            (*key, status),
        )

        # 初回の paid と pending → paid だけが通る。重複なら変更は 0 行。
        if status == "paid" and change.rowcount == 1:
            db.execute("INSERT INTO charges VALUES (?, ?, ?, ?)", (*key, yen))
