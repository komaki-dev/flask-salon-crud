from flask import Flask,request,render_template,redirect,url_for,session,g
from werkzeug.security import check_password_hash,generate_password_hash
import sqlite3
from datetime import datetime

from init_db import init_db

app = Flask(__name__)
app.secret_key ="sesesesecret"
DATABASE = "salon_db"

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row

    return g.db

@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()



@app.route("/")
def index():

    menu_dict = {
        1:"カット",
        2:"カラー",
        3:"トリートメント"
    }

    time_dict ={
        "am_1":"9:00～10:00",
        "am_2":"10:00～11:00",
        "am_3":"11:00～12:00",

        "pm_1":"13:00～14:00",
        "pm_2":"14:00～15:00",
        "pm_3":"15:00～16:00",
        "pm_4":"16:00～17:00",
        "pm_5":"17:00～18:00",
        "pm_6":"18:00～19:00"
    }
    username = session.get("username")
    return render_template("main.html", username=username,menu_dict=menu_dict,time_dict=time_dict)



@app.route("/login", methods=["GET","POST"])
def login():
    

    if request.method =="POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_db()
        user =db.execute("SELECT * FROM users WHERE username = ? ",(username,)).fetchone()
        
        if user and check_password_hash(user["password"], password):
            session["username"] = username
            session["user_id"]= user["id"]
            session["role"] = user["role"]

            pending =session.pop("pending_reservation",None) # 一度取得して削除
            if pending: #セッションに保存されてたらログインしてそのまま予約完了させる
                date = pending["date"]
                time = pending["time"]
                menu_id = pending["menu"]
                user_id = user["id"]
                created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                db = get_db()
                db.execute("INSERT INTO reservations\
                            (user_id,\
                            date, time,\
                            menu_id,\
                            created_at) VALUES (?,?,?,?,?)",(user_id, date, time,menu_id,created_at))
                db.commit()


                return redirect(url_for("reservation_success"))
            
            else:
                return redirect(url_for('index'))

        else:
            return render_template("login_failed.html")
        
    return render_template("login.html")


@app.route("/register", methods=["GET","POST"])
def register():
    if request.method =="POST":

        username = request.form["username"]
        password = request.form["password"]
        hashed_pw = generate_password_hash(password)
        email = request.form["email"]
        phone = request.form["phone"]

        db = get_db()
        db.execute("INSERT INTO users (username, \
                   password, \
                   email,\
                   phone, \
                   role) VALUES (?,?,?,?,?)",(username,hashed_pw,email, phone,"user"))
        
        db.commit()

        return redirect(url_for('index'))

    return render_template("register.html")


@app.route("/reservation", methods=["GET","POST"])
def reservation():
    if session.get("username") and session.get("user_id"):
            
        date = request.form["date"]
        time = request.form["time"]
        menu_id = request.form["menu"]

        user_id = session["user_id"]
        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        db = get_db()
        db.execute(\
            "INSERT INTO reservations (user_id, date, time, menu_id, created_at) VALUES (?,?,?,?,?)",\
                (user_id, date, time, menu_id, created_at))
        db.commit()

        return redirect(url_for('reservation_success'))

    session["pending_reservation"] = { #ログインしていなかったらセッションに一時保存
        "date":request.form["date"],
        "time":request.form["time"],
        "menu":request.form["menu"]
    }

    return render_template('reservation_failed.html')
    

@app.route("/reservation_success")
def reservation_success():
    return render_template("reservation_success.html")



@app.route("/inquiry")
def inquiry():

    user_id = session["user_id"]
    menu_dict = {
        1:"カット",
        2:"カラー",
        3:"トリートメント"
    }

    time_dict ={
        "am_1":"9:00～10:00",
        "am_2":"10:00～11:00",
        "am_3":"11:00～12:00",

        "pm_1":"13:00～14:00",
        "pm_2":"14:00～15:00",
        "pm_3":"15:00～16:00",
        "pm_4":"16:00～17:00",
        "pm_5":"17:00～18:00",
        "pm_6":"18:00～19:00"
    }

    db = get_db()
    user_inquiry =db.execute("SELECT users.username,\
                            reservations.id AS res_id,date,\
                            time, menu_id, is_cancelled\
                            FROM users JOIN reservations ON \
                            users.id = reservations.user_id WHERE user_id=? AND is_cancelled =?", (user_id,0)).fetchall()
       
    return render_template("inquiry.html",user_inquiry=user_inquiry,menu_dict=menu_dict, time_dict=time_dict)

        
@app.route("/edit/<int:id>",methods=["GET","POST"])
def edit(id):
    if request.method =="POST":

        date = request.form["date"]
        time = request.form["time"]
        menu = request.form["menu"]
        db = get_db()
        db.execute("UPDATE reservations SET date=?, time=?, menu_id=? WHERE id=?",(date,time,menu,id))
        db.commit()

        return redirect(url_for('inquiry'))
        


    menu_dict = {
        1:"カット",
        2:"カラー",
        3:"トリートメント"
    }

    time_dict ={
        "am_1":"9:00～10:00",
        "am_2":"10:00～11:00",
        "am_3":"11:00～12:00",

        "pm_1":"13:00～14:00",
        "pm_2":"14:00～15:00",
        "pm_3":"15:00～16:00",
        "pm_4":"16:00～17:00",
        "pm_5":"17:00～18:00",
        "pm_6":"18:00～19:00"
    }

    db =get_db()
    edit_inquiry = db.execute("SELECT users.username,\
                              reservations.id AS res_id, date,time,menu_id\
                              FROM users JOIN reservations ON \
                              users.id =reservations.user_id WHERE reservations.id=?",(id,)).fetchall()
    selected_time = db.execute("SELECT time FROM reservations WHERE id=?",(id,)).fetchone()["time"]
    selected_menu = db.execute("SELECT menu_id FROM reservations WHERE id=?",(id,)).fetchone()["menu_id"]

    return render_template("edit.html",edit_inquiry=edit_inquiry,
                           time_dict=time_dict,
                           menu_dict=menu_dict,
                           selected_time=selected_time,selected_menu=selected_menu)


@app.route("/cancelled/<int:id>")
def cancelled(id):


    db = get_db()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    db.execute("UPDATE reservations SET is_cancelled = 1, cancelled_at=? WHERE id=?",(now,id))
    db.commit()

    return redirect(url_for('inquiry'))







@app.route("/logout")
def logout():
    session.pop("username")

    return redirect(url_for('index'))
    #session.pop("reservation_info")

    #session['reservation_info'] = {
   # 'menu': request.form['menu'],
   # 'time': request.form['time']}



if __name__ == "__main__":
    app.run(debug=True)