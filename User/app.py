from flask import *
import pickle
import numpy as np
from flask_mysqldb import MySQL
from functools import wraps
import pandas as pd
import seaborn as sns
from sklearn import *
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
import warnings
import pickle
global district
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

app = Flask(__name__)
app.config['MYSQL_HOST']='localhost'
app.config['MYSQL_USER']='root'
app.config['MYSQL_PASSWORD']='root'
app.config['MYSQL_DB']='CropRecommendation'
app.config['MYSQL_CURSORCLASS']='DictCursor'
mysql=MySQL(app)
model=pickle.load(open('../Model/model.pkl','rb'))
global district

fertilizers = {
    'Maize': 'Use Urea, DAP, and MOP for balanced nitrogen, phosphorus, and potassium application.',
    'Jowar': 'Apply Urea, SSP, and MOP to promote vegetative growth, root development, and grain quality.',
    'Sugarcane': 'Utilize Urea, SSP, MOP, and Zinc sulfate for cane growth, root development, juice quality, and zinc deficiency.',
    'Cotton': 'Fertilize with Urea, DAP, MOP, and micronutrients like Boron and Zinc for growth, flowering, fiber quality, and overall plant health.',
    'Coffee': 'Use Urea, SSP, MOP, and organic manures like compost for vegetative growth, root development, berry setting, and overall plant health.',
    'Paddy': 'Apply Urea, DAP, MOP, and Zinc sulfate to enhance tillering, root development, grain quality, and address zinc deficiency.',
    'Blackgram': 'Fertilize with DAP, SSP, and Potassium sulfate to support root development, seed formation, and plant health.',
    'Ragi': 'Use Urea, SSP, and MOP to promote vegetative growth, root development, and grain quality.',
    'Groundnut': 'Apply SSP, MOP, and Gypsum for root development, pod formation, and calcium supply for pod development.'}

@app.route('/login',methods=['POST','GET'])
def login():
    status=True

    if request.method=='POST':
        email=request.form["email"]
        pwd=request.form["upass"]
        cur=mysql.connection.cursor()
        cur.execute("select * from user where email=%s and password=%s",(email,pwd))
        data=cur.fetchone()
        if data:
            session['logged_in']=True
            session['username']=data["username"]
            flash('Login Successful','success')
            return redirect('home')
        else:
            flash('Invalid Login. Try Again','danger')
    return render_template("login.html")

##@app.route('/predict', methods=['GET', 'POST'])
##def upload():
##    global res
##    global district
##    if request.method == 'POST':
##        # Get the file from post request
##        district=request.form["district"]
##        
##        rainfall=request.form["rainfall"]
##        
##        humidity=request.form["humidity"]
##       
##        mintemp=request.form["mintemp"]
##        
##        maxtemp=request.form["maxtemp"]
##        
##        moisture=request.form["moisture"]
##        
##        minph=request.form["minph"]
##        
##        maxph=request.form["maxph"]
##        
##        df = pd.read_csv('../Dataset/train.csv')
##        dist = df['Location'].unique()
##        distdict = {}
##        num = 1
##        for i in dist:
##                        distdict[i] = num
##                        num = num+1
##        
##        model=pickle.load(open('../Model/model.pkl','rb'))
##        
##        int_features=[distdict[district],rainfall,humidity,mintemp,maxtemp,moisture,minph,maxph]
##        
##        final = [np.array(list(int_features))]
##        
##        prediction = model.predict(final)
##
##        fert = fertilizers[prediction[0]]
##        result = "The Recommended Crop is " + prediction[0] + "\nFertilizers: " + fert
##        return result
##    return None

@app.route('/predict', methods=['GET', 'POST'])
def predict():
    global res
    global district
    if request.method == 'POST':
        # Get form inputs
        district = request.form["district"]
        rainfall = float(request.form["rainfall"])
        humidity = float(request.form["humidity"])
        mintemp = float(request.form["mintemp"])
        maxtemp = float(request.form["maxtemp"])
        moisture = float(request.form["moisture"])
        minph = float(request.form["minph"])
        maxph = float(request.form["maxph"])

        # Encode district
        df = pd.read_csv('../Dataset/train.csv')
        dist = df['Location'].unique()
        distdict = {name: idx + 1 for idx, name in enumerate(dist)}
        encoded_district = distdict.get(district, 0)

        # Input features
        input_features = [encoded_district, rainfall, humidity, mintemp, maxtemp, moisture, minph, maxph]
        final_input = [np.array(input_features)]

        # Load models
        crop_model = pickle.load(open('../Model/crop_model.pkl', 'rb'))
        yield_model = pickle.load(open('../Model/yield_model.pkl', 'rb'))

        # Predict crop
        predicted_crop = crop_model.predict(final_input)[0]

        # Predict yield
        predicted_yield = yield_model.predict(final_input)[0]

        # Fertilizer recommendation
        fert = fertilizers.get(predicted_crop, "Fertilizer information not available")

        # Final result string
        result = f"The Recommended Crop is: {predicted_crop}."
        result += f"Recommended Fertilizers: {fert}."
        result += f"Expected Yield: {predicted_yield:.2f} tons/hectare"
        return result
    return None

from flask import send_file


@app.route('/')
def index():
    return render_template('login.html')

def is_logged_in(f):
	@wraps(f)
	def wrap(*args,**kwargs):
		if 'logged_in' in session:
			return f(*args,**kwargs)
		else:
			flash('Unauthorized, Please Login','danger')
			return redirect(url_for('login'))
	return wrap
  
#Registration  
@app.route('/reg',methods=['POST','GET'])
def reg():
    status=False
    if request.method=='POST':
        name=request.form["uname"]
        email=request.form["email"]
        pwd=request.form["upass"]
        cur=mysql.connection.cursor()
        cur.execute("insert into user(username,password,email) values(%s,%s,%s)",(name,pwd,email))
        mysql.connection.commit()
        cur.close()
        flash('Registration Successful. Login Here...','success')
        return redirect('login')
    return render_template("reg.html",status=status)

#Home page
@app.route("/home",methods=['POST','GET'])
@is_logged_in
def home():
    if request.method=='POST':
        if request.form.get("submit") == "Demo":
            df = pd.read_csv('../Dataset/train.csv')
            dist = df['Location'].unique()
            print('Demo Selected')
            return render_template('demo.html',data=dist)
        

    return render_template('home.html')
@app.route("/logout")
def logout():
	session.clear()
	flash('You are now logged out','success')
	return redirect(url_for('login'))

@app.route("/graph")
def graph():
   

    df = pd.read_csv('../Dataset/train.csv')
    df = df[df['Location'] == district]
    dataa = df['Crop'].unique()
    cropp = df['Crop'].value_counts()

    values = [cropp[i] for i in dataa]

    plt.pie(values, labels=dataa, autopct='%.2f%%') 
    plt.savefig('outt.png')
    plt.close()

    return send_file('outt.png', mimetype='image/png')

if __name__ ==  '__main__':
    app.secret_key='secret123'
    app.run(debug=False, host = '0.0.0.0')
