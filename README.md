**Initial Setup**
1) Launch Kali Linux VM on the Cyber Range
2) Launch a terminal and change directory to your working directory (ex: Desktop)
3) In the terminal, run the following: <br>
   A) sudo apt update <br>
   B) sudo apt install python3-pip <br>
4) In the terminal, retrieve this repo and change directory into it <br>
   git clone https://github.com/ccubinski/SessionHijackVMDemo.git <br>
5) In the terminal, execute the Python program <br>
   python3 vulnerablesite.py

**Demo**
1) In Firefox, navigate to the demo site
   http://127.0.0.1:5000
2) Create a New Account (do not use real credentials!) Be sure to remember the username/password to login.
3) Login using the credentials
4) Press the F12 key to open Dev Tools
5) Navigate to the Storage Tab. Select Cookies followed by http://127.0.0.1:5000
6) Copy the value under the column header "Value" and save it to be used in a later step.
7) Open a separate FireFox window (must be private/incognito) and navigate back to the website.
8) Note that no user is currently logged in when you arrive at the site.
9) Press the F12 key to open Dev Tools, followed by Storage, then cookies.
10) There should be no Cookies present since nobody is logged in. Press the + sign to add a Cookie.
11) Change the default supplied value in the Name column to "session_id".
12) Change the default supplied value in the Value column to the value you copied from Step 6.
13) Click the refresh button on the FireFox window.
14) You should now be logged into the account that was created earlier without supplying any credentials.

**Reset**
When you shut down the VM it will automatically remove all data. So one option to start from scratch is to just shut down the VM and then restart this activity from the beginning. However, if you simply want to clear out the current list of credentials you can do the following:
1) Terminate the python program <br>
   A) Use Ctrl+C in the console to stop it <br>
2) Run the following in the terminal: <br>
   A) sudo apt install sqlite3 <br>
   B) sqlite3 users.db "DELETE FROM users; DELETE FROM sqlite_sequence WHERE name='users'; VACUUM;"   <br>
4) Re-execute the python program in the termimal <br>
   python3 vulnerablesite.py

