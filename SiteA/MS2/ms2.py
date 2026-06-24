from flask import Flask, jsonify
from peewee import *
from flask_restful import Resource, Api, reqparse 

app = Flask(__name__)
api = Api(app)

db = SqliteDatabase('../DB-A.db')

class BaseModel(Model):
    class Meta:
        database = db

class TBCarsWeb(BaseModel):
    carname = TextField()
    carbrand = TextField() 
    carmodel = TextField()
    carprice = TextField()
    description = TextField()

def create_tables():
    with db:
        db.create_tables([TBCarsWeb])

@app.route('/')
def masukkeindeks():
    return "MS2 Server Ready Bro"

class CAR(Resource):
    # GET: Mendukung ambil data berdasarkan ID, filter kata kunci (Search), atau tampilkan semua data
    def get(self, id=None):
        if id:
            # Jika ada ID di URL (misal: /cars/1), ambil data mobil tersebut untuk form update
            try:
                row = TBCarsWeb.get(TBCarsWeb.id == id)
                data_tunggal = {
                    'id': row.id,
                    'carname': row.carname,
                    'carbrand': row.carbrand,
                    'carmodel': row.carmodel,
                    'carprice': row.carprice,
                    'description': row.description
                }
                return jsonify(data_tunggal)
            except TBCarsWeb.DoesNotExist:
                return {"message": "Mobil tidak ditemukan"}, 404
        else:
            # ========================================================
            # PENYESUAIAN PENCARIAN DI MS2 (Sama Seperti MS1 & MS3)
            # ========================================================
            parser = reqparse.RequestParser()
            parser.add_argument('search', location='args') # Menangkap ?search=keyword dari appx.py
            args = parser.parse_args()
            keyword = args.get('search')

            if keyword:
                # Jika ada kata kunci, saring database DB-A berdasarkan nama atau brand mobil
                rows = TBCarsWeb.select().where(
                    (TBCarsWeb.carname.contains(keyword)) | 
                    (TBCarsWeb.carbrand.contains(keyword))
                )
            else:
                # Jika tidak ada parameter pencarian, tampilkan semua data seperti semula
                rows = TBCarsWeb.select()    
            # ========================================================

            datas=[]
            for row in rows:
                datas.append({
                    'id':row.id,
                    'carname':row.carname,
                    'carbrand':row.carbrand,
                    'carmodel':row.carmodel,
                    'carprice':row.carprice,
                    'description':row.description
                })
            return jsonify(datas)

    def post(self):
        parserData = reqparse.RequestParser()
        parserData.add_argument('carname')
        parserData.add_argument('carbrand')
        parserData.add_argument('carmodel')
        parserData.add_argument('carprice')
        parserData.add_argument('description')

        parserAmbilData = parserData.parse_args()

        fName = parserAmbilData.get('carname')
        fBrand = parserAmbilData.get('carbrand')
        fModel = parserAmbilData.get('carmodel')
        fPrice = parserAmbilData.get('carprice')
        fDescription = parserAmbilData.get('description')

        car_simpan = TBCarsWeb.create(
            carname = fName,
            carbrand = fBrand, 
            carmodel = fModel,
            carprice = fPrice,
            description = fDescription
            )

        rows = TBCarsWeb.select()    
        datas=[]
        for row in rows:
            datas.append({
                'id':row.id,
                'carname':row.carname,
                'carbrand':row.carbrand,
                'carmodel':row.carmodel,
                'carprice':row.carprice,
                'description':row.description
            })
        return jsonify(datas)

    # PUT: Berfungsi untuk meng-update data mobil di database DB-A lewat MS2 berdasarkan ID
    def put(self, id):
        parserData = reqparse.RequestParser()
        parserData.add_argument('carname')
        parserData.add_argument('carbrand')
        parserData.add_argument('carmodel')
        parserData.add_argument('carprice')
        parserData.add_argument('description')
        
        parserAmbilData = parserData.parse_args()
        
        try:
            car = TBCarsWeb.get(TBCarsWeb.id == id)
            car.carname = parserAmbilData.get('carname')
            car.carbrand = parserAmbilData.get('carbrand')
            car.carmodel = parserAmbilData.get('carmodel')
            car.carprice = parserAmbilData.get('carprice')
            car.description = parserAmbilData.get('description')
            car.save() # Simpan perubahan ke file DB-A.db
            
            return {"message": "Data berhasil di-update"}, 200
        except TBCarsWeb.DoesNotExist:
            return {"message": "Data gagal di-update, ID tidak ditemukan"}, 404

    # DELETE: Berfungsi untuk menghapus data mobil dari database DB-A lewat MS2 berdasarkan ID
    def delete(self, id):
        try:
            car = TBCarsWeb.get(TBCarsWeb.id == id)
            car.delete_instance() # Hapus dari DB-A
            return {"message": "Data berhasil dihapus"}, 200
        except TBCarsWeb.DoesNotExist:
            return {"message": "Data tidak ditemukan"}, 404

# PERBAIKAN URL ROUTING: Menambahkan parameter ID di backend routing agar PUT & DELETE aktif
api.add_resource(CAR, '/cars/', '/cars/<int:id>', endpoint="cars/")


if __name__ == '__main__':
    create_tables()
    app.run(
        host = '0.0.0.0',
        debug = 'True',
        port=5052 # Tetap berjalan di port 5052 milik MS2
        )