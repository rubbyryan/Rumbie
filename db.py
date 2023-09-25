import logging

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
    
def get_top_selling_products(db_cursor, from_date, to_date):
    logging.info("Getting top selling products")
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
    logging.info("Getting most profitable products")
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

#Sales by Product
def get_sales_by_product(db_cursor, from_date, to_date):
    logging.info("Getting sales by product")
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
            and quantity<>0 and stdprice<>0 and salestate='complete' group by SALETYPE,saledetails.productcode,products.serviceitem,products.description,products.categoryid,category,departmentname,supplier1  having sum(stdprice)<>0 
            """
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
def get_sales_by_day(db_cursor, from_date, to_date):
    logging.info("Getting sales by day")
    params = {'from_date': from_date, 'to_date': to_date}
    sql = """
            select sales.saledate::date,departmentname,round(sum(stdprice),2) as turnover,round(sum(stdprice/(1+saledetails.stdvat/100)),2) as totalsales,round(sum(quantity*stdavecostprice),2) as avecogs,
            round(sum(quantity*stdlatecostprice),2) as latestcogs,round(sum(quantity*stdhicostprice),2) as highestcogs,
            round(sum(stdprice/(1+saledetails.stdvat/100))-sum(quantity*stdavecostprice),2)  as gp,round(avg(saledetails.stdunitprice),2) as avgsellingprice,
            round(min(saledetails.stdunitprice),2) as minsellingprice,round(max(saledetails.stdunitprice),2) as maxsellingprice, round(CASE WHEN sum(quantity*stdavecostprice)=0 THEN NULL ELSE (sum(stdprice/(1+saledetails.stdvat/100))-sum(quantity*stdavecostprice))/sum(quantity*stdavecostprice)*100 END,2) as markup,
            round((sum(stdprice/(1+saledetails.stdvat/100))-sum(quantity*stdavecostprice))/sum(stdprice/(1+saledetails.stdvat/100))*100,2) as margin,
            round(sum(quantity),2) as unitssold,count(saledetails.saleid) as salecount
            from saledetails
            join products on saledetails.productcode=products.productcode
            left outer join categories on categories.categoryid=products.categoryid
            join sales on sales.saleid=saledetails.saleid
            join departments on departments.departmentid=saledetails.departmentid
            where sales.saledate>=%(from_date)s and sales.saledate<=%(to_date)s
            and quantity<>0 and stdprice<>0 and salestate='complete' group by sales.saledate::date,departmentname  having sum(stdprice)<>0 
            order by saledate
        """
    db_cursor.execute(sql, params)
    rows = db_cursor.fetchall()
    sales = []
    for (saledate,departmentname,turnover,totalsales,avecogs,latestcogs,highestcogs,gp,avgsellingprice,minsellingprice,maxsellingprice,markup,margin,unitssold,salecount) in rows:
        sales.append({"saledate": saledate,
                        "departmentname": departmentname,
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
def get_sales_by_month(db_cursor, from_date, to_date):
    logging.info("Getting sales by month")
    params = {'from_date': from_date, 'to_date': to_date}
    sql = """
             select to_char(sales.saledate, 'Month') as month,date_part('year',sales.saledate) as year,departmentname,round(sum(stdprice),2) as turnover,round(sum(stdprice/(1+saledetails.stdvat/100)),2) as totalsales,round(sum(quantity*stdavecostprice),2) as avecogs,
            round(sum(quantity*stdlatecostprice),2) as latestcogs,round(sum(quantity*stdhicostprice),2) as highestcogs,
            round(sum(stdprice/(1+saledetails.stdvat/100))-sum(quantity*stdavecostprice),2)  as gp,round(avg(saledetails.stdunitprice),2) as avgsellingprice,
            round(min(saledetails.stdunitprice),2) as minsellingprice,round(max(saledetails.stdunitprice),2) as maxsellingprice, round(CASE WHEN sum(quantity*stdavecostprice)=0 THEN NULL ELSE (sum(stdprice/(1+saledetails.stdvat/100))-sum(quantity*stdavecostprice))/sum(quantity*stdavecostprice)*100 END,2) as markup,
            round((sum(stdprice/(1+saledetails.stdvat/100))-sum(quantity*stdavecostprice))/sum(stdprice/(1+saledetails.stdvat/100))*100,2) as margin,
            round(sum(quantity),2) as unitssold,count(saledetails.saleid) as salecount
            from saledetails
            join products on saledetails.productcode=products.productcode
            left outer join categories on categories.categoryid=products.categoryid
            join sales on sales.saleid=saledetails.saleid
            join departments on departments.departmentid=saledetails.departmentid
            WHERE sales.saledate>=(%(to_date)s::date-interval '12 months') and sales.saledate<=%(to_date)s
            and quantity<>0 and stdprice<>0 and salestate='complete' group by to_char(sales.saledate, 'Month'),date_part('month',sales.saledate),date_part('year',sales.saledate),departmentname  having sum(stdprice)<>0 
            order by date_part('year',sales.saledate),date_part('month',sales.saledate)
        """
    db_cursor.execute(sql, params)
    rows = db_cursor.fetchall()
    sales = []
    for (month,year,departmentname,turnover,totalsales,avecogs,latestcogs,highestcogs,gp,avgsellingprice,minsellingprice,maxsellingprice,markup,margin,unitssold,salecount) in rows:
        sales.append({"month": month,
                        "year": year,
                        "departmentname": departmentname,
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
def get_total_sales_by_currency(db_cursor, from_date, to_date):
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

def most_popular_categories(db_cursor, from_date, to_date):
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


def stock_ageing(db_cursor, from_date, to_date):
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


def get_reordering_info(db_cursor, from_date, to_date):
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
