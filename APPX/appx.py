from flask import Flask, render_template, request, redirect, url_for
import json, requests

app = Flask(__name__)

@app.route('/')
def masukkeindeks():
    # Proteksi try-except jika server MS sedang mati agar gateway tidak crash
    try:
        alamatserver_ms1_dba = "http://localhost:5051/cars"
        datas_dba = requests.get(alamatserver_ms1_dba)
        rows_dba = json.loads(datas_dba.text)
    except:
        rows_dba = []

    try:
        alamatserver_ms3_dbb = "http://localhost:5053/cars"
        datas_dbb = requests.get(alamatserver_ms3_dbb)
        rows_dbb = json.loads(datas_dbb.text)
    except:
        rows_dbb = []

    return render_template('index.html', rows_dba=rows_dba,  rows_dbb=rows_dbb)

@app.route('/ms1')
def ms1():
    servermana='MS1'
    alamatserver = "http://localhost:5051/cars"
    datas = requests.get(alamatserver)
    rows = json.loads(datas.text)
    return render_template('indexms.html', rows=rows,  servermana=servermana, DB='DB-A')

@app.route('/ms2')
def ms2():
    servermana = 'MS2'

    try:
        datas_dba = requests.get("http://localhost:5051/cars")
        rows_dba = json.loads(datas_dba.text)
    except:
        rows_dba = []

    try:
        datas_dbb = requests.get("http://localhost:5053/cars")
        rows_dbb = json.loads(datas_dbb.text)
    except:
        rows_dbb = []

    return render_template(
        'indexms.html',
        rows_dba=rows_dba,
        rows_dbb=rows_dbb,
        servermana=servermana,
        DB='DB-A & DB-B'
    )

@app.route('/ms3')
def ms3():
    servermana='MS3'
    alamatserver = "http://localhost:5053/cars"
    datas = requests.get(alamatserver)
    rows = json.loads(datas.text)
    return render_template('indexms.html',  rows=rows,servermana=servermana, DB='DB-B')

@app.route('/createcar/<ms>')
def createcar(ms):
    try:
        return render_template('createcar.html', servermana=ms)
    except:
        ms = 'MS1'
        return render_template('createcar.html', servermana=ms)

@app.route('/createcarsave_ms1', methods=['GET','POST'])
def createcarsave_ms1():
    fName = request.form['carName']
    fBrand = request.form['carBrand']
    fModel = request.form['carModel']
    fPrice = request.form['carPrice']
    fdesc = "input from appx to MS1"

    datacar = {
        "carname" : fName,
        "carbrand" : fBrand, 
        "carmodel" : fModel,
        "carprice" : fPrice,
        "description":fdesc
    }
    
    datacar_json = json.dumps(datacar)
    alamatserver = "http://localhost:5051/cars/"
    headers = {'Content-Type':'application/json', 'Accept':'text/plain'}
    kirimdata = requests.post(alamatserver, data=datacar_json, headers=headers)
    return redirect(url_for('ms1'))

@app.route('/createcarsave_ms2', methods=['GET','POST'])
def createcarsave_ms2():
    fName = request.form['carName']
    fBrand = request.form['carBrand']
    fModel = request.form['carModel']
    fPrice = request.form['carPrice']
    fdesc = "input from appx to MS2"

    datacar = {
        "carname" : fName,
        "carbrand" : fBrand, 
        "carmodel" : fModel,
        "carprice" : fPrice,
        "description":fdesc
    }
    
    datacar_json = json.dumps(datacar)
    alamatserver = "http://localhost:5052/cars/"
    headers = {'Content-Type':'application/json', 'Accept':'text/plain'}
    kirimdata = requests.post(alamatserver, data=datacar_json, headers=headers)
    return redirect(url_for('ms2'))


@app.route('/createcarsave_ms3', methods=['GET','POST'])
def createcarsave_ms3():
    fName = request.form['carName']
    fBrand = request.form['carBrand']
    fModel = request.form['carModel']
    fPrice = request.form['carPrice']
    fdesc = "input from appx to MS3"

    datacar = {
        "carname" : fName,
        "carbrand" : fBrand, 
        "carmodel" : fModel,
        "carprice" : fPrice,
        "description":fdesc
    }
    
    datacar_json = json.dumps(datacar)
    alamatserver = "http://localhost:5053/cars/"
    headers = {'Content-Type':'application/json', 'Accept':'text/plain'}
    kirimdata = requests.post(alamatserver, data=datacar_json, headers=headers)
    return redirect(url_for('ms3'))


@app.route('/readcar/<ms>')
def readcar(ms):
    if ms in ['MS1','MS2']:
        alamatserver = "http://localhost:5051/cars"
        datas = requests.get(alamatserver)
        rows = json.loads(datas.text)
        return render_template('readcar.html', rows=rows, servermana=ms, DB='DB-A')

    elif ms in ['MS3']:
        alamatserver = "http://localhost:5053/cars"
        datas = requests.get(alamatserver)
        rows = json.loads(datas.text)
        return render_template('readcar.html', rows=rows, servermana=ms, DB='DB-B')


# ========================================================
# PERBAIKAN FITUR UPDATE (Disesuaikan Per-MS - Opsi A)
# ========================================================

# Jalur untuk menangkap ID Mobil dan memuat data lamanya ke dalam Form
@app.route('/updatecar/<ms>/<id>')
def updatecar_with_data(ms, id):
    if ms == 'MS1': port = "5051"
    elif ms == 'MS2': port = "5052"
    else: port = "5053"

    alamatserver = f"http://localhost:{port}/cars/{id}"
    
    try:
        datas = requests.get(alamatserver)
        car_data = json.loads(datas.text)
        return render_template('updatecar.html', car=car_data, servermana=ms, rows=None)
    except:
        return redirect(url_for('masukkeindeks'))

# Fallback/Dinamis Route jika diakses berdasarkan parameter MS saja dari navbar atas
@app.route('/updatecar/<ms>')
def updatecar_with_ms(ms):
    if ms == 'MS1': port = "5051"
    elif ms == 'MS2': port = "5052"
    else: port = "5053"

    try:
        datas = requests.get(f"http://localhost:{port}/cars")
        rows = json.loads(datas.text)
        # Mengirimkan rows agar di updatecar.html dicetak menjadi tabel pilihan
        return render_template('updatecar.html', rows=rows, servermana=ms, car=None)
    except:
        return render_template('updatecar.html', rows=[], servermana=ms, car=None)

# Rute standar jika menu Update diakses langsung dari home dashboard (Default ke MS1)
@app.route('/updatecar')
def updatecar():
    return redirect(url_for('updatecar_with_ms', ms='MS1'))


# Proses Jalur Update Save untuk MS1
@app.route('/updatecarsave_ms1', methods=['POST'])
def updatecarsave_ms1():
    car_id = request.form['carId']
    fName = request.form['carName']
    fBrand = request.form['carBrand']
    fModel = request.form['carModel']
    fPrice = request.form['carPrice']
    fdesc = "updated from appx to MS1"

    datacar = {
        "carname" : fName, "carbrand" : fBrand, 
        "carmodel" : fModel, "carprice" : fPrice, "description": fdesc
    }
    datacar_json = json.dumps(datacar)
    headers = {'Content-Type':'application/json', 'Accept':'text/plain'}
    
    alamatserver = f"http://localhost:5051/cars/{car_id}" 
    requests.put(alamatserver, data=datacar_json, headers=headers)
    # Dialihkan ke rute readcar bawa parameter konteks servernya
    return redirect(url_for('readcar', ms='MS1'))


# Proses Jalur Update Save untuk MS2
@app.route('/updatecarsave_ms2', methods=['POST'])
def updatecarsave_ms2():
    car_id = request.form['carId']
    fName = request.form['carName']
    fBrand = request.form['carBrand']
    fModel = request.form['carModel']
    fPrice = request.form['carPrice']
    fdesc = "updated from appx to MS2"

    datacar = {
        "carname" : fName, "carbrand" : fBrand, 
        "carmodel" : fModel, "carprice" : fPrice, "description": fdesc
    }
    datacar_json = json.dumps(datacar)
    headers = {'Content-Type':'application/json', 'Accept':'text/plain'}
    
    alamatserver = f"http://localhost:5052/cars/{car_id}" 
    requests.put(alamatserver, data=datacar_json, headers=headers)
    return redirect(url_for('readcar', ms='MS2'))


# Proses Jalur Update Save untuk MS3
@app.route('/updatecarsave_ms3', methods=['POST'])
def updatecarsave_ms3():
    car_id = request.form['carId']
    fName = request.form['carName']
    fBrand = request.form['carBrand']
    fModel = request.form['carModel']
    fPrice = request.form['carPrice']
    fdesc = "updated from appx to MS3"

    datacar = {
        "carname" : fName, "carbrand" : fBrand, 
        "carmodel" : fModel, "carprice" : fPrice, "description": fdesc
    }
    datacar_json = json.dumps(datacar)
    headers = {'Content-Type':'application/json', 'Accept':'text/plain'}
    
    alamatserver = f"http://localhost:5053/cars/{car_id}" 
    requests.put(alamatserver, data=datacar_json, headers=headers)
    return redirect(url_for('readcar', ms='MS3'))


# ========================================================
# FITUR DELETE (Menampilkan List Sesuai Konteks MS)
# ========================================================

@app.route('/deletecar/<ms>')
def deletecar_with_ms(ms):
    if ms == 'MS1': port = "5051"
    elif ms == 'MS2': port = "5052"
    else: port = "5053"

    alamatserver = f"http://localhost:{port}/cars"
    try:
        datas = requests.get(alamatserver)
        rows = json.loads(datas.text)
        return render_template('deletecar.html', rows=rows, servermana=ms)
    except:
        return render_template('deletecar.html', rows=[], servermana=ms)

@app.route('/deletecar_ms1/<id>', methods=['GET', 'POST'])
def deletecar_ms1(id):
    alamatserver = f"http://localhost:5051/cars/{id}"
    requests.delete(alamatserver)
    return redirect(url_for('deletecar_with_ms', ms='MS1'))

@app.route('/deletecar_ms2/<id>', methods=['GET', 'POST'])
def deletecar_ms2(id):
    alamatserver = f"http://localhost:5052/cars/{id}"
    requests.delete(alamatserver)
    return redirect(url_for('deletecar_with_ms', ms='MS2'))

@app.route('/deletecar_ms3/<id>', methods=['GET', 'POST'])
def deletecar_ms3(id):
    alamatserver = f"http://localhost:5053/cars/{id}"
    requests.delete(alamatserver)
    return redirect(url_for('deletecar_with_ms', ms='MS3'))

@app.route('/deletecar')
def deletecar():
    return redirect(url_for('deletecar_with_ms', ms='MS1'))


# ========================================================
# FITUR SEARCH (Gabungan Semua MS)
# ========================================================
@app.route('/searchcar', methods=['GET', 'POST'])
def searchcar():
    if request.method == 'POST':
        keyword = request.form['keyword'] 
        
        try:
            alamat_ms1 = f"http://localhost:5051/cars?search={keyword}"
            datas_ms1 = requests.get(alamat_ms1)
            rows_ms1 = json.loads(datas_ms1.text) if datas_ms1.status_code == 200 else []
        except:
            rows_ms1 = []
            
        try:
            alamat_ms3 = f"http://localhost:5053/cars?search={keyword}"
            datas_ms3 = requests.get(alamat_ms3)
            rows_ms3 = json.loads(datas_ms3.text) if datas_ms3.status_code == 200 else []
        except:
            rows_ms3 = []
        
        hasil_gabungan = rows_ms1 + rows_ms3
        return render_template('searchcar.html', rows=hasil_gabungan, keyword=keyword, servermana='MS1')
        
    return render_template('searchcar.html', rows=None, servermana='MS1')


if __name__ == '__main__':
    app.run(
        host = '0.0.0.0',
        debug = True
    )