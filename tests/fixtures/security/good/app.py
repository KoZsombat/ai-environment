import subprocess

def run(uid, db):
    db.execute("SELECT * FROM users WHERE id = ?", (uid,))
    subprocess.run(["echo", uid], check=True)
    return uid
