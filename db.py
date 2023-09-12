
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
        return {'companyname': rows[0], 'company_id': rows[1]}
    
def get_top_selling_products(db_cursor, from_date, to_date):
    params = {'from_date': from_date, 'to_date': to_date}
    sql = """select d.productcode,p.description,round(sum(quantity)) from sales s
            join saledetails d on s.saleid=d.saleid
            join products p on p.productcode=d.productcode
            where s.saledate>=%(from_date)s and s.saledate<=%(to_date)s
            group by  d.productcode,p.description
            order by sum(quantity) desc
            limit 100"""
    db_cursor.execute(sql, params)
    rows = db_cursor.fetchall()
    products = []
    for (productcode, description, quantity) in rows:
        products.append({"productcode": productcode, "description": description, "quantity": quantity})
    return products

def get_most_profitable_products(db_cursor, from_date, to_date):
    params = {'from_date': from_date, 'to_date': to_date}
    sql = """select d.productcode,p.description,round(sum(d.stdprice-d.stdavecostprice),2) from sales s
            join saledetails d on s.saleid=d.saleid
            join products p on p.productcode=d.productcode
            where s.saledate>=%(from_date)s and s.saledate<=%(to_date)s
            group by  d.productcode,p.description
            order by sum(d.stdprice-d.stdavecostprice) desc
            limit 100"""
    db_cursor.execute(sql, params)
    rows = db_cursor.fetchall()
    products = []
    for (productcode, description, profit) in rows:
        products.append({"productcode": productcode, "description": description, "profit": profit})
    return products