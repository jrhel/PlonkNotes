from flask import Flask
from flask import session
from flask import render_template
from flask import redirect
from flask import request
import config
import db_connection_handler
import user
import wine

app = Flask(__name__)
db_connection_handler.verify_database()
app.secret_key = config.get_session_key()

# The user is rediredted to their user page, if they already are logged in. Otherwise, they are rendered the front/log in page.
@app.route("/")
def index():
    if "username" in session.keys():
        return redirect("/user_page")
    else:
        potential_error_message = session.pop("message", None)
        return render_template("index.html", message = potential_error_message)

# The user is rendered the sign up page.
# If there is an error message, it is popped from the session and passed to the sign up page.
@app.route("/sign_up")
def sign_up():
    potential_error_message = session.pop("message", None)
    return render_template("sign_up.html", message = potential_error_message)

# The function ensures that that the usered entered the information correctly on the sign up page, i.e. that:
# - The user did not submit an empty username or password,
# - Both passwords match,
# - The username is not already taken.
# In such cases, an appropriate error message is set, and the user is redirected back to the sifn up page.
# If the user submitted valid information, an account is created for the user and they are redirected to their own user page.
@app.route("/create_account", methods=["POST"])
def create_account():
    username = request.form["username"]
    password1 = request.form["password1"]
    password2 = request.form["password2"]
    if not username or not password1 or not password2:
        error_message = "One or more fields were ampty. Please, make sure to fill in all the fields!"
        session["message"] = error_message
        return redirect("/sign_up")
    if password1 != password2:
        error_message = "Sorry, the passwords didn't match. Please, try again!"
        session["message"] = error_message
        return redirect("/sign_up")
    elif user.check_available_username(username):
        if user.create_user(username, password1):
            session["username"] = username
            return redirect("/user_page")
        else:
            error_message = "Failed to create account!"
            session["message"] = error_message
            return redirect("/sign_up")
    else:
        error_message = f"The username {username} is not available. Please, try another one!"
        session["message"] = error_message
        return redirect("/sign_up")

# The function checks that the user entered a valid username and corresponding password.
# If so, the user is redirectd to their own user page. Otehrwise, they are redirected back to the log in page.
@app.route("/sign_in", methods=["POST"])
def sign_in():
    username = request.form["username"]
    password = request.form["password"]
    if user.verify_user(username, password):
        session["username"] = username
        return redirect("/user_page")
    else:
        error_message = "The username or password was incorrect!"
        session["message"] = error_message
        return redirect("/")

@app.route("/user_page")
def user_page():
    # if not signed in, redire3ct to sign in
    if "username" in session.keys():
        return render_template("user.html")
    else:
        return redirect("/")

@app.route("/new_wine")
def new_wine():
    initial_varieties = [""]
    initial_tags = [""]
    return render_template("new_wine.html", varieties = initial_varieties, tags = initial_tags)

@app.route("/create_wine", methods=["GET", "POST"])
def create_wine():
    this_producer = request.form["producer"]
    this_appellation = request.form["appellation"]
    this_country = request.form["country"]
    this_main_region = request.form["main_region"]
    
    these_subregions = []
    for region in request.form.getlist("subregion"):
        these_subregions.append(region)
    this_name = request.form["name"]

    this_name = request.form["name"]

    these_varieties = []
    for variety in request.form.getlist("grape"):
        these_varieties.append(variety)
        
    these_tags = []
    for tag in request.form.getlist("type"):
        these_tags.append(tag)

    action = request.form.get("action")
    if action == "Save":
        # ! ! Save to database ! !
        wine.create_wine(this_producer, this_appellation, this_country, this_main_region, these_subregions, this_name, these_varieties, these_tags)


        return redirect("/user_page")
    elif action == "+ Add a variety":
        these_varieties.append("")
        # ! ! Change this to a redirect ! !
        return render_template("new_wine.html", producer = this_producer, appellation = this_appellation, country = this_country, main_region = this_main_region, subregions = these_subregions, name = this_name, varieties = these_varieties, tags = these_tags)
    elif action == "+ Add a type or other tag":
        these_tags.append("")
        # ! ! Change this to a redirect ! !
        return render_template("new_wine.html", producer = this_producer, appellation = this_appellation, country = this_country, main_region = this_main_region, subregions = these_subregions, name = this_name, varieties = these_varieties, tags = these_tags)
    else:        
        these_subregions.append("")
        # ! ! Change this to a redirect ! !
        return render_template("new_wine.html", producer = this_producer, appellation = this_appellation, country = this_country, main_region = this_main_region, subregions = these_subregions, name = this_name, varieties = these_varieties, tags = these_tags)

# The session is cleared of any user related information, and the user is redirected to the log in page.
@app.route("/sign_out", methods=["POST"])
def sign_out():
    session.clear()
    return redirect("/")