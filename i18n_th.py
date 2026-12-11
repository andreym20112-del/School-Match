"""Thai texts. EXACT: the English text as the app writes it -> Thai.
PATTERNS: (regular expression, Thai text). {0}, {1}... are the parts that
change (numbers, names). Parts that are texts themselves are translated too.

Please ask a Thai teacher to read these texts before the open house.
"""

DAYS = ["วันจันทร์", "วันอังคาร", "วันพุธ", "วันพฤหัสบดี", "วันศุกร์",
        "วันเสาร์", "วันอาทิตย์"]
DAYS_SHORT = ["จ.", "อ.", "พ.", "พฤ.", "ศ.", "ส.", "อา."]
MONTHS = ["มกราคม", "กุมภาพันธ์", "มีนาคม", "เมษายน", "พฤษภาคม", "มิถุนายน",
          "กรกฎาคม", "สิงหาคม", "กันยายน", "ตุลาคม", "พฤศจิกายน", "ธันวาคม"]
MONTHS_SHORT = ["ม.ค.", "ก.พ.", "มี.ค.", "เม.ย.", "พ.ค.", "มิ.ย.", "ก.ค.",
                "ส.ค.", "ก.ย.", "ต.ค.", "พ.ย.", "ธ.ค."]

EXACT = {
    "Right now": "ตอนนี้เลย",
    "⚡ Starts now. Others can join for the next hour.": "⚡ เริ่มตอนนี้ คนอื่นเข้าร่วมได้ภายในชั่วโมงถัดไป",
    "It is too late or too early to play in a place now. Choose another day, or an online game.": "ตอนนี้ดึกหรือเช้าเกินไปที่จะเล่นในสถานที่ เลือกวันอื่นหรือเกมออนไลน์",
    "🗑 Delete this match": "🗑 ลบแมตช์นี้",
    "🗑 Cancel this match": "🗑 ยกเลิกแมตช์นี้",
    "Match deleted.": "ลบแมตช์แล้ว",
    "Match cancelled.": "ยกเลิกแมตช์แล้ว",
    "Only the player who made an open match can cancel it.": "เฉพาะผู้ที่สร้างแมตช์ที่ยังเปิดอยู่เท่านั้นที่ยกเลิกได้",
    "A ranked match cannot be cancelled after it starts. Send the score or ask the teacher.": "แมตช์แรงค์ยกเลิกไม่ได้หลังเริ่มแล้ว ส่งคะแนนหรือถามครู",
    "➕ Create a match": "➕ สร้างแมตช์",
    "➕ Create friendly match": "➕ สร้างแมตช์กระชับมิตร",
    "➕ Create a new ranked match": "➕ สร้างแมตช์แรงค์ใหม่",
    "★ Join this ranked match": "★ เข้าร่วมแมตช์แรงค์นี้",
    "Match created. Others can join it now.": "สร้างแมตช์แล้ว คนอื่นเข้าร่วมได้เลย",
    "Nobody is waiting at this time. Create the match and others can join it.": "ตอนนี้ยังไม่มีใครรออยู่ สร้างแมตช์แล้วคนอื่นจะเข้าร่วมได้",
    "📍 Place to be agreed with your team": "📍 ตกลงสถานที่กับทีมของคุณ",
    "**Create a match in 3 steps:** 1 sport · 2 when · 3 press the ➕ button at the bottom.": "**สร้างแมตช์ใน 3 ขั้นตอน:** 1 เลือกกีฬา · 2 เลือกเวลา · 3 กดปุ่ม ➕ ด้านล่าง",
    "Chess (online)": "หมากรุก (ออนไลน์)",
    "Any time (you choose the hours)": "เวลาใดก็ได้ (เลือกเอง)",
    "Any hour you choose": "เลือกเวลาเอง",
    "School free times": "ช่วงเวลาว่างของโรงเรียน",
    "When": "เมื่อไร",
    "Start": "เริ่ม",
    "How long": "นานเท่าไร",
    "Place to be agreed": "ตกลงสถานที่กันเอง",
    "Online": "ออนไลน์",
    "🌐 Online game: no place needed.": "🌐 เกมออนไลน์ ไม่ต้องใช้สถานที่",
    "You and your team will agree on the place in the chat.": "คุณและทีมจะตกลงสถานที่กันในแชต",
    "Game link or room code (optional, only your team sees it)": "ลิงก์เกมหรือรหัสห้อง (ไม่บังคับ เห็นเฉพาะทีมของคุณ)",
    "🌐 Open the game": "🌐 เปิดเกม",
    "Game code or link:": "รหัสหรือลิงก์เกม:",
    "A match must end before midnight. Start earlier or play for less time.": "แมตช์ต้องจบก่อนเที่ยงคืน เริ่มให้เร็วขึ้นหรือเล่นให้สั้นลง",
    "The match must end after it starts. Online games can not go past midnight.": "แมตช์ต้องจบหลังเวลาเริ่ม เกมออนไลน์ข้ามเที่ยงคืนไม่ได้",
    "Choose a start time and a length.": "เลือกเวลาเริ่มและความยาว",
    "This sport is not available now.": "กีฬานี้ยังไม่เปิดให้เล่นตอนนี้",
    "The game link or code must be short, with no spaces.": "ลิงก์หรือรหัสเกมต้องสั้นและไม่มีช่องว่าง",
    "Hide sport": "ซ่อนกีฬา",
    "Show sport": "แสดงกีฬา",
    "Sport hidden.": "ซ่อนกีฬาแล้ว",
    "Sport shown.": "แสดงกีฬาแล้ว",
    "Sport deleted.": "ลบกีฬาแล้ว",
    "Delete for good": "ลบถาวร",
    "Online matches": "แมตช์ออนไลน์",
    "Outside school hours": "นอกเวลาเรียน",
    # ---- sports, times, ranks ----
    "Football (5-a-side)": "ฟุตบอล (ทีมละ 5 คน)",
    "Badminton (doubles)": "แบดมินตัน (คู่)",
    "Basketball (3x3)": "บาสเกตบอล (3x3)",
    "Volleyball": "วอลเลย์บอล",
    "Sepak Takraw": "ตะกร้อ",
    "Table Tennis (singles)": "ปิงปอง (เดี่ยว)",
    "Before school": "ก่อนเข้าเรียน",
    "Junior break": "พักกลางวัน (ม.ต้น)",
    "Upper break": "พักกลางวัน (ม.ปลาย)",
    "Junior after period 7": "หลังคาบ 7 (ม.ต้น)",
    "After class": "หลังเลิกเรียน",
    "Waiting time": "ช่วงรอกลับบ้าน",
    "Evening": "ช่วงเย็น",
    "Late evening": "ช่วงค่ำ",
    "Weekend early": "เช้าตรู่ (เสาร์-อาทิตย์)",
    "Weekend morning": "ช่วงเช้า (เสาร์-อาทิตย์)",
    "Weekend noon": "ช่วงเที่ยง (เสาร์-อาทิตย์)",
    "Weekend afternoon": "ช่วงบ่าย (เสาร์-อาทิตย์)",
    "Weekend evening": "ช่วงเย็น (เสาร์-อาทิตย์)",
    "Football field (example)": "สนามฟุตบอล (ตัวอย่าง)",
    "Badminton court (example)": "สนามแบดมินตัน (ตัวอย่าง)",
    "Basketball court (example)": "สนามบาสเกตบอล (ตัวอย่าง)",
    "Volleyball court (example)": "สนามวอลเลย์บอล (ตัวอย่าง)",
    "Back court (example)": "สนามด้านหลัง (ตัวอย่าง)",
    "Table tennis area (example)": "ลานปิงปอง (ตัวอย่าง)",
    "Bronze": "บรอนซ์", "Silver": "ซิลเวอร์", "Gold": "โกลด์",
    "Platinum": "แพลทินัม", "Diamond": "ไดมอนด์",
    "Unranked": "ยังไม่มีแรงก์",
    "Today": "วันนี้", "Tomorrow": "พรุ่งนี้",

    # ---- login and accounts ----
    "School Match": "School Match",
    "First start: create the teacher account": "เริ่มใช้งานครั้งแรก: สร้างบัญชีครู",
    "Add a setup_code of 12 or more characters to the secrets of the app, then reload.":
        "เพิ่ม setup_code ที่มี 12 ตัวอักษรขึ้นไปใน secrets ของแอป แล้วโหลดหน้าใหม่",
    "Type the **setup_code** written in the secrets.":
        "พิมพ์ **setup_code** ที่เขียนไว้ใน secrets",
    "Open the file **setup_code.txt** in the app folder on this computer and type the code.":
        "เปิดไฟล์ **setup_code.txt** ในโฟลเดอร์แอปบนคอมพิวเตอร์เครื่องนี้ แล้วพิมพ์รหัส",
    "Setup code": "รหัสตั้งค่า",
    "Teacher nickname": "ชื่อเล่นของครู",
    "PIN or password (6 or more)": "PIN หรือรหัสผ่าน (6 ตัวขึ้นไป)",
    "Type it again": "พิมพ์อีกครั้ง",
    "Create teacher account": "สร้างบัญชีครู",
    "Wrong setup code.": "รหัสตั้งค่าไม่ถูกต้อง",
    "The two PINs are different.": "PIN สองครั้งไม่ตรงกัน",
    "Play. Win. Rank up.": "เล่น ชนะ เลื่อนแรงก์",
    "The sports league of our school.": "ลีกกีฬาของโรงเรียนเรา",
    "Log in": "เข้าสู่ระบบ",
    "New student": "นักเรียนใหม่",
    "Nickname": "ชื่อเล่น",
    "PIN": "PIN",
    "Keep me logged in on this device": "จดจำการเข้าสู่ระบบบนอุปกรณ์นี้",
    "Do not tick this on a computer that other people use.":
        "อย่าเลือกข้อนี้บนคอมพิวเตอร์ที่คนอื่นใช้ร่วมกัน",
    "New accounts are closed. The teacher must add a school_code to the secrets.":
        "ปิดรับสมัครบัญชีใหม่ ครูต้องเพิ่ม school_code ใน secrets",
    "Only students of our school. An admin checks every new account. Do not use a PIN you use somewhere else.":
        "สำหรับนักเรียนของโรงเรียนเราเท่านั้น แอดมินจะตรวจสอบทุกบัญชีใหม่ อย่าใช้ PIN เดียวกับที่ใช้ที่อื่น",
    "Choose a nickname": "เลือกชื่อเล่น",
    "Level": "ระดับชั้น",
    "Room": "ห้อง",
    "Choose a PIN (6 or more)": "ตั้ง PIN (6 ตัวขึ้นไป)",
    "Type the PIN again": "พิมพ์ PIN อีกครั้ง",
    "School code (ask your teacher)": "รหัสโรงเรียน (ถามครู)",
    "Ask for an account": "ขอสร้างบัญชี",
    "Wrong school code.": "รหัสโรงเรียนไม่ถูกต้อง",
    "Sent. Wait for an admin to approve it, then log in.":
        "ส่งคำขอแล้ว รอแอดมินอนุมัติ แล้วจึงเข้าสู่ระบบ",
    "Current PIN": "PIN ปัจจุบัน",
    "New PIN (6 or more)": "PIN ใหม่ (6 ตัวขึ้นไป)",
    "Type the new PIN again": "พิมพ์ PIN ใหม่อีกครั้ง",
    "Change PIN": "เปลี่ยน PIN",
    "PIN changed.": "เปลี่ยน PIN แล้ว",
    "Demo account": "บัญชีตัวอย่าง",
    "Sample data and no time rules. Real data is not changed.":
        "ข้อมูลตัวอย่างและไม่มีข้อจำกัดเรื่องเวลา ข้อมูลจริงจะไม่ถูกเปลี่ยน",
    "Please log in again.": "กรุณาเข้าสู่ระบบอีกครั้ง",
    "Choose your own PIN": "ตั้ง PIN ของคุณเอง",
    "An admin gave you a temporary PIN. Change it to continue.":
        "แอดมินให้ PIN ชั่วคราวกับคุณ กรุณาเปลี่ยนเพื่อใช้งานต่อ",
    "Log out": "ออกจากระบบ",
    "🚪 Log out": "🚪 ออกจากระบบ",
    "🔑 My PIN": "🔑 PIN ของฉัน",
    "🔄 Refresh": "🔄 รีเฟรช",
    "See what other people just did.": "ดูว่าคนอื่นเพิ่งทำอะไร",
    "Student admin": "นักเรียนแอดมิน",
    "Teacher": "ครู",
    "Student": "นักเรียน",
    "Wrong nickname or PIN.": "ชื่อเล่นหรือ PIN ไม่ถูกต้อง",
    "Your account is waiting for an admin to approve it.":
        "บัญชีของคุณกำลังรอแอดมินอนุมัติ",
    "This account is blocked. Talk to your teacher.":
        "บัญชีนี้ถูกบล็อก กรุณาติดต่อครู",
    "Too many tries. Wait 5 minutes.": "ลองหลายครั้งเกินไป กรุณารอ 5 นาที",

    # ---- menu ----
    "🏠 Home": "🏠 หน้าแรก", "🎮 Play": "🎮 เล่น", "📋 Matches": "📋 แมตช์",
    "🏆 Ranking": "🏆 อันดับ", "📍 Places": "📍 สถานที่",
    "🛠 Admin": "🛠 แอดมิน", "📺 Live": "📺 ถ่ายทอดสด",
    "Menu": "เมนู",

    # ---- match cards ----
    "Score Team A": "คะแนนทีม A", "Score Team B": "คะแนนทีม B",
    "✅ Confirm": "✅ ยืนยัน", "❌ Disagree": "❌ ไม่เห็นด้วย",
    "Result confirmed.": "ยืนยันผลแล้ว",
    "Sent to the teacher.": "ส่งให้ครูตัดสินแล้ว",
    "Teacher decision": "ครูเป็นผู้ตัดสิน",
    "The teacher must decide this result.": "ครูต้องตัดสินผลนี้",
    "📝 2 quick questions for our school project":
        "📝 2 คำถามสั้น ๆ สำหรับโครงงานของโรงเรียน",
    "Did you know the other players before this match?":
        "ก่อนแมตช์นี้ คุณรู้จักผู้เล่นคนอื่นหรือไม่?",
    "Would you have played today without this app?":
        "ถ้าไม่มีแอปนี้ วันนี้คุณจะได้เล่นหรือไม่?",
    "No one": "ไม่รู้จักเลย", "Some of them": "รู้จักบางคน",
    "Everyone": "รู้จักทุกคน",
    "Yes": "ได้เล่น", "No": "ไม่ได้เล่น", "Not sure": "ไม่แน่ใจ",
    "Send answers": "ส่งคำตอบ",
    "Thank you! Your answers help our project.":
        "ขอบคุณ! คำตอบของคุณช่วยโครงงานของเรา",
    "Save decision": "บันทึกคำตัดสิน",
    "Cancel match": "ยกเลิกแมตช์",
    "⚔ Accept duel": "⚔ รับคำท้าดวล",
    "Duel accepted!": "รับคำท้าดวลแล้ว!",
    "Decline": "ปฏิเสธ",
    "Challenge declined.": "ปฏิเสธคำท้าแล้ว",
    "★ Join ranked match": "★ เข้าร่วมแมตช์จัดอันดับ",
    "You are in. Teams are balanced automatically.":
        "คุณเข้าร่วมแล้ว ระบบจัดทีมให้สมดุลโดยอัตโนมัติ",
    "You are in.": "คุณเข้าร่วมแล้ว",
    "This match did not get enough players.": "แมตช์นี้มีผู้เล่นไม่ครบ",
    "📝 Send the score": "📝 ส่งคะแนน",
    "Minutes you played (optional, helps our school project)":
        "เล่นไปกี่นาที (ไม่บังคับ ช่วยโครงงานของโรงเรียน)",
    "Send score": "ส่งคะแนน",
    "Score sent. The other team must confirm.":
        "ส่งคะแนนแล้ว อีกทีมต้องยืนยัน",
    "The score opens when the teams are full and the match has started.":
        "ส่งคะแนนได้เมื่อทีมครบและแมตช์เริ่มแล้ว",
    "Leave match": "ออกจากแมตช์",
    "You left the match.": "คุณออกจากแมตช์แล้ว",
    "Teacher decision (no score sent)": "ครูเป็นผู้ตัดสิน (ยังไม่มีการส่งคะแนน)",
    "📤 Invite friends on LINE": "📤 ชวนเพื่อนผ่าน LINE",
    "Copy the message": "คัดลอกข้อความ",
    "**📤 A friend shared this match with you**":
        "**📤 เพื่อนแชร์แมตช์นี้ให้คุณ**",
    "That match does not exist any more.": "ไม่มีแมตช์นี้แล้ว",
    "✖ Close": "✖ ปิด",
    "Sport": "กีฬา",
    "Friendly": "กระชับมิตร", "★ Ranked": "★ จัดอันดับ", "Ranked": "จัดอันดับ",
    "⚔ Duel": "⚔ ดวล", "Duel": "ดวล 1 ต่อ 1",
    "Teams complete": "ทีมครบแล้ว",
    "Waiting for confirmation": "รอการยืนยัน",
    "Disputed": "มีข้อโต้แย้ง", "Final": "สิ้นสุดแล้ว",
    "Cancelled": "ยกเลิกแล้ว",
    "Weekly limit: no rank change": "ครบโควตารายสัปดาห์: แรงก์ไม่เปลี่ยน",
    "Open place": "ที่ว่าง",
    "VS": "VS",

    # ---- home ----
    "Join a match, win and climb the ranks.":
        "เข้าร่วมแมตช์ ชนะ และไต่อันดับ",
    "🛠 You are a project admin: what you can do":
        "🛠 คุณเป็นแอดมินโครงงาน: สิ่งที่ทำได้",
    "Open **🛠 Admin** in the menu above.":
        "เปิดเมนู **🛠 แอดมิน** ด้านบน",
    "- **Sports**: add a new sport, choose where it is played and add a cover picture.":
        "- **กีฬา**: เพิ่มกีฬาใหม่ เลือกสถานที่เล่น และเพิ่มรูปปก",
    "- **Places**: add a place, change its picture or note.":
        "- **สถานที่**: เพิ่มสถานที่ เปลี่ยนรูปหรือหมายเหตุ",
    "- **Matches**: move or cancel an open match.":
        "- **แมตช์**: ย้ายหรือยกเลิกแมตช์ที่เปิดอยู่",
    "- **Statistics**: numbers and CSV files for the report.":
        "- **สถิติ**: ตัวเลขและไฟล์ CSV สำหรับรายงาน",
    "- **Images**: banners and sport covers.":
        "- **รูปภาพ**: แบนเนอร์และรูปปกกีฬา",
    "- **Accounts**: approve new students, reset their PIN.":
        "- **บัญชี**: อนุมัตินักเรียนใหม่ รีเซ็ต PIN",
    "Matches that may need you": "แมตช์ที่อาจต้องการให้คุณตัดสิน",
    "Nothing to decide.": "ไม่มีอะไรต้องตัดสิน",
    "⚔ You have been challenged": "⚔ มีคนท้าดวลคุณ",
    "✅ Confirm these results": "✅ ยืนยันผลเหล่านี้",
    "📝 Help our school project": "📝 ช่วยโครงงานของโรงเรียน",
    "Two quick questions about a match you played.":
        "สองคำถามสั้น ๆ เกี่ยวกับแมตช์ที่คุณเล่น",
    "★ Play ranked": "★ เล่นแบบจัดอันดับ",
    "🤝 Play friendly": "🤝 เล่นแบบกระชับมิตร",
    "My ranks": "แรงก์ของฉัน",
    "Other sports": "กีฬาอื่น ๆ",
    "My next matches": "แมตช์ถัดไปของฉัน",
    "You have no match planned.": "คุณยังไม่มีแมตช์ที่นัดไว้",
    "Open matches for you": "แมตช์ที่เปิดรับคุณ",
    "No open match now. Start one in Play.":
        "ตอนนี้ยังไม่มีแมตช์ที่เปิดอยู่ ไปสร้างได้ที่หน้าเล่น",

    # ---- play ----
    "Find your match": "หาแมตช์ของคุณ",
    "Ranked, friendly or a duel.": "จัดอันดับ กระชับมิตร หรือดวล 1 ต่อ 1",
    "The teacher account does not play. Students create matches.":
        "บัญชีครูไม่ได้เล่น นักเรียนเป็นผู้สร้างแมตช์",
    "Mode": "รูปแบบ",
    "Your rank goes up or down. Teams are balanced for you.":
        "แรงก์ของคุณขึ้นหรือลงได้ ระบบจัดทีมให้สมดุล",
    "Just for fun. No rank change. Choose your team.":
        "เล่นสนุก ๆ แรงก์ไม่เปลี่ยน เลือกทีมเองได้",
    "Challenge one student.": "ท้าดวลนักเรียนหนึ่งคน",
    "Day": "วัน",
    "No free time left on this day. Choose another day.":
        "วันนี้ไม่มีช่วงเวลาว่างเหลือแล้ว กรุณาเลือกวันอื่น",
    "Free time": "ช่วงเวลาว่าง",
    "💡 Missing a sport? Tell us": "💡 อยากเล่นกีฬาที่ยังไม่มี? บอกเรา",
    "Sport you would like to play": "กีฬาที่คุณอยากเล่น",
    "Send suggestion": "ส่งข้อเสนอ",
    "Thanks! The project team will see it.":
        "ขอบคุณ! ทีมโครงงานจะได้เห็นข้อเสนอของคุณ",
    "**A match is waiting for you**": "**มีแมตช์รอคุณอยู่**",
    "★ Find match (join this one)": "★ หาแมตช์ (เข้าร่วมแมตช์นี้)",
    "★ Find match (open a new lobby)": "★ หาแมตช์ (เปิดห้องใหม่)",
    "Nobody is waiting at this time. You will open a lobby and others can join it.":
        "ยังไม่มีใครรอในเวลานี้ คุณจะเปิดห้องใหม่และคนอื่นเข้าร่วมได้",
    "Lobby opened. Wait for players.": "เปิดห้องแล้ว รอผู้เล่นเข้าร่วม",
    "Match found! Look in Matches.": "เจอแมตช์แล้ว! ดูได้ที่หน้าแมตช์",
    "No free place for this sport at this time.":
        "ไม่มีสถานที่ว่างสำหรับกีฬานี้ในเวลานี้",
    "Place": "สถานที่",
    "**Join one of these**": "**เข้าร่วมแมตช์เหล่านี้ได้**",
    "**Or create your own**": "**หรือสร้างแมตช์ของคุณเอง**",
    "Create friendly match": "สร้างแมตช์กระชับมิตร",
    "Match created. You are in Team A.": "สร้างแมตช์แล้ว คุณอยู่ทีม A",
    "No student can play at this time yet.":
        "ยังไม่มีนักเรียนที่เล่นได้ในเวลานี้",
    "Opponent": "คู่ต่อสู้",
    "Duel type": "ประเภทการดวล",
    "⚔ Send challenge": "⚔ ส่งคำท้า",

    # ---- matches, ranking, places ----
    "Matches": "แมตช์",
    "Your games and the school's games.": "เกมของคุณและเกมของโรงเรียน",
    "All": "ทั้งหมด", "Mine": "ของฉัน", "Show": "แสดง",
    "All sports": "ทุกกีฬา",
    "Open": "เปิดอยู่", "Finished": "จบแล้ว",
    "No open matches here.": "ไม่มีแมตช์ที่เปิดอยู่",
    "No finished matches yet.": "ยังไม่มีแมตช์ที่จบแล้ว",
    "Ranking": "อันดับ",
    "Who rules each sport?": "ใครคือเจ้าของแต่ละกีฬา?",
    "Players": "ผู้เล่น", "Classes": "ห้องเรียน", "By level": "ตามระดับชั้น",
    "Table": "ตาราง",
    "No ranked players yet.": "ยังไม่มีผู้เล่นที่มีแรงก์",
    "No ranked matches yet. Be the first!":
        "ยังไม่มีแมตช์จัดอันดับ มาเป็นคนแรกกัน!",
    " (you)": " (คุณ)",
    "How do ranks work?": "แรงก์ทำงานอย่างไร?",
    "Places": "สถานที่",
    "Where we play.": "สถานที่ที่เราเล่นกัน",
    "No places yet.": "ยังไม่มีสถานที่",
    " · needs more": " · ต้องการผู้เล่นเพิ่ม",
    "average": "เฉลี่ย", "rating": "คะแนน",

    # ---- live screen ----
    "Join the school league": "ร่วมลีกกีฬาของโรงเรียน",
    "Scan the code, ask for an account and find someone to play with.":
        "สแกนรหัส ขอสร้างบัญชี แล้วหาเพื่อนเล่นด้วยกัน",
    "Students in the app": "นักเรียนในแอป",
    "Matches played": "แมตช์ที่เล่นแล้ว",
    "Matches today": "แมตช์วันนี้",
    "Players needed now": "ผู้เล่นที่ยังต้องการ",
    "Next matches": "แมตช์ที่กำลังจะมาถึง",
    "No match planned yet. Be the first!": "ยังไม่มีแมตช์ที่นัดไว้ มาเป็นคนแรกกัน!",

    # ---- results of actions ----
    "Saved.": "บันทึกแล้ว",
    "Could not save the data.": "บันทึกข้อมูลไม่สำเร็จ",
    "Add a picture": "เพิ่มรูปภาพ", "Picture coming soon": "รูปภาพกำลังจะมา",

    # ---- messages of the rules ----
    "Choose a level from M1 to M6 and a room from 1 to 11.":
        "เลือกระดับชั้นตั้งแต่ ม.1 ถึง ม.6 และห้องตั้งแต่ 1 ถึง 11",
    "Match not found. It may have been removed.":
        "ไม่พบแมตช์นี้ อาจถูกลบไปแล้ว",
    "Choose a place.": "กรุณาเลือกสถานที่",
    "This account cannot play now.": "บัญชีนี้ยังเล่นไม่ได้ในขณะนี้",
    "The teacher account does not play.": "บัญชีครูไม่ได้เล่น",
    "Only an admin can do this.": "เฉพาะแอดมินเท่านั้นที่ทำได้",
    "Only the teacher can do this.": "เฉพาะครูเท่านั้นที่ทำได้",
    "Choose a sport.": "กรุณาเลือกกีฬา",
    "Choose ranked or friendly.": "เลือกจัดอันดับหรือกระชับมิตร",
    "School is not open for matches at that time.":
        "ช่วงเวลานั้นยังไม่เปิดให้จัดแมตช์",
    "This time is not for your level.": "ช่วงเวลานี้ไม่ใช่สำหรับระดับชั้นของคุณ",
    "This place is not available for that sport.":
        "สถานที่นี้ใช้เล่นกีฬานั้นไม่ได้",
    "This place already has a match at that time.":
        "สถานที่นี้มีแมตช์ในเวลานั้นแล้ว",
    "You already have a match at this time.": "คุณมีแมตช์ในเวลานี้อยู่แล้ว",
    "That time is already over. Choose a later time.":
        "เวลานั้นผ่านไปแล้ว กรุณาเลือกเวลาที่หลังจากนี้",
    "All places for this sport are taken at that time.":
        "สถานที่สำหรับกีฬานี้ถูกจองหมดแล้วในเวลานั้น",
    "Duels are only for 1 against 1 sports.":
        "การดวลใช้ได้เฉพาะกีฬาที่เล่น 1 ต่อ 1",
    "Choose another student.": "กรุณาเลือกนักเรียนคนอื่น",
    "This time is not for the level of your opponent.":
        "ช่วงเวลานี้ไม่ใช่สำหรับระดับชั้นของคู่ต่อสู้",
    "Your opponent already has a match at this time.":
        "คู่ต่อสู้มีแมตช์ในเวลานี้อยู่แล้ว",
    "There is no challenge to decline.": "ไม่มีคำท้าให้ปฏิเสธ",
    "You can answer after a confirmed match you played.":
        "ตอบได้หลังจากแมตช์ที่คุณเล่นได้รับการยืนยันแล้ว",
    "Choose an answer for both questions.": "กรุณาเลือกคำตอบทั้งสองข้อ",
    "You already answered for this match.": "คุณตอบสำหรับแมตช์นี้แล้ว",
    "Write the sport in 2 to 30 letters or numbers.":
        "เขียนชื่อกีฬา 2 ถึง 30 ตัวอักษรหรือตัวเลข",
    "You already suggested this sport.": "คุณเสนอกีฬานี้ไปแล้ว",
    "Use a name of 2 to 30 letters or numbers.":
        "ใช้ชื่อ 2 ถึง 30 ตัวอักษรหรือตัวเลข",
    "That name already exists.": "มีชื่อนี้อยู่แล้ว",
    "A team has 1 to 11 players.": "ทีมหนึ่งมีผู้เล่น 1 ถึง 11 คน",
    "This match is closed.": "แมตช์นี้ปิดแล้ว",
    "It is too late to join this match.": "สายเกินไปที่จะเข้าร่วมแมตช์นี้",
    "This duel is for another student.": "การดวลนี้เป็นของนักเรียนคนอื่น",
    "This match is full.": "แมตช์นี้เต็มแล้ว",
    "Choose Team A or Team B.": "เลือกทีม A หรือทีม B",
    "You are already in this match.": "คุณอยู่ในแมตช์นี้แล้ว",
    "That team is full.": "ทีมนั้นเต็มแล้ว",
    "You cannot leave this match.": "คุณออกจากแมตช์นี้ไม่ได้",
    "A ranked match cannot be left after it starts. Send the score or ask the teacher.":
        "แมตช์จัดอันดับออกไม่ได้หลังเริ่มแล้ว กรุณาส่งคะแนนหรือถามครู",
    "Scores must be from 0 to 200.": "คะแนนต้องอยู่ระหว่าง 0 ถึง 200",
    "This sport cannot end in a draw.": "กีฬานี้ไม่มีผลเสมอ",
    "Only a player in an open match can report.":
        "เฉพาะผู้เล่นในแมตช์ที่เปิดอยู่เท่านั้นที่ส่งคะแนนได้",
    "Both teams must be full first.": "ทั้งสองทีมต้องครบก่อน",
    "The match has not started yet.": "แมตช์ยังไม่เริ่ม",
    "Minutes played must be from 1 to 300.":
        "จำนวนนาทีที่เล่นต้องอยู่ระหว่าง 1 ถึง 300",
    "There is no result to confirm.": "ไม่มีผลให้ยืนยัน",
    "Only the other team can confirm.": "เฉพาะอีกทีมเท่านั้นที่ยืนยันได้",
    "This match does not need a decision.": "แมตช์นี้ไม่ต้องการการตัดสิน",
    "Use a JPG, PNG or WEBP picture.": "ใช้รูปภาพ JPG, PNG หรือ WEBP",
    "This picture is too detailed. Use a smaller one.":
        "รูปนี้มีรายละเอียดมากเกินไป กรุณาใช้รูปที่เล็กกว่า",
    "That PIN is too easy to guess.": "PIN นี้เดาง่ายเกินไป",
    "Use a nickname of 2 to 15 letters or numbers.":
        "ใช้ชื่อเล่น 2 ถึง 15 ตัวอักษรหรือตัวเลข",
    "That nickname is already used.": "มีคนใช้ชื่อเล่นนี้แล้ว",
    "Too many accounts are waiting. Tell your teacher.":
        "มีบัญชีรออนุมัติมากเกินไป กรุณาแจ้งครู",
    "The teacher account already exists.": "มีบัญชีครูอยู่แล้ว",
    "The current PIN is wrong.": "PIN ปัจจุบันไม่ถูกต้อง",
    "Choose a different PIN.": "กรุณาเลือก PIN ที่ต่างจากเดิม",
    "You cannot manage this account.": "คุณจัดการบัญชีนี้ไม่ได้",
}

PATTERNS = [
    (r"📍 Place: (.*)", "📍 สถานที่: {0}"),
    (r"🕒 (.*) to (.*)", "🕒 {0} ถึง {1}"),
    (r" · places are used between (.*) and (.*)", " · ใช้สถานที่ได้ระหว่าง {0} ถึง {1}"),
    (r"Matches in a place are between (.*) and (.*)\. Online games can be at any hour\.", "แมตช์ที่ใช้สถานที่ต้องอยู่ระหว่าง {0} ถึง {1} เกมออนไลน์เล่นได้ทุกเวลา"),
    (r"A match can last up to (\d+) hours\.", "แมตช์ยาวได้สูงสุด {0} ชั่วโมง"),
    (r"(.+) sent the score\.", "{0} ส่งคะแนนแล้ว"),
    (r"Join team ([AB])", "เข้าร่วมทีม {0}"),
    (r"Showing (\d+) of (\d+) matches\.", "แสดง {0} จาก {1} แมตช์"),
    (r"Ready to play, (.+)\?", "พร้อมเล่นหรือยัง {0}?"),
    (r"📣 School is open for matches on (.+)\.",
     "📣 โรงเรียนเปิดให้จัดแมตช์ใน{0}"),
    (r"👤 (\d+) new account\(s\) to check", "👤 มี {0} บัญชีใหม่ที่ต้องตรวจสอบ"),
    (r"No rank yet\. Play (\d+) ranked matches of one sport to get your first rank\.",
     "ยังไม่มีแรงก์ เล่นแมตช์จัดอันดับ {0} แมตช์ในกีฬาเดียวกันเพื่อรับแรงก์แรก"),
    (r"(\d+) against (\d+)", "{0} ต่อ {1}"),
    (r"Challenge sent to (.+)\.", "ส่งคำท้าให้ {0} แล้ว"),
    (r"Average rating of ranked players\. A class needs (\d+) of them\.",
     "คะแนนเฉลี่ยของผู้เล่นที่มีแรงก์ ห้องเรียนต้องมีผู้เล่นที่มีแรงก์ {0} คน"),
    (r"(\d+) rating", "{0} คะแนน"),
    (r"(\d+) ranked player\(s\)", "มีผู้เล่นที่มีแรงก์ {0} คน"),
    (r"(\d+)W (\d+)L (\d+)D", "ชนะ {0} แพ้ {1} เสมอ {2}"),
    (r"(\d+)W (\d+)L", "ชนะ {0} แพ้ {1}"),
    (r"Everybody starts at (\d+)\. Winning adds rating and losing takes it away\. "
     r"Beating a stronger team gives more\. The first (\d+) matches decide your "
     r"first rank\. Bronze from 700, Silver 1000, Gold 1300, Platinum 1600, "
     r"Diamond 1900\. The same players count at most (\d+) ranked matches per "
     r"sport in 7 days\.",
     "ทุกคนเริ่มที่ {0} คะแนน ชนะได้คะแนนเพิ่ม แพ้คะแนนลด ชนะทีมที่เก่งกว่าจะได้มากกว่า "
     "{1} แมตช์แรกจะกำหนดแรงก์แรกของคุณ บรอนซ์เริ่มที่ 700 ซิลเวอร์ 1000 โกลด์ 1300 "
     "แพลทินัม 1600 ไดมอนด์ 1900 ผู้เล่นกลุ่มเดิมนับคะแนนได้สูงสุด {2} แมตช์จัดอันดับ"
     "ต่อกีฬาใน 7 วัน"),
    (r"(.+): top players", "{0}: ผู้เล่นยอดเยี่ยม"),
    (r"Updated (.+)", "อัปเดตเมื่อ {0}"),
    (r"(\d+) placement matches? to go", "อีก {0} แมตช์จะได้แรงก์"),
    (r"(\d+) LP · top division", "{0} LP · ดิวิชั่นสูงสุด"),
    (r"(\d+) / 100 LP", "{0} / 100 LP"),
    (r"(\d+) places? left", "ว่างอีก {0} ที่"),
    (r"Waiting for (.+)", "รอ {0}"),
    (r"TEAM ([AB]) · (\d+/\d+)", "ทีม {0} · {1}"),
    (r"👥 Open to (.+)–(.+)", "👥 เปิดสำหรับ {0}–{1}"),
    (r"(Bronze|Silver|Gold|Platinum|Diamond) (III|II|I)", "{0} {1}"),
    (r"Unranked \((\d+)/(\d+)\)", "ยังไม่มีแรงก์ ({0}/{1})"),
    (r"Could not save the data\. (.+)", "บันทึกข้อมูลไม่สำเร็จ {0}"),
    (r"Could not save: (.+)", "บันทึกไม่สำเร็จ: {0}"),
    (r"Could not open the data: (.+)", "เปิดข้อมูลไม่สำเร็จ: {0}"),
    (r"Could not open the data\. (.+)", "เปิดข้อมูลไม่สำเร็จ {0}"),
    (r"Finish a match first: the limit is (\d+)\.",
     "กรุณาจบแมตช์ที่ค้างอยู่ก่อน: จำกัดไว้ {0} แมตช์"),
    (r"You already have (\d+) challenges waiting\.",
     "คุณมีคำท้ารออยู่ {0} รายการแล้ว"),
    (r"You can suggest (\d+) sports\.", "คุณเสนอกีฬาได้ {0} ชนิด"),
    (r"The PIN needs (\d+) to (\d+) characters\.",
     "PIN ต้องมี {0} ถึง {1} ตัวอักษร"),
    (r"The picture must be under (\d+) MB\.", "รูปภาพต้องมีขนาดไม่เกิน {0} MB"),
    (r"This time is not for the level of (.+)\.",
     "ช่วงเวลานี้ไม่ใช่สำหรับระดับชั้นของ {0}"),
    (r"(.+) already has a match at that time\.", "{0} มีแมตช์ในเวลานั้นอยู่แล้ว"),
    (r"Too many tries\. Wait (\d+) minutes\.", "ลองหลายครั้งเกินไป กรุณารอ {0} นาที"),
    # the message that LINE sends
    (r"(.+) · (.+) (\d\d:\d\d) · (.+)\nWe need (\d+) more player\(s\)\. Join here:\n(.+)",
     "{0} · {1} {2} · {3}\nต้องการผู้เล่นอีก {4} คน เข้าร่วมได้ที่นี่:\n{5}"),
]
