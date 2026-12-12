"""届いた順に状態を書き、支払い済みの通知ごとに課金してしまう版。"""


def receive(db, key, status, yen):
    with db:
        # 古い「支払い待ち」でも、最後に届いた通知で上書きしてしまう。
        db.execute(
            """
            INSERT INTO payments (organization_id, subscription_id, transaction_id, status)
            VALUES (?, ?, ?, ?)
            ON CONFLICT (organization_id, subscription_id, transaction_id)
            DO UPDATE SET status = excluded.status
            """,
            (*key, status),
        )

        # 同じ通知がもう一度届くと、課金の明細がもう一行増える。
        if status == "paid":
            db.execute("INSERT INTO charges VALUES (?, ?, ?, ?)", (*key, yen))
