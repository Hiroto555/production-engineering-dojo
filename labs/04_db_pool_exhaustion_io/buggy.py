def notify(borrow, send_http):
    with borrow() as db:
        (name,) = db.execute("SELECT name FROM checks WHERE id = 1").fetchone()
        message = f"{name}の確認が遅れています"
        return send_http(message)
