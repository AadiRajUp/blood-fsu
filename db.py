import sqlite3

def getdb():
    conn = sqlite3.connect("app.db")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn

def createdb():
    conn = getdb()
    query = """
    CREATE TABLE IF NOT EXISTS donors(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL,
        bloodtype TEXT NOT NULL,
        contactnumber TEXT,
        residence TEXT
    );
    """
    conn.execute(query)
    donor_columns = {
        row["name"] for row in conn.execute("PRAGMA table_info(donors)").fetchall()
    }
    if "residence" not in donor_columns:
        conn.execute("ALTER TABLE donors ADD COLUMN residence TEXT")
    conn.commit()

    query = """
    CREATE TABLE IF NOT EXISTS requests(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        message TEXT NOT NULL,
        contactnumber TEXT NOT NULL,
        address TEXT NOT NULL,
        urgency TEXT NOT NULL,
        email TEXT NOT NULL,
        bloodgroup TEXT NOT NULL,
        iscompleted TEXT NOT NULL,
        requested_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    """
    conn.execute(query)
    request_columns = {
        row["name"] for row in conn.execute("PRAGMA table_info(requests)").fetchall()
    }
    if "requested_at" not in request_columns:
        conn.execute("ALTER TABLE requests ADD COLUMN requested_at TEXT")
    conn.execute(
        "UPDATE requests SET requested_at = CURRENT_TIMESTAMP WHERE requested_at IS NULL"
    )
    conn.commit()
    conn.close()


def insertRequest(data):
    conn = getdb()
    query = """
         INSERT INTO requests(
             name, message, contactnumber, address, urgency, email, bloodgroup,
             iscompleted, requested_at
         )
         VALUES(?,?,?,?,?,?,?,?,CURRENT_TIMESTAMP)
    """
    conn.execute(
        query,
        (
            data["name"],
            data["message"],
            data["contactnumber"],
            data["address"],
            data["is_urgent"],
            data["email"],
            data["bloodgroup"],
            "No",
        ),
    )
    conn.commit()
    conn.close()
def fetchall():
    conn = getdb()
    query = "SELECT * from donors"
def getBloodEmail(bloodType):
    conn = getdb()
    query = """
        SELECT email FROM donors
        WHERE bloodtype = ?
    """
    rows = conn.execute(query,(bloodType,))
    data = [r[0] for r in rows]
    conn.close()
    return data

def insertDonor(data):
    conn = getdb()
    query = """
        INSERT INTO donors('id','name','email','bloodtype','contactnumber','residence')
        VALUES(NULL,?,?,?,?,?)
    """
    conn.execute(
        query,
        (
            data["name"],
            data["email"],
            data["bloodtype"],
            data["contactnumber"],
            data.get("residence"),
        ),
    )
    conn.commit()
    conn.close()


def seeddb():
    conn = getdb()
    query = """
INSERT INTO donors (name, email, bloodtype, contactnumber) VALUES
('Aarav Sharma', 'aarav.sharma@example.com', 'O+', '9801234567'),
('Priya Thapa', 'priya.thapa@example.com', 'A+', '9812345678'),
('Bikash Gurung', 'bikash.gurung@example.com', 'B+', '9823456789'),
('Sunita Rai', 'sunita.rai@example.com', 'AB+', '9834567890'),
('Rohit Shrestha', 'rohit.shrestha@example.com', 'O-', '9845678901'),
('Anita Karki', 'anita.karki@example.com', 'A-', '9856789012'),
('Deepak Magar', 'deepak.magar@example.com', 'B-', '9867890123'),
('Kabita Tamang', 'kabita.tamang@example.com', 'AB-', '9878901234'),
('Suraj Bhandari', 'suraj.bhandari@example.com', 'O+', '9889012345'),
('Nisha Adhikari', 'nisha.adhikari@example.com', 'A+', '9890123456'),
('Prakash Poudel', 'prakash.poudel@example.com', 'B+', '9801122334'),
('Manisha Basnet', 'manisha.basnet@example.com', 'O-', '9812233445'),
('Sandip Khadka', 'sandip.khadka@example.com', 'A+', '9823344556'),
('Rita Sunuwar', 'rita.sunuwar@example.com', 'AB+', '9834455667'),
('Bishal Lama', 'bishal.lama@example.com', 'O+', '9845566778'),
('Sarita Chhetri', 'sarita.chhetri@example.com', 'B-', '9856677889'),
('Nabin Acharya', 'nabin.acharya@example.com', 'A-', '9867788990'),
('Puja Neupane', 'puja.neupane@example.com', 'AB-', '9878899001'),
('Rajesh Bista', 'rajesh.bista@example.com', 'O+', '9889900112'),
('Sabina Joshi', 'sabina.joshi@example.com', 'A+', '9890011223'),
('Kiran Dahal', 'kiran.dahal@example.com', 'B+', '9801112233'),
('Muna Rana', 'muna.rana@example.com', 'O-', '9812223344'),
('Yogesh Pandey', 'yogesh.pandey@example.com', 'A+', '9823334455'),
('Sushma Bhattarai', 'sushma.bhattarai@example.com', 'AB+', '9834445566'),
('Dipesh Karki', 'dipesh.karki@example.com', 'O+', '9845556677'),
('Rekha Nepal', 'rekha.nepal@example.com', 'B-', '9856667788'),
('Manoj Subedi', 'manoj.subedi@example.com', 'A-', '9867778899'),
('Laxmi Ghimire', 'laxmi.ghimire@example.com', 'AB-', '9878889900'),
('Ajay Regmi', 'ajay.regmi@example.com', 'O+', '9889990011'),
('Kritika Shah', 'kritika.shah@example.com', 'A+', '9890001122'),
('Nirmal Bogati', 'nirmal.bogati@example.com', 'B+', '9801234098'),
('Sabnam Lamichhane', 'sabnam.lamichhane@example.com', 'O-', '9812345209'),
('Umesh Chalise', 'umesh.chalise@example.com', 'A+', '9823456310'),
('Pratikshya Devkota', 'pratikshya.devkota@example.com', 'AB+', '9834567421'),
('Hemant Kunwar', 'hemant.kunwar@example.com', 'O+', '9845678532'),
('Sarala Pokharel', 'sarala.pokharel@example.com', 'B-', '9856789643'),
('Milan Bhusal', 'milan.bhusal@example.com', 'A-', '9867890754'),
('Ganga Oli', 'ganga.oli@example.com', 'AB-', '9878901865'),
('Ramesh Baniya', 'ramesh.baniya@example.com', 'O+', '9889012976'),
('Anjali Panta', 'anjali.panta@example.com', 'A+', '9890124087'),
('Bhuwan Khatiwada', 'bhuwan.khatiwada@example.com', 'B+', '9801235198'),
('Sita Paudel', 'sita.paudel@example.com', 'O-', '9812346209'),
('Yubraj Chapagain', 'yubraj.chapagain@example.com', 'A+', '9823457310'),
('Radha Bhandari', 'radha.bhandari@example.com', 'AB+', '9834568421'),
('Santosh Malla', 'santosh.malla@example.com', 'O+', '9845679532'),
('Champa Rimal', 'champa.rimal@example.com', 'B-', '9856780643'),
('Ishwor Adhikari', 'ishwor.adhikari@example.com', 'A-', '9867891754'),
('Bindu Timilsina', 'bindu.timilsina@example.com', 'AB-', '9878902865'),
('Diwas Koirala', 'diwas.koirala@example.com', 'O+', '9889013976'),
('Sapana Giri', 'sapana.giri@example.com', 'A+', '9890125087');

    """
    conn.execute(query)
    conn.commit()
    conn.close()
