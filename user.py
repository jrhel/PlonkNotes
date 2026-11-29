from werkzeug.security import generate_password_hash
from werkzeug.security import check_password_hash

import db_connection_handler

# The function queries the database for user information relating to the given username.
# If no user information is found pertainign to that username, the function returns True to indicate that the username is avalable.
# Otherwise it returns False. 
def check_available_username(username: str):
    params = [username]
    result = db_connection_handler.query("SELECT * FROM User WHERE name = ?", params)
    if len(result) == 0:
        return True
    else:
        return False

# The users password is hashed, and the hash and username is entered into the database.
# The function verifies that the account information was saved succesfully and returnns True.
# If the verification fails, False is returned.
def create_user(username: str, password: str):
    password_hash = generate_password_hash(password)
    db_connection_handler.execute("INSERT INTO User (name, password_hash) VALUES (?, ?)", [username, password_hash])
    result = get_user(username)
    if result is None:
        return False
    elif result["name"] == username:
        return True
    else:
        return False

# The function checks if the given password is correct for the given username. If no such username is found, None is returned.
# If such a username exists, the result of check_password_hash() from werkzeug.security is retuned.
def verify_user(username: str, password: str):
    user_info = get_user(username)
    if user_info is None:
        return False
    return check_password_hash(user_info["password_hash"], password)

# The function queries the db_connection_handler for all the user information corresponding to the given username.
# If such information is found, a sqlite3.Row object with that information is returned. Otherwise, teh fucntion retuns None.
def get_user(username: str):
    params = [username]
    result = db_connection_handler.query("SELECT * FROM User WHERE name = ?", params)
    if len(result) == 0:
        return None
    else:
        return result[0]