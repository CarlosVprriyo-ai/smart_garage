from flask import Flask, render_template, request, jsonify, redirect, url_for
import sqlite3
from datetime import datetime, timedelta
import json

app = Flask(__name__)

DATABASE = 'smart_garage.db'

def get_db():
    """Conexión a la base de datos"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# ============ RUTAS PRINCIPALES ============

@app.route('/')
def index():
    """Página principal"""
    return render_template('index.html')

@app.route('/diagnostico')
def diagnostico():
    """Página de diagnóstico de fallas"""
    return render_template('diagnostico.html')

@app.route('/vehiculos')
def vehiculos():
    """Página de gestión de vehículos"""
    conn = get_db()
    vehiculos = conn.execute('SELECT * FROM vehiculos ORDER BY id DESC').fetchall()
    conn.close()
    return render_template('vehiculos.html', vehiculos=vehiculos)

@app.route('/historial')
def historial():
    """Página de historial de mantenimientos"""
    conn = get_db()
    mantenimientos = conn.execute('''
        SELECT m.*, v.marca, v.modelo, v.anio 
        FROM mantenimientos m
        JOIN vehiculos v ON m.vehiculo_id = v.id
        ORDER BY m.fecha DESC
    ''').fetchall()
    conn.close()
    return render_template('historial.html', mantenimientos=mantenimientos)

@app.route('/codigos-obd')
def codigos_obd():
    """Página de búsqueda de códigos OBD-II"""
    return render_template('codigos_obd.html')


# ============ API ENDPOINTS ============

@app.route('/api/buscar-fallas', methods=['POST'])
def buscar_fallas():
    """Buscar fallas por síntomas"""
    data = request.get_json()
    sintomas = data.get('sintomas', '').lower()
    
    if not sintomas:
        return jsonify({'error': 'Debe ingresar síntomas'}), 400
    
    conn = get_db()
    palabras_clave = sintomas.split()
    resultados = []
    
    fallas = conn.execute('SELECT * FROM fallas_comunes').fetchall()
    
    for falla in fallas:
        coincidencias = sum(
            palabra in falla['sintomas'].lower() or 
            palabra in falla['categoria'].lower() or
            palabra in falla['causa'].lower()
            for palabra in palabras_clave
        )
        if coincidencias > 0:
            resultados.append({
                'id': falla['id'],
                'categoria': falla['categoria'],
                'sintomas': falla['sintomas'],
                'causa': falla['causa'],
                'solucion': falla['solucion'],
                'urgencia': falla['urgencia'],
                'costo_estimado': falla['costo_estimado'],
                'relevancia': coincidencias
            })
    
    resultados.sort(key=lambda x: x['relevancia'], reverse=True)
    conn.close()
    return jsonify(resultados[:5])


@app.route('/api/vehiculos', methods=['GET', 'POST'])
def api_vehiculos():
    """API para gestionar vehículos"""
    conn = get_db()
    
    if request.method == 'GET':
        vehiculos = conn.execute('SELECT * FROM vehiculos').fetchall()
        conn.close()
        return jsonify([dict(v) for v in vehiculos])
    
    elif request.method == 'POST':
        data = request.get_json()
        conn.execute('''
            INSERT INTO vehiculos (marca, modelo, anio, kilometraje, placa)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            data['marca'],
            data['modelo'],
            data['anio'],
            data['kilometraje'],
            data['placa']
        ))
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Vehículo agregado correctamente'})


@app.route('/api/mantenimientos', methods=['GET', 'POST'])
def api_mantenimientos():
    """API para gestionar mantenimientos"""
    conn = get_db()
    
    if request.method == 'GET':
        vehiculo_id = request.args.get('vehiculo_id')
        
        if vehiculo_id:
            mantenimientos = conn.execute('''
                SELECT * FROM mantenimientos 
                WHERE vehiculo_id = ? 
                ORDER BY fecha DESC
            ''', (vehiculo_id,)).fetchall()
        else:
            mantenimientos = conn.execute('''
                SELECT m.*, v.marca, v.modelo 
                FROM mantenimientos m
                JOIN vehiculos v ON m.vehiculo_id = v.id
                ORDER BY m.fecha DESC
            ''').fetchall()
        
        conn.close()
        return jsonify([dict(m) for m in mantenimientos])
    
    elif request.method == 'POST':
        data = request.get_json()
        fecha_actual = datetime.strptime(data['fecha'], '%Y-%m-%d')
        
        intervalos = {
            'Cambio de aceite': 90,
            'Revisión de frenos': 180,
            'Cambio de filtros': 90,
            'Revisión general': 180,
            'Alineación y balanceo': 180,
            'Cambio de llantas': 365,
            'Revisión de batería': 365,
            'Otro': 180
        }
        
        dias_siguiente = intervalos.get(data['tipo'], 180)
        proximo_mantenimiento = fecha_actual + timedelta(days=dias_siguiente)
        
        conn.execute('''
            INSERT INTO mantenimientos 
            (vehiculo_id, tipo, descripcion, costo, fecha, kilometraje, proximo_mantenimiento)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            data['vehiculo_id'],
            data['tipo'],
            data.get('descripcion', ''),
            data.get('costo', 0),
            data['fecha'],
            data.get('kilometraje', 0),
            proximo_mantenimiento.strftime('%Y-%m-%d')
        ))
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Mantenimiento registrado correctamente'})


@app.route('/api/alertas')
def api_alertas():
    """Obtener alertas de mantenimientos próximos"""
    conn = get_db()
    
    fecha_actual = datetime.now()
    fecha_limite = fecha_actual + timedelta(days=30)
    
    alertas = conn.execute('''
        SELECT m.*, v.marca, v.modelo, v.placa
        FROM mantenimientos m
        JOIN vehiculos v ON m.vehiculo_id = v.id
        WHERE m.proximo_mantenimiento <= ?
        ORDER BY m.proximo_mantenimiento ASC
    ''', (fecha_limite.strftime('%Y-%m-%d'),)).fetchall()
    
    conn.close()
    
    resultado = []
    for alerta in alertas:
        dias_restantes = (datetime.strptime(alerta['proximo_mantenimiento'], '%Y-%m-%d') - fecha_actual).days
        resultado.append({
            'vehiculo': f"{alerta['marca']} {alerta['modelo']} ({alerta['placa']})",
            'tipo': alerta['tipo'],
            'fecha_programada': alerta['proximo_mantenimiento'],
            'dias_restantes': dias_restantes,
            'urgencia': 'alta' if dias_restantes <= 7 else 'media' if dias_restantes <= 15 else 'baja'
        })
    
    return jsonify(resultado)


@app.route('/api/estadisticas')
def api_estadisticas():
    """Obtener estadísticas generales"""
    conn = get_db()
    
    total_vehiculos = conn.execute('SELECT COUNT(*) as total FROM vehiculos').fetchone()['total']
    total_mantenimientos = conn.execute('SELECT COUNT(*) as total FROM mantenimientos').fetchone()['total']
    costo_total = conn.execute('SELECT SUM(costo) as total FROM mantenimientos').fetchone()['total'] or 0
    
    tipos = conn.execute('''
        SELECT tipo, COUNT(*) as cantidad 
        FROM mantenimientos 
        GROUP BY tipo 
        ORDER BY cantidad DESC
    ''').fetchall()
    
    conn.close()
    
    return jsonify({
        'total_vehiculos': total_vehiculos,
        'total_mantenimientos': total_mantenimientos,
        'costo_total': costo_total,
        'mantenimientos_por_tipo': [dict(t) for t in tipos]
    })


@app.route('/api/buscar-codigo-obd', methods=['POST'])
def buscar_codigo_obd():
    """Buscar código OBD-II específico"""
    data = request.get_json()
    codigo = data.get('codigo', '').upper().strip()
    
    if not codigo:
        return jsonify({'error': 'Debe ingresar un código'}), 400
    
    conn = get_db()
    resultado = conn.execute('SELECT * FROM codigos_obd WHERE codigo = ?', (codigo,)).fetchone()
    
    if resultado:
        conn.close()
        return jsonify(dict(resultado))
    
    similares = conn.execute('''
        SELECT * FROM codigos_obd 
        WHERE codigo LIKE ? OR descripcion LIKE ?
        LIMIT 5
    ''', (f'{codigo}%', f'%{codigo}%')).fetchall()
    conn.close()
    
    if similares:
        return jsonify({
            'encontrado': False,
            'mensaje': f'No se encontró el código {codigo}, pero hay similares:',
            'similares': [dict(s) for s in similares]
        })
    
    return jsonify({
        'encontrado': False,
        'mensaje': f'No se encontró el código {codigo} en la base de datos'
    })


@app.route('/api/listar-codigos-obd')
def listar_codigos_obd():
    """Listar todos los códigos OBD-II"""
    conn = get_db()
    tipo = request.args.get('tipo')
    
    if tipo:
        codigos = conn.execute('SELECT * FROM codigos_obd WHERE tipo = ? ORDER BY codigo', (tipo,)).fetchall()
    else:
        codigos = conn.execute('SELECT * FROM codigos_obd ORDER BY codigo').fetchall()
    
    conn.close()
    return jsonify([dict(c) for c in codigos])


if __name__ == '__main__':
    app.run(debug=True, port=5000)
