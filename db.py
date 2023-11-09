import logging
import datetime

def currency_shift(txt, currencyid):
    if currencyid == 2:
        txt = txt.replace('stdprice','price')
        txt = txt.replace('stdavecostprice','avecostprice')
        txt = txt.replace('stdlatecostprice','latecostprice')
        txt = txt.replace('stdhicostprice','hicostprice')
        txt = txt.replace('stdunitprice','unitprice')
        txt = txt.replace('stdsaletotal','saletotal')
        txt = txt.replace('stdvat','vat')
        txt = txt.replace('stdsubtotal','subtotal')
        txt = txt.replace('stdtotal','total')
    return txt

def get_receipients(db_cursor):
    logging.info("Getting receipients")
    db_cursor.execute("ALTER TABLE employees ADD COLUMN IF NOT EXISTS mobile varchar(200);")
    db_cursor.execute("ALTER TABLE employees ADD COLUMN IF NOT EXISTS email varchar(200);")
    sql = """SELECT 
            CASE WHEN firstname IS NULL THEN '' ELSE firstname END||' '||
            CASE WHEN lastname IS NULL THEN '' ELSE lastname END
            as name,mobile,email FROM employees where email is not null"""
    db_cursor.execute(sql)
    rows = db_cursor.fetchall()
    destinations = []
    for (name,mobile,email) in rows:
        if email:
            destinations.append(name+"<" +email+">")
    return  ','.join(destinations)

def get_companydetails(db_cursor):
    logging.info("Getting company details")
    data = {}
    db_cursor.execute("ALTER TABLE companydetails ADD COLUMN IF NOT EXISTS company_id varchar(100);")
    db_cursor.execute("SELECT companyname,company_id FROM companydetails")
    rows = db_cursor.fetchone()
    if len(rows) > 0:
        return {'companyname': rows[0], 'company_id': rows[1]}
    
def get_top_selling_products(db_cursor, from_date, to_date, currencyid):
    logging.info("Getting top selling products")
    from_date = (datetime.datetime.strptime(to_date, '%Y-%m-%d') - datetime.timedelta(days=30)).strftime('%Y-%m-%d')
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

def get_most_profitable_products(db_cursor, from_date, to_date, currencyid):
    logging.info("Getting most profitable products")
    from_date = (datetime.datetime.strptime(to_date, '%Y-%m-%d') - datetime.timedelta(days=30)).strftime('%Y-%m-%d')
    params = {'from_date': from_date, 'to_date': to_date}
    sql = """select d.productcode,p.description,round(sum(d.stdprice-d.stdavecostprice),2) from sales s
            join saledetails d on s.saleid=d.saleid
            join products p on p.productcode=d.productcode
            where s.saledate>=%(from_date)s and s.saledate<=%(to_date)s
            group by  d.productcode,p.description
            order by sum(d.stdprice-d.stdavecostprice) desc
            limit 100"""
    sql = currency_shift(sql, currencyid)
    db_cursor.execute(sql, params)
    rows = db_cursor.fetchall()
    products = []
    for (productcode, description, profit) in rows:
        products.append({"productcode": productcode, "description": description, "profit": profit})
    return products

#Sales by Product
def get_sales_by_product(db_cursor, from_date, to_date, currencyid):
    logging.info("Getting sales by product")
    from_date = (datetime.datetime.strptime(to_date, '%Y-%m-%d') - datetime.timedelta(days=90)).strftime('%Y-%m-%d')
    params = {'from_date': from_date, 'to_date': to_date}
    sql = """select CASE WHEN SALES.CUSTOMERID=1 THEN 'CASH SALES' ELSE 'ACCOUNT SALES' END AS SALETYPE,saledetails.productcode,products.description,category,supplier1,
            products.categoryid,round(sum(stdprice),2) as turnover,round(sum(stdprice/(1+saledetails.stdvat/100)),2) as totalsales,round(sum(quantity*stdavecostprice),2) as avecogs,
            round(sum(quantity*stdlatecostprice),2) as latestcogs,round(sum(quantity*stdhicostprice),2) as highestcogs, 
            CASE WHEN products.serviceitem THEN round(sum(stdprice/(1+saledetails.stdvat/100)),2) ELSE round(sum(stdprice/(1+saledetails.stdvat/100))-sum(quantity*stdavecostprice),2) END as gp,round(avg(saledetails.stdunitprice),2) as avgsellingprice,
            round(min(saledetails.stdunitprice),2) as minsellingprice,round(max(saledetails.stdunitprice),2) as maxsellingprice,
            round(CASE WHEN sum(quantity*stdavecostprice)=0 THEN NULL ELSE (sum(stdprice/(1+saledetails.stdvat/100))-sum(quantity*stdavecostprice))/sum(quantity*stdavecostprice)*100 END,2) as markup,
            round((sum(stdprice/(1+saledetails.stdvat/100))-sum(quantity*stdavecostprice))/sum(stdprice/(1+saledetails.stdvat/100))*100,2) as margin,
            round(sum(quantity)) as unitssold,count(saledetails.saleid) as individualsales,
            departmentname
            from saledetails
            join products on saledetails.productcode=products.productcode
            left outer join categories on categories.categoryid=products.categoryid
            join departments on departments.departmentid=saledetails.departmentid
            join sales on sales.saleid=saledetails.saleid
            where sales.saledate>=%(from_date)s and sales.saledate<=%(to_date)s
            and quantity<>0 and stdprice<>0 and salestate='complete' group by SALETYPE,saledetails.productcode,products.serviceitem,products.description,products.categoryid,category,departmentname,supplier1  having sum(stdprice)<>0  order by round(sum(stdprice),2) desc
            """
    sql = currency_shift(sql, currencyid)
    db_cursor.execute(sql, params)
    rows = db_cursor.fetchall()
    products = []
    for (saletype, productcode, description, category, supplier1, categoryid, turnover, totalsales, avecogs, latestcogs, highestcogs, gp, avgsellingprice, minsellingprice, maxsellingprice, markup, margin, unitssold, individualsales, departmentname) in rows:
        products.append({"saletype": saletype, 
                         "productcode": productcode, 
                         "description": description, 
                         "category": category, 
                         "supplier1": supplier1, 
                         "categoryid": categoryid, 
                         "turnover": turnover, 
                         "totalsales": totalsales, 
                         "avecogs": avecogs, 
                         "latestcogs": latestcogs, 
                         "highestcogs": highestcogs, 
                         "gp": gp, 
                         "avgsellingprice": avgsellingprice, 
                         "minsellingprice": minsellingprice, 
                         "maxsellingprice": maxsellingprice, 
                         "markup": markup, 
                         "margin": margin, 
                         "unitssold": unitssold, 
                         "individualsales": individualsales, 
                         "departmentname": departmentname})
    return products

#Sales by Day
def get_sales_by_day(db_cursor, from_date, to_date, currencyid):
    logging.info("Getting sales by day")
    from_date = (datetime.datetime.strptime(to_date, '%Y-%m-%d') - datetime.timedelta(days=30)).strftime('%Y-%m-%d')
    params = {'from_date': from_date, 'to_date': to_date}
    sql = """
            select sales.saledate::date,round(sum(stdprice),2) as turnover,round(sum(stdprice/(1+saledetails.stdvat/100)),2) as totalsales,round(sum(quantity*stdavecostprice),2) as avecogs,
            round(sum(quantity*stdlatecostprice),2) as latestcogs,round(sum(quantity*stdhicostprice),2) as highestcogs,
            round(sum(stdprice/(1+saledetails.stdvat/100))-sum(quantity*stdavecostprice),2)  as gp,round(avg(saledetails.stdunitprice),2) as avgsellingprice,
            round(min(saledetails.stdunitprice),2) as minsellingprice,round(max(saledetails.stdunitprice),2) as maxsellingprice, round(CASE WHEN sum(quantity*stdavecostprice)=0 THEN NULL ELSE (sum(stdprice/(1+saledetails.stdvat/100))-sum(quantity*stdavecostprice))/sum(quantity*stdavecostprice)*100 END,2) as markup,
            round((sum(stdprice/(1+saledetails.stdvat/100))-sum(quantity*stdavecostprice))/sum(stdprice/(1+saledetails.stdvat/100))*100,2) as margin,
            round(sum(quantity),2) as unitssold,count(saledetails.saleid) as salecount
            from saledetails
            join products on saledetails.productcode=products.productcode
            join sales on sales.saleid=saledetails.saleid
            where sales.saledate>=%(from_date)s and sales.saledate<=%(to_date)s
            and quantity<>0 and stdprice<>0 and salestate='complete' group by sales.saledate::date  having sum(stdprice)<>0 
            order by saledate desc
        """
    sql = currency_shift(sql, currencyid)
    db_cursor.execute(sql, params)
    rows = db_cursor.fetchall()
    sales = []
    for (saledate,turnover,totalsales,avecogs,latestcogs,highestcogs,gp,avgsellingprice,minsellingprice,maxsellingprice,markup,margin,unitssold,salecount) in rows:
        sales.append({"saledate": saledate,
                        "turnover": turnover,
                        "totalsales": totalsales,
                        "avecogs": avecogs,
                        "latestcogs": latestcogs,
                        "highestcogs": highestcogs,
                        "gp": gp,
                        "avgsellingprice": avgsellingprice,
                        "minsellingprice": minsellingprice,
                        "maxsellingprice": maxsellingprice,
                        "markup": markup,
                        "margin": margin,
                        "unitssold": unitssold,
                        "salecount": salecount})
    return sales


#Sales by Month
def get_sales_by_month(db_cursor, from_date, to_date, currencyid):
    logging.info("Getting sales by month")
    from_date = (datetime.datetime.strptime(to_date, '%Y-%m-%d') - datetime.timedelta(days=183)).strftime('%Y-%m-%d')
    params = {'from_date': from_date, 'to_date': to_date}
    sql = """
             select to_char(sales.saledate, 'Month') as month,date_part('year',sales.saledate) as year,round(sum(stdprice),2) as turnover,round(sum(stdprice/(1+saledetails.stdvat/100)),2) as totalsales,round(sum(quantity*stdavecostprice),2) as avecogs,
            round(sum(quantity*stdlatecostprice),2) as latestcogs,round(sum(quantity*stdhicostprice),2) as highestcogs,
            round(sum(stdprice/(1+saledetails.stdvat/100))-sum(quantity*stdavecostprice),2)  as gp,round(avg(saledetails.stdunitprice),2) as avgsellingprice,
            round(min(saledetails.stdunitprice),2) as minsellingprice,round(max(saledetails.stdunitprice),2) as maxsellingprice, round(CASE WHEN sum(quantity*stdavecostprice)=0 THEN NULL ELSE (sum(stdprice/(1+saledetails.stdvat/100))-sum(quantity*stdavecostprice))/sum(quantity*stdavecostprice)*100 END,2) as markup,
            round((sum(stdprice/(1+saledetails.stdvat/100))-sum(quantity*stdavecostprice))/sum(stdprice/(1+saledetails.stdvat/100))*100,2) as margin,
            round(sum(quantity),2) as unitssold,count(saledetails.saleid) as salecount
            from saledetails
            join products on saledetails.productcode=products.productcode
            left outer join categories on categories.categoryid=products.categoryid
            join sales on sales.saleid=saledetails.saleid
            WHERE sales.saledate>=(%(to_date)s::date-interval '12 months') and sales.saledate<=%(to_date)s
            and quantity<>0 and stdprice<>0 and salestate='complete' group by to_char(sales.saledate, 'Month'),date_part('month',sales.saledate),date_part('year',sales.saledate)  having sum(stdprice)<>0 
            order by date_part('year',sales.saledate) desc,date_part('month',sales.saledate) desc
        """
    sql = currency_shift(sql, currencyid)
    db_cursor.execute(sql, params)
    rows = db_cursor.fetchall()
    sales = []
    for (month,year,turnover,totalsales,avecogs,latestcogs,highestcogs,gp,avgsellingprice,minsellingprice,maxsellingprice,markup,margin,unitssold,salecount) in rows:
        sales.append({"month": month,
                        "year": year,
                        "turnover": turnover,
                        "totalsales": totalsales,
                        "avecogs": avecogs,
                        "latestcogs": latestcogs,
                        "highestcogs": highestcogs,
                        "gp": gp,
                        "avgsellingprice": avgsellingprice,
                        "minsellingprice": minsellingprice,
                        "maxsellingprice": maxsellingprice,
                        "markup": markup,
                        "margin": margin,
                        "unitssold": unitssold,
                        "salecount": salecount})
    return sales

#STotal Sales
def get_total_sales_by_currency(db_cursor, from_date, to_date, currencyid):
    logging.info("Getting total sales by currency")
    params = {'from_date': from_date, 'to_date': to_date}
    sql = """
            select c.abbrev as currency, sum(CASE WHEN s.currencyid=1 THEN 0 ELSE saletotal  END) +
            sum(CASE WHEN s.currencyid=2 THEN 0 ELSE stdsaletotal  END) as saletotal , 
            SUM(CASE WHEN s.currencyid=2 THEN 0 ELSE 1  END) + SUM(CASE WHEN s.currencyid=1 THEN 0 ELSE 1  END) as no_of_sales
            from sales s join currencies c on c.currencyid=s.currencyid
            WHERE s.saledate>='2022-06-01' and s.saledate<='2023-07-01'
            group by c.abbrev
            order by c.abbrev
            """
    sql = currency_shift(sql, currencyid)
    db_cursor.execute(sql, params)
    rows = db_cursor.fetchall()
    sales = []
    for (currency,saletotal,no_of_sales) in rows:
        sales.append(
            {"currency" : currency,
            "saletotal" : saletotal,
            "no_of_sales" : no_of_sales}
        )
    return sales

def most_popular_categories(db_cursor, from_date, to_date, currencyid):
    logging.info("Getting most popular categories")
    params = {'from_date': from_date, 'to_date': to_date}
    sql = """SELECT categories.category, COUNT(*) AS quantity_sold
    FROM categories
    INNER JOIN products ON categories.categoryid = products.categoryid
    INNER JOIN saledetails ON products.productcode = saledetails.productcode
    INNER JOIN sales s ON saledetails.saleid = s.saleid
    where s.saledate>=%(from_date)s and s.saledate<=%(to_date)s
    GROUP BY categories.category
    ORDER BY quantity_sold DESC;"""

    db_cursor.execute(sql, params)
    rows = db_cursor.fetchall()
    products = []
    for (category,quantity_sold) in rows:
        products.append({"category": category,"quantity_sold": quantity_sold})
    return products


def stock_ageing(db_cursor, from_date, to_date, currencyid):
    logging.info("Getting stock ageing")
    params = {'from_date': from_date, 'to_date': to_date}
    sql = """SELECT sa.productcode, ROUND(sa.quantity, 0), sa.days, p.description
   FROM stockageing sa
   JOIN products p ON sa.productcode = p.productcode
   JOIN saledetails sd ON sa.productcode = sd.productcode
   JOIN sales s ON sd.saleid = s.saleid
   WHERE sa.days > 20 AND sa.quantity > 0 AND s.saledate>=%(from_date)s AND s.saledate<=%(to_date)s;"""

    db_cursor.execute(sql, params)
    rows = db_cursor.fetchall()
    products = []
    for (productcode,quantity,days,description) in rows:
        products.append({"productcode": productcode,"quantity": quantity,"days":days,"description":description})
    return products


def get_reordering_info(db_cursor, from_date, to_date, currencyid):
    logging.info("Getting reordering info")
    params = {'from_date': from_date, 'to_date': to_date}
    sql = """SELECT productcode,description,reorderlevel,round(unitsinstock) as unitsinstock,round(sales_last_30_days(productcode),2) as sales_last_30_days,
    round(sales_avg_per_month(productcode),2) as sales_avg_per_month,round(sales_last_30_days(productcode)-sales_avg_per_month(productcode),2) as difference 
    FROM products where reorderlevel>=unitsinstock and sales_avg_per_month(productcode)>0 order by sales_last_30_days(productcode) desc;"""

    db_cursor.execute(sql, params)
    rows = db_cursor.fetchall()
    products = []
    for (productcode,description,reorderlevel,unitsinstock,sales_last_30_days,sales_avg_per_month,difference) in rows:
        products.append({"productcode": productcode,"description": description,"reorderlevel":reorderlevel,"unitsinstock":unitsinstock,"sales_last_30_days":sales_last_30_days,"sales_avg_per_month":sales_avg_per_month,"difference":difference})
    return products

def get_session_summary(db_cursor, from_date, to_date, currencyid):
    logging.info("Getting session summary")
    params = {'from_date': from_date, 'to_date': to_date}
    ini_sql = "select initiatecashup(sessionid) from sessionstable where endtime is null"
    db_cursor.execute(ini_sql)
    sql = """select o.firstname||' '||o.lastname as fullname,s.sessionid,s.starttime::date as date,s.starttime,s.endtime,pm.method,c.abbrev,
            cu.sysamount, cu.cashieramount, cu.varamount from sessionstable s
            join cashup cu on s.sessionid=cu.sessionid
            join operators o on o.operatorid=cu.operatorid
            join paymentmethods pm on pm.id=cu.paymentmethodid
            join currencies c on c.currencyid=cu.currencyid
            order by  s.starttime::date desc,o.firstname||' '||o.lastname ,c.abbrev  limit 1000"""
    db_cursor.execute(sql, params)
    rows = db_cursor.fetchall()
    sessions = []
    for (fullname,sessionid,date,starttime,endtime,method,abbrev,sysamount,cashieramount,varamount) in rows:
        sessions.append({"fullname": fullname,
                        "sessionid": sessionid,
                        "date": date,
                        "starttime": starttime,
                        "endtime": endtime,
                        "method": method,
                        "abbrev": abbrev,
                        "sysamount": sysamount,
                        "cashieramount": cashieramount,
                        "varamount": varamount})
    return sessions

def get_session_preview(db_cursor, from_date, to_date, currencyid):
    logging.info("Getting session summary")
    params = {'from_date': from_date, 'to_date': to_date}
    ini_sql = "select initiatecashup(sessionid) from sessionstable where endtime is null"
    db_cursor.execute(ini_sql)
    sql = """select o.firstname||' '||o.lastname as fullname,count(s.sessionid) as sessions,s.starttime::date as date,pm.method,
           round(sum(cu.sysamount),2) as sysamount, round(sum(cu.cashieramount),2) as cashieramount, round(sum(cu.varamount),2) as varamount from sessionstable s
            join cashup cu on s.sessionid=cu.sessionid
            join operators o on o.operatorid=cu.operatorid
            join paymentmethods pm on pm.id=cu.paymentmethodid
            join currencies c on c.currencyid=cu.currencyid
            where s.starttime>=%(to_date)s
			group by o.firstname,o.lastname,s.starttime,pm.method
            order by  s.starttime::date desc,o.firstname||' '||o.lastname ,pm.method"""
    db_cursor.execute(sql, params)
    rows = db_cursor.fetchall()
    sessions = []
    for (fullname,nsessions,date,method,sysamount,cashieramount,varamount) in rows:
        sessions.append({"fullname": fullname,
                        "sessions": nsessions,
                        "date": date,
                        "method": method,
                        "sysamount": sysamount,
                        "cashieramount": cashieramount,
                        "varamount": varamount})
    # get the methods from sessions
    methods = []
    for s in sessions:
        if s['method'] not in methods:
            methods.append(s['method'])

    # get the fullnames from sessions
    fullnames = []
    for s in sessions:
        if s['fullname'] not in fullnames:
            fullnames.append(s['fullname'])
    
    # Create a list of dictionaries with fullname and methods as keys
    pivoted_sessions = []
    for f in fullnames:
        s = {'fullname': f}
        for m in methods:
            s[m] = 0
        pivoted_sessions.append(s)

    # get the total sysamount for each method and fullname
    for s in sessions:
        for p in pivoted_sessions:
            if s['fullname'] == p['fullname']:
                p[s['method']] = s['sysamount']
                
    return pivoted_sessions

#Get products sold today
def get_products_sold_today(db_cursor, from_date, to_date, currencyid):
    logging.info("Getting products sold today")
    params = {'from_date': from_date, 'to_date': to_date}
    sql = """select productcode,description,round(avg(stdunitprice),2) as average_unit_price,count(*) as quantity,
            round(avg(stdprice),2) as average_price from saledetails where saleid in 
            (select saleid from sales where saledate::date=%(to_date)s::date)
            group by productcode,description
            order by description"""
    sql = currency_shift(sql, currencyid)
    db_cursor.execute(sql, params)
    rows = db_cursor.fetchall()
    products = []
    for (productcode,description,average_unit_price,quantity,average_price) in rows:
        products.append({"productcode": productcode,
                        "description": description,
                        "average_unit_price": average_unit_price,
                        "quantity": quantity,
                        "average_price": average_price})
    return products
                

#Get any table as a list of dictionaries
def get_table(db_cursor, table_name, where_clause=None, params=None):
    logging.info("Getting table " + table_name)
    if where_clause:
        sql = "SELECT * FROM " + table_name + " WHERE " + where_clause
    else:
        sql = "SELECT * FROM " + table_name
    try:
        db_cursor.execute(sql, params)
        rows = db_cursor.fetchall()
        table = []
        for row in rows:
            table.append(dict(row))
        return table
    except Exception as e:
        logging.error("Unable to get table " + table_name)
        logging.error(e)
        return None
