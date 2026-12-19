API_KEY = "supersecret123"
def run(uid, db, cmd):
    db.execute("SELECT * FROM users WHERE id=" + uid)
    os.system(cmd)
    return "<div>" + uid + "</div>"
document.write(uid)
