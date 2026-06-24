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
    return "MS1 Server Ready Bro"

class CAR(Resource):
    # GET: Mengambil semua data ATAU mengambil 1 data berdasarkan ID (untuk mengisi form update)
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
            # PERBAIKAN PENCARIAN (Hanya Menambah Tanpa Merubah yang Lain)
            # ========================================================
            parser = reqparse.RequestParser()
            parser.add_argument('search', location='args') # Menangkap ?search=keyword dari appx.py
            args = parser.parse_args()
            keyword = args.get('search')

            if keyword:
                # Jika user mengetik keyword, saring data berdasarkan nama atau brand mobil
                rows = TBCarsWeb.select().where(
                    (TBCarsWeb.carname.contains(keyword)) | 
                    (TBCarsWeb.carbrand.contains(keyword))
                )
            else:
                # Jika tidak ada parameter pencarian, ambil semua data (Kondisi Asli Kamu)
                rows = TBCarsWeb.select()    
            # ========================================================

            datas=[]
            for row in rows:
                datas.append({
                    'id': row.id,
                    'carname': row.carname,
                    'carbrand': row.carbrand,
                    'carmodel': row.carmodel,
                    'carprice': row.carprice,
                    'description': row.description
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

    # PUT: Berfungsi untuk meng-update data mobil di database berdasarkan ID
    def put(self, id):
        parserData = reqparse.RequestParser()
        parserData.add_argument('carname')
        parserData.add_argument('carbrand')
        parserData.add_argument('carmodel')
        parserData.add_argument('carprice')
        parserData.add_argument('description')
        
        parserAmbilData = parserData.parse_args()
        
        try:
            # Cari datanya dulu di database berdasarkan ID
            car = TBCarsWeb.get(TBCarsWeb.id == id)
            
            # Update field datanya
            car.carname = parserAmbilData.get('carname')
            car.carbrand = parserAmbilData.get('carbrand')
            car.carmodel = parserAmbilData.get('carmodel')
            car.carprice = parserAmbilData.get('carprice')
            car.description = parserAmbilData.get('description')
            car.save() # Simpan perubahan ke file DB-A.db
            
            return {"message": "Data berhasil di-update"}, 200
        except TBCarsWeb.DoesNotExist:
            return {"message": "Data gagal di-update, ID tidak ditemukan"}, 404

    # DELETE: Berfungsi untuk menghapus data mobil dari database berdasarkan ID
    def delete(self, id):
        try:
            car = TBCarsWeb.get(TBCarsWeb.id == id)
            car.delete_instance() # Jalankan perintah hapus peewee
            return {"message": "Data berhasil dihapus"}, 200
        except TBCarsWeb.DoesNotExist:
            return {"message": "Data tidak ditemukan"}, 404

# PERBAIKAN UTAMA: Daftarkan endpoint agar menerima parameter ID di ujung URL-nya
api.add_resource(CAR, '/cars/', '/cars/<int:id>', endpoint="cars/")


if __name__ == '__main__':
    create_tables()
    app.run(
        host = '0.0.0.0',
        debug = 'True',
        port=5051
        )