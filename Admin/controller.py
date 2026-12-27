import cv2
import os, sys
import random
import string
import os
import warnings
import gc
import mysql.connector as mssql
import numpy as np
from sklearn.model_selection import train_test_split
import pandas as pd
from IPython.display import display
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import hashlib
import socket
global model
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
import pickle
import librosa
def getMachine_addr():
	os_type = sys.platform.lower()
	command = "wmic bios get serialnumber"
	return os.popen(command).read().replace("\n","").replace("	","").replace(" ","")

def getUUID_addr():
	os_type = sys.platform.lower()
	command = "wmic path win32_computersystemproduct get uuid"
	return os.popen(command).read().replace("\n","").replace("	","").replace(" ","")

def extract_command_result(key,string):
    substring = key
    index = string.find(substring)
    result = string[index + len(substring):]
    result = result.replace(" ","")
    result = result.replace("-","")
    return result

import numpy as np
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import log_loss
from sklearn.model_selection import train_test_split

def plot_loss_graph(df):
    import os
    if not os.path.exists("../Graphs"):
        os.makedirs("../Graphs")

    # Encode categorical 'Location'
    dist = df['Location'].unique()
    distdict = {name: idx + 1 for idx, name in enumerate(dist)}
    df['Location'] = df['Location'].map(distdict)

    x = df[['Location', 'rain', 'Humidity', 'Min Temperature',
            'Max Temperature', 'Moisture level', 'Min Ph', 'Max Ph']].values
    y = df['Crop'].values

    X_train, X_test, y_train, y_test = train_test_split(x, y, test_size=0.2, random_state=0)

    estimators_range = range(10, 260, 20)
    losses = []

    for n in estimators_range:
        clf = RandomForestClassifier(
            n_estimators=n,
            criterion='entropy',
            max_depth=6,
            max_features=1,
            min_samples_leaf=1,
            random_state=42
        )
        clf.fit(X_train, y_train)
        y_prob = clf.predict_proba(X_test)
        current_loss = log_loss(y_test, y_prob, labels=clf.classes_)
        losses.append(current_loss)

    # Plot the loss graph
    plt.figure(figsize=(8, 5))
    plt.plot(estimators_range, losses, marker='o', linestyle='-', color='red')
    plt.title('Log Loss vs Number of Estimators')
    plt.xlabel('Number of Estimators')
    plt.ylabel('Log Loss')
    plt.grid(True)
    plt.savefig('../Graphs/loss_graph.png')
    plt.close()

##def train():
##    import pandas as pd
##    from sklearn.ensemble import RandomForestRegressor
##    from sklearn.metrics import mean_squared_error
##    import pickle
##    # Load the CSV dataset using Pandas
##    warnings.filterwarnings("ignore")
##
##    df = pd.read_csv('../Dataset/train.csv')
##    dist = df['Location'].unique()
##    distdict = {}
##    num = 1
##    for i in dist:
##                    distdict[i] = num
##                    num = num+1
##    x = df[['Location','rain','Humidity', 'Min Temperature', 'Max Temperature', 'Moisture level', 'Min Ph','Max Ph']]
##    x = np.array(x)
##    for i in x:
##                    i[0] = int(distdict[i[0]])
##                    print(i)
##    y = df['Crop']
##    y = np.array(y)
##    X_train,X_test,y_train,y_test = train_test_split(x,y,test_size = 0.2,random_state = 0)
##    clf = RandomForestClassifier(n_estimators=230,criterion='entropy',max_depth=6,max_features=1,min_samples_leaf=1).fit(X_train,y_train)
##    pickle.dump(clf,open('../Model/model.pkl','wb'))
##    model=pickle.load(open('../Model/model.pkl','rb'))
##
##    import matplotlib.pyplot as plt
##    from sklearn.metrics import accuracy_score, confusion_matrix, ConfusionMatrixDisplay
##
##    # Evaluate model
##    train_accuracy = clf.score(X_train, y_train)
##    test_accuracy = clf.score(X_test, y_test)
##    # Plot Accuracy Bar Chart
##    plt.figure(figsize=(6,4))
##    plt.bar(['Train Accuracy', 'Test Accuracy'], [train_accuracy, test_accuracy], color=['skyblue', 'orange'])
##    plt.ylim(0, 1)
##    plt.title('Random Forest Model Accuracy')
##    plt.ylabel('Accuracy')
##    plt.savefig('../Graphs/accuracy_plot.png')
##    plt.close()
##    plot_loss_graph(df)

def train():
    import pandas as pd
    import numpy as np
    import pickle
    import warnings
    import os
    import matplotlib.pyplot as plt
    from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import accuracy_score, mean_squared_error

    warnings.filterwarnings("ignore")

    # Load dataset
    df = pd.read_csv('../Dataset/train.csv')

    # Drop rows with missing Yield In Quintal values
    df = df.dropna(subset=['Yield In Quintal'])
    # Convert district to numbers AFTER cleaning
    dist = df['Location'].unique()
    distdict = {name: idx + 1 for idx, name in enumerate(dist)}
    df['Location'] = df['Location'].map(distdict)
    # Extract x and y from the cleaned dataset
    x = df[['Location', 'rain', 'Humidity', 'Min Temperature', 'Max Temperature',
                'Moisture level', 'Min Ph', 'Max Ph']].values
    y_crop = df['Crop'].values
    y_yield = df['Yield In Quintal'].values


    # === 1. Train Crop Classifier ===
    X_train_c, X_test_c, y_train_c, y_test_c = train_test_split(x, y_crop, test_size=0.2, random_state=0)

    crop_model = RandomForestClassifier(n_estimators=230, criterion='entropy', max_depth=6,
                                        max_features=1, min_samples_leaf=1, random_state=42)
    crop_model.fit(X_train_c, y_train_c)

    # Save crop model
    pickle.dump(crop_model, open('../Model/crop_model.pkl', 'wb'))

    # Accuracy plot
    train_acc = crop_model.score(X_train_c, y_train_c)
    test_acc = crop_model.score(X_test_c, y_test_c)

    if not os.path.exists("../Graphs"):
        os.makedirs("../Graphs")

    plt.figure(figsize=(6, 4))
    plt.bar(['Train Accuracy', 'Test Accuracy'], [train_acc, test_acc], color=['green', 'purple'])
    plt.title("Crop Classification Accuracy")
    plt.ylim(0, 1)
    plt.ylabel("Accuracy")
    plt.savefig("../Graphs/accuracy_plot.png")
    plt.close()

    # === 2. Train Yield Regressor ===
    
    # Drop rows where 'Yield In Quintal' is NaN
    df = df.dropna(subset=['Yield In Quintal'])

    # Now proceed with encoding and model training
    y_yield = df['Yield In Quintal'].values

    y_yield = df['Yield In Quintal'].values
    X_train_y, X_test_y, y_train_y, y_test_y = train_test_split(x, y_yield, test_size=0.2, random_state=0)

    yield_model = RandomForestRegressor(n_estimators=230, max_depth=6, max_features=1,
                                        min_samples_leaf=1, random_state=42)
    yield_model.fit(X_train_y, y_train_y)

    # Save yield model
    pickle.dump(yield_model, open('../Model/yield_model.pkl', 'wb'))

    # Evaluate and plot MSE
    train_mse = mean_squared_error(y_train_y, yield_model.predict(X_train_y))
    test_mse = mean_squared_error(y_test_y, yield_model.predict(X_test_y))

    plt.figure(figsize=(6, 4))
    plt.bar(['Train MSE', 'Test MSE'], [train_mse, test_mse], color=['blue', 'red'])
    plt.title("Yield Prediction MSE")
    plt.ylabel("Mean Squared Error")
    plt.savefig("../Graphs/yield_mse.png")
    plt.close()

def save_model():
        with open('../Model/crop_model.pkl', 'rb') as file:
            loaded_model = pickle.load(file)
            if(loaded_model):
                return True
            else:
                return False

def plot_accuracy():
    image = cv2.imread('../Plots/loss.png')
    return image

def plot_loss():
    image = cv2.imread('../Plots/loss.png')
    return image

def md5(input_string):
    md5_hash = hashlib.md5()
    md5_hash.update(input_string.encode('utf-8'))
    return md5_hash.hexdigest()

def get_ip_address_of_host():
    mySocket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        mySocket.connect(('10.255.255.255', 1))
        myIPLAN = mySocket.getsockname()[0]
    except:
        myIPLAN = '127.0.0.1'
    finally:
        mySocket.close()
    return myIPLAN

def key_validate(str):
    conn = mssql.connect(
        user='root', password='root', host='localhost', database='fuel'
        )
    cur = conn.cursor()
    private_key = extract_command_result("SerialNumber",getMachine_addr()) + extract_command_result("UUID",getUUID_addr())
    if private_key in str:
        cur.execute("select * from SOFTKEY where private_key = %s and public_key = %s",(md5(private_key),md5(extract_command_result(private_key,str))))
        data=cur.fetchone()
        if data:
            return True
        else:
            return False
    else:
        return False
