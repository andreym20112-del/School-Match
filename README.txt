School Match v12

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

SCHEDULE
  Free times are the SLOTS list in school_match.py: edit the times there.
  Evenings and weekends are open to every level; only the lesson-time slots
  stay limited to Junior or Upper. Saturday and Sunday are always open
  (WEEKENDS_NEED_OPEN = False). A time can be used until 30 minutes after it
  starts (half of the slot in long slots).

THAI / ENGLISH
  Button "🌐 ไทย / EN" at the top. The first language comes from the browser
  and is remembered on that device. Student pages are in Thai; the Admin
  pages stay in English. Texts: i18n_th.py (EXACT = fixed texts, PATTERNS =
  texts with numbers or names). A text with no Thai shows in English. To
  change a Thai text, edit that file. Please ask a Thai teacher to read it.
  New text in the code: write t("English text") and add it to i18n_th.py.

INVITE FRIENDS AND OPEN HOUSE
  In an open match, "Invite friends on LINE" sends a message with a link
  (?match=12) that opens that match. On the web the address is found
  alone; if the link is wrong, add  app_url = "https://..."  to the secrets.
  Admin > menu "📺 Live": a screen for the open house with a QR code to
  register, numbers, next matches and top players. It reloads every 30 s.
  Only admins can open it (it shows nicknames). F11 = full screen.

NEW IN v12: EASY MATCHES, ANY HOUR, ONLINE GAMES, HIDE SPORTS
  Create a match in one click: Play opens with today, a start 15 minutes
  from now and 1 hour, and the first free place already chosen. Press
  "Create friendly match" or "Find match". Nothing else is needed.
  When: "Any hour you choose" (start time + length, 30 min to 3 h) or
  "School free times" (the old list). Matches in a real place stay between
  06:00 and 22:00 (CUSTOM_HOURS in school_match.py).
  Place: if all places are taken, choose "Place to be agreed" and the team
  decides in the chat.
  Online games: "Chess (online)" is included. Online sports need no place,
  can be at any hour (before midnight) and have an optional game link or
  room code that only the players see. An admin can add more online sports
  (Admin > Sports > "Online game").
  Hide or delete sports: Admin > Sports > "Hide or remove a sport". Hiding
  works for every sport (also the normal ones): no new matches, but old
  matches, ranks and statistics stay, and it can be shown again. A sport
  made by an admin with no matches can also be deleted for good.
  Statistics: new numbers "Online matches" and "Outside school hours"
  (online, weekend, or outside Mon-Fri 07:30-15:50, SCHOOL_HOURS), and the
  matches CSV has the columns start, end, online, outside_school_hours.
  The database is updated automatically to version 4 (a copy is kept in
  backups/). In Firebase nothing needs to be done.

PROJECT STATISTICS (Admin > Statistics, teacher and project admins)
  Saved since v9: when a match is created, when the first rival joins, when
  the teams are full, minutes played (optional, asked when sending the
  score) and two quick questions after a confirmed match ("Did you know
  the others?", "Would you have played without the app?"). Students can also
  suggest sports (Play > "Missing a sport?").
  The page shows the numbers and gives 3 CSV files for Excel. Keep
  "Hide nicknames" ticked for anything you share. Old matches have no times.
  An older database is updated automatically (a copy goes to backups/).

ACCOUNTS
  Teacher        everything: roles, results, all accounts, admin tools
  Student admin  approves students, resets their PIN, places, sports,
                 weekends (also plays)
  Student        plays. A new account works after an admin approves it.

  Project students: let them register, then in Admin > Accounts press
  "Approve + project admin". They log in as normal and see the Admin menu.
  They can add sports (with places and cover), places and pictures, move or
  cancel open matches (Admin > Matches), approve students and reset PINs.
  Forgotten teacher PIN: run  python reset_teacher.py  on this computer.
  Stay logged in: a signed cookie keeps a student logged in on that device
  for 14 days (tick box at login). It stops working when the PIN changes, the
  account is blocked, or the student logs out. Key: session_secret.txt (made
  alone; on the web it comes from the Firebase key, or add session_secret to
  the secrets).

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
