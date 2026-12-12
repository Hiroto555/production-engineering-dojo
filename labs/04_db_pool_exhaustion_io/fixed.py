def notify(borrow, send_http):
    with borrow() as db:
        (name,) = db.execute("SELECT name FROM checks WHERE id = 1").fetchone()
        message = f"{name}の確認が遅れています"

    # ここで接続は返却済み。返事を待つ間に、次の人が使えるよ。
    return send_http(message)
