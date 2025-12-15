import os
from flask import Flask, render_template, Response, request
from flask import send_file
import requests
import xml.etree.ElementTree as ET


app = Flask(__name__)

#URL de API Java
API_URL = "http://localhost:8080"
#Carpeta donde se guardarán los XML
REPORT_FOLDER = os.path.join(os.getcwd(), "reportes")

#Endpoint de la app web para el menu
@app.route("/")
def index():
    return render_template("index.html")


#funcion para guardar er reporte XML y permitir descarga
def generar_y_guardar_xml(nombre_archivo, xml_data):
    ruta_archivo = os.path.join(REPORT_FOLDER, nombre_archivo)

    with open(ruta_archivo, "wb") as f:
        f.write(xml_data)

    return send_file(
        ruta_archivo,
        as_attachment=True,
        download_name=nombre_archivo,
        mimetype="application/xml"
    )


#Endpoint de la app web para el reporte de avance del proyecto
@app.route("/reporte/avance/ver")
def reporte_avance():
    id_proyecto = request.args.get("id")  #el id viene del formulario

    #Por si no se ingreso un id
    if not id_proyecto:
        return "Error: Debes ingresar un ID de proyecto", 400

    response = requests.get(f"{API_URL}/reportes/avance/{id_proyecto}")#Aquí esta la URL de la api
    
    #Se verifica que exista un proyecto con ese id
    if response.status_code != 200:
        return f"Error: No existe el proyecto con ID {id_proyecto}", 404

    data = response.json()
    
    #MOSTRAR EN PANTALLA
    return render_template("reporte_avance.html", data=data)

    
#Endpoint para crear y guardar reporte XML de avance del proyecto
@app.route("/reporte/avance/xml")
def generar_reporte_avance():
    id_proyecto = request.args.get("id")

    if not id_proyecto:
        return "Error: Debes ingresar un ID de proyecto", 400

    response = requests.get(f"{API_URL}/reportes/avance/{id_proyecto}")

    if response.status_code != 200:
        return f"Error: No existe el proyecto con ID {id_proyecto}", 404

    data = response.json()

    #Se construye el XML
    root = ET.Element("ReporteAvance")
    for key, value in data.items():
        if key != "cronograma":
            ET.SubElement(root, key).text = str(value)

    cronograma = ET.SubElement(root, "Cronograma")
    for item in data.get("cronograma", []):
        etapa = ET.SubElement(cronograma, "Etapa")
        for k, v in item.items():
            ET.SubElement(etapa, k).text = str(v)

    xml_data = ET.tostring(root, encoding="utf-8")
    
    #Se guarda y descarga el XML
    return generar_y_guardar_xml(f"avance_proyecto_{id_proyecto}.xml", xml_data)


#Endpoint de la app web para el reporte de productividad del equipo
@app.route("/reporte/productividad/ver")
def reporte_productividad():
    id_equipo = request.args.get("id")
    if not id_equipo:
        return "Error: Debes ingresar un ID de equipo", 400

    response = requests.get(f"{API_URL}/reportes/productividad/{id_equipo}")#Aquí se consume de la api
    
    if response.status_code != 200:
        return f"Error: No existe el equipo con ID {id_equipo}", 404

    data = response.json()

    #MOSTRAR EN PANTALLA
    return render_template("reporte_productividad.html", data=data)


#Endpoint para crear y guardar reporte XML de productividad del equipo
@app.route("/reporte/productividad/xml")
def generar_reporte_productividad():
    id_equipo = request.args.get("id")
    if not id_equipo:
        return "Error: Debes ingresar un ID de equipo", 400

    response = requests.get(f"{API_URL}/reportes/productividad/{id_equipo}")#Aquí se consume de la api
    
    if response.status_code != 200:
        return f"Error: No existe el equipo con ID {id_equipo}", 404

    data = response.json()

    #Se genera el XML
    root = ET.Element("ReporteProductividad")
    for key, value in data.items():
        ET.SubElement(root, key).text = str(value)

    xml_data = ET.tostring(root, encoding="utf-8")
    
    #Se guarda y descarga el XML
    return generar_y_guardar_xml(f"productividad_equipo_{id_equipo}.xml", xml_data)


#Endpoint de la app web para el reporte financiero del proyecto
@app.route("/reporte/financiero/ver")
def reporte_financiero():
    id_proyecto = request.args.get("id")
    if not id_proyecto:
        return "Error: Debes ingresar un ID de proyecto", 400

    response = requests.get(f"{API_URL}/reportes/financiero/{id_proyecto}")
    
    if response.status_code != 200:
        return f"Error: No existe el proyecto con ID {id_proyecto}", 404

    data = response.json()

    #MOSTRAR EN PANTALLA
    return render_template("reporte_financiero.html", data=data)


#Endpoint para crear y guardar reporte XML financiero del proyecto
@app.route("/reporte/financiero/xml")
def generar_reporte_financiero():
    id_proyecto = request.args.get("id")

    if not id_proyecto:
        return "Error: Debes ingresar un ID de proyecto", 400

    response = requests.get(f"{API_URL}/reportes/financiero/{id_proyecto}")

    if response.status_code != 200:
        return f"Error: No existe el proyecto con ID {id_proyecto}", 404

    data = response.json()

    #Se crea el XML
    root = ET.Element("ReporteFinanciero")
    for key, value in data.items():
        ET.SubElement(root, key).text = str(value)

    xml_data = ET.tostring(root, encoding="utf-8")
    
    #Se guarda y descarga el XML
    return generar_y_guardar_xml(f"financiero_proyecto_{id_proyecto}.xml", xml_data)


if __name__ == "__main__":
    #Crea carpeta reportes si no existe
    if not os.path.exists(REPORT_FOLDER):
        os.makedirs(REPORT_FOLDER)

    app.run(debug=True)

