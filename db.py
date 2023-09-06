
def get_receipients(db_cursor):
    sql = """SELECT 
            CASE WHEN firstname IS NULL THEN '' ELSE firstname END||' '||
            CASE WHEN lastname IS NULL THEN '' ELSE lastname END
            as name,mobile,email FROM employees"""
    db_cursor.execute(sql)
    rows = db_cursor.fetchall()
    destinations = []
    for (name,mobile,email) in rows:
        destinations.append({"name":name, "mobile":mobile, "email":email})
    return destinations

def get_companydetails(db_cursor):
    data = {}
    db_cursor.execute("SELECT companyname,company_id FROM companydetails")
    rows = db_cursor.fetchone()
    if len(rows) > 0:
        return {'companyname': rows[0][0], 'company_id': rows[0][1]}