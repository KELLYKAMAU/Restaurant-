from flask import*
# start
app=Flask(__name__)
app.secret_key="gfhfjthj"
@app.route('/')
def home():
    # step 1:DATABASE CONNECTION
    import pymysql
    connection=pymysql.connect(host='localhost',user='root', password='',database='food_available')

    # cursor()
    cursor=connection.cursor()
    # fetch items
    # first
    sql_appetizers="select*from products where product_category='appetizers'"
    cursor.execute(sql_appetizers)
    data_appetizers=cursor.fetchall()
    
    # Second
    sql_beverages="select*from products where product_category='beverages'"
    cursor.execute(sql_beverages)
    data_beverages=cursor.fetchall()

    sql_colddrinks="select*from products where product_category='colddrinks'"
    cursor.execute(sql_colddrinks)
    data_colddrinks=cursor.fetchall()
    
    sql_dessert="select*from products where product_category='dessert'"
    cursor.execute(sql_dessert)
    data_dessert=cursor.fetchall()


    sql_meals="select*from products where product_category='meals'"
    cursor.execute(sql_meals)
    data_meals=cursor.fetchall()


   
    # end home
    return render_template('home.html',colddrinks=data_colddrinks,appetizers=data_appetizers,beverages=data_beverages,dessert=data_dessert,meals=data_meals)


@app.route('/upload',methods=['POST','GET'])
def upload():
    if request.method=='POST':
        product_name=request.form["product_name"]
        product_desc=request.form["product_desc"]
        product_cost=request.form["product_cost"]
        product_category=request.form["product_category"]
        product_image_name=request.files["product_image_name"]

        product_image_name.save('static/images/'+product_image_name.filename)
# database connections
        import pymysql
        connection=pymysql.connect(host='localhost',user='root',password='',database='food_available')
        # create cursor()
        cursor=connection.cursor()
        data=(product_name,product_desc,product_cost,product_category, product_image_name.filename)
        sql="insert into products (product_name,product_desc,product_cost,product_category, product_image_name) values(%s,%s,%s,%s,%s)"

    # use cursor to execute sql,then provide data on the placeholders
        cursor.execute(sql,data)
        # update(commiting)
        connection.commit()
        return render_template('upload.html',message="Added Successfuly")
    else:
        return render_template ('upload.html',message='please Add Product Information')
    


@app.route('/single/<product_id>')
def single(product_id):
    # step 1:database
    import pymysql
    connection = pymysql.connect(host='localhost',user='root', password='',database='food_available')

    # step 2:create a connection cursor
    cursor=connection.cursor()

    # write the sql query
    sql="select* from products where product_id=%s"
    cursor.execute(sql,(product_id))
    data=cursor.fetchone()
    return render_template('single.html',single=data)



    
@app.route('/register',methods=['POST','GET'])
def register():
    if request.method=='POST':
        # step1:Request data from the form
        user_name=request.form["user_name"]
        phone_number=request.form["phone_number"]
        email=request.form["user_email"]
        password=request.form["password"]
        confirm=request.form["confirm"]
        user_image_name=request.files["user_image_name"]
        # save the user image:static/users/
        user_image_name.save('static/users/' +user_image_name.filename)
        import pymysql
        connection = pymysql.connect(host='localhost',user='root', password='',database='food_available')
        cursor=connection.cursor()
      
    
        data=(user_name,phone_number,email,password,user_image_name.filename)
        if password!=confirm:
            return render_template('register.html',error='password dont match')
        elif len(password)<8:
            return render_template('register.html',error='password weak')
        else:
            sql="insert into clients(user_name,phone_number,email,password,user_image_name) values(%s,%s,%s,%s,%s)"
            cursor.execute(sql,data)
            connection.commit()
            from sms import send_sms
            send_sms(phone_number,f"Welcome{user_name}")
            return render_template('register.html',success='registered successfully')
        

    else:
        return render_template('register.html',message='please register your info')
        
@app.route('/vendors',methods=['POST','GET'])
def vendors():
    if request.method=='POST':
        # step1:Request data from the form
        firstname=request.form["firstname"]
        lastname=request.form["lastname"]
        county=request.form["county"]
        password=request.form["password"]
        confirm=request.form["confirm"]
        email=request.files["email"]
        # save the user image:static/users/
        
        import pymysql
        connection = pymysql.connect(host='localhost',user='root', password='',database='food_available')
        cursor=connection.cursor()
      
    
        data=(firstname,lastname,county,password,email)
        if password!=confirm:
            return render_template('vendors.html',error='password dont match')
        elif len(password)<8:
            return render_template('vendors.html',error='password weak')
        else:
            sql="insert into vendors(firstname,lastname,county,password,email) values(%s,%s,%s,%s,%s)"
            cursor.execute(sql,data)
            connection.commit()
            from sms import send_sms
            send_sms(email,f"Welcome{firstname}")
            return render_template('vendors.html',success='registered successfully')
        

    else:
        return render_template('register.html',message='please register your info')

@app.route('/login',methods=['POST','GET'])
def login():
    if request.method=='GET':
        return render_template('login.html',message='please enter your info')
    elif request.method=='POST':
        user_name=request.form["user_name"]
        password=request.form["password"]
        import pymysql
        connection = pymysql.connect(host='localhost',user='root', password='',database='food_available')
        cursor=connection.cursor()
        data=(user_name,password)
        sql="select * from clients where user_name=%s and password=%s"
        cursor.execute(sql,data)

        if cursor.rowcount==0:
            return render_template('login.html',Warning='login disabled')
        else:
            # fetch your info
            user=cursor.fetchone()
            session["key"]=user[1]
            session["phone"]=user[2]
            session["image"]=user[5]
            return redirect('/')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

# @app.route('vlogin')
# def vlogin():




# Below we only need to use a POST, as posted in our Single item
@app.route('/mpesa', methods = ['POST'])
def mpesa():
    # Receive the amount and phone from single item
    phone = request.form['phone']
    amount = request.form['amount']
    # import mpesa.py module
    from mpesa import stk_push
    stk_push(phone,amount)
    return render_template('payment.html')
   
    # Call the SIM Toolkit(stk) push function present in mpesa.py
    mpesa.stk_push(phone, amount)
    # SHow user below message.
    return '<h3>Please Complete Payment in Your Phone and we will deliver in minutes</h3>' \
    '<a href="/" class="btn btn-dark btn-sm">Back to Products</a>'

app.run(debug=True)
# ends