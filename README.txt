School Match v7

WEB VERSION
  See FIREBASE.md (Spanish).

INSTALL AND RUN
  pip install -r requirements.txt
  python -m streamlit run app.py

FIRST START
  The screen asks for a setup code. Open setup_code.txt in this folder, copy
  the code and create the teacher account.

LEAGUES
  Ranked: your rating goes up or down; teams are balanced automatically.
  Friendly: no rating change. Duel: challenge one student (1 against 1).
  One rank per sport: Bronze, Silver, Gold, Platinum, Diamond.
  The first 3 ranked matches decide the first rank. Rules are in ranking.py.

PICTURES OF THE APP
  Admin > Images: banners of each page and a cover for each sport.

ACCOUNTS
  Teacher        everything: roles, results, all accounts, admin tools
  Student admin  approves students, resets their PIN, places, sports,
                 weekends (also plays)
  Student        plays. A new account works after an admin approves it.

  Project students: let them register, approve them, then in Admin > Accounts
  choose "Make student admin".
  Forgotten teacher PIN: run  python reset_teacher.py  on this computer.
  Pages are not remembered: after reloading the browser, log in again.

PICTURES
  Places: open "Places" and use "Change picture", or add it in
  Admin > Places. JPG, PNG or WEBP, up to 15 MB.

PRESENTATION
  python -m streamlit run app.py -- --demo
  Sample accounts in demo.db, no time rules, switch accounts at the top of the page.
  It copies your real places and pictures the first time and adds sample
  ranked matches. Delete demo.db to reset it.

PHONES ON THE SAME WI-FI
  Open the "Network URL" shown in the terminal. The connection is not
  encrypted, so use it only on a trusted school network.

DATA (on one computer; for the web see FIREBASE.md)
  school_match.db  all accounts and matches
  photos/          pictures
  backups/         one copy of the database per day (last 14)
  To keep a safe copy, stop the app and copy this whole folder.
  A v5 database is updated automatically (a copy is kept in backups/).
  Old v5 matches become friendly matches.
  The old data_v3.json is only read once: places, sports and open weekends
  are copied. Old demo accounts and matches are not.

FILES
  storage.py       local or Firebase  firebase_store.py  Firestore
  firebase_tools.py  upload, backup   firestore.rules    closed to browsers
  app.py           start and login    school_match.py  match and place rules
  screens.py       the pages          ranking.py       ratings and tables
  theme.py         colours and cards
  static/          the Kanit font (free licence included)
  admin_screen.py  admin screens      accounts.py      accounts and PIN
  common.py        screen helpers     database.py      SQLite
  demo.py          sample data        reset_teacher.py teacher PIN recovery
