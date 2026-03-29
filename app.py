from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from decouple import config
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# CONFIGURACIÓN
app.app_context().push()
app.config['SQLALCHEMY_DATABASE_URI'] = config('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# MODELO
class Insurance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    age = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=True)

    def __init__(self, age):
        self.age = age

# SCHEMA
ma = Marshmallow(app)

class InsuranceSchema(ma.Schema):
    id = ma.Integer()
    age = ma.Integer()
    price = ma.Float()

# CREAR TABLAS
db.create_all()
print('Tablas en base de datos creadas')

# MODELO ML
import joblib
import numpy as np

model = joblib.load('./model/model.pkl')
sc_x = joblib.load('./model/scaler_x.pkl')
sc_y = joblib.load('./model/scaler_y.pkl')

def predict_price(age):
    age_sc = sc_x.transform(np.array([[age]]))
    prediction = model.predict(age_sc)
    prediction_sc = sc_y.inverse_transform(prediction)
    price = round(float(prediction_sc[0][0]), 2)
    return price

# RUTA INICIAL
@app.route('/')
def index():
    return jsonify({
        'title': 'TRABAJO FINAL MODULO 8',
        'message': 'AUTOR'
    })

# PREDICCIÓN
@app.route('/insurance_price', methods=['POST'])
def insurance_price():
    age = request.json['age']
    price = predict_price(age)

    return jsonify({
        'message': 'precio predicho',
        'edad': age,
        'prima_seguro': price
    })

# CREATE
@app.route('/insurance', methods=['POST'])
def create_insurance():
    age = request.json['age']
    price = predict_price(age)

    new_data = Insurance(age)
    new_data.price = price

    db.session.add(new_data)
    db.session.commit()

    data_schema = InsuranceSchema()
    return jsonify(data_schema.dump(new_data))

# READ ALL
@app.route('/insurance', methods=['GET'])
def get_insurance():
    data = Insurance.query.all()
    data_schema = InsuranceSchema(many=True)

    return jsonify(data_schema.dump(data))

# READ BY ID
@app.route('/insurance/<int:id>', methods=['GET'])
def get_insurance_by_id(id):
    data = Insurance.query.get(id)
    data_schema = InsuranceSchema()

    return jsonify(data_schema.dump(data)), 200 if data else 404

# UPDATE
@app.route('/insurance/<int:id>', methods=['PUT'])
def update_insurance(id):
    data = Insurance.query.get(id)

    if not data:
        return jsonify({'message': 'Registro no encontrado'}), 404

    age = request.json['age']
    price = predict_price(age)

    data.age = age
    data.price = price

    db.session.commit()

    data_schema = InsuranceSchema()
    return jsonify(data_schema.dump(data)), 200

# DELETE
@app.route('/insurance/<int:id>', methods=['DELETE'])
def delete_insurance(id):
    data = Insurance.query.get(id)

    if not data:
        return jsonify({'message': 'Registro no encontrado'}), 404

    db.session.delete(data)
    db.session.commit()

    return jsonify({'message': 'Registro eliminado correctamente'}), 200

# RUN
if __name__ == '__main__':
    app.run(debug=True)