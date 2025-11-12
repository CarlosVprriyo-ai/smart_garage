import sqlite3

DATABASE = 'smart_garage.db'

def init_database():
    """Inicializar la base de datos con las tablas y datos iniciales"""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # Crear tabla de vehículos
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vehiculos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            marca TEXT NOT NULL,
            modelo TEXT NOT NULL,
            anio INTEGER NOT NULL,
            kilometraje INTEGER DEFAULT 0,
            placa TEXT,
            fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Crear tabla de mantenimientos
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS mantenimientos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehiculo_id INTEGER NOT NULL,
            tipo TEXT NOT NULL,
            descripcion TEXT,
            costo REAL DEFAULT 0,
            fecha DATE NOT NULL,
            kilometraje INTEGER,
            proximo_mantenimiento DATE,
            FOREIGN KEY (vehiculo_id) REFERENCES vehiculos (id)
        )
    ''')
    
    # Crear tabla de fallas comunes
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS fallas_comunes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            categoria TEXT NOT NULL,
            sintomas TEXT NOT NULL,
            causa TEXT NOT NULL,
            solucion TEXT NOT NULL,
            urgencia TEXT NOT NULL,
            costo_estimado TEXT
        )
    ''')
    
    # Crear tabla de códigos OBD-II
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS codigos_obd (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT UNIQUE NOT NULL,
            tipo TEXT NOT NULL,
            descripcion TEXT NOT NULL,
            causa_probable TEXT NOT NULL,
            sintomas TEXT NOT NULL,
            solucion TEXT NOT NULL,
            severidad TEXT NOT NULL
        )
    ''')
    
    # Verificar si ya hay datos en fallas_comunes
    cursor.execute('SELECT COUNT(*) FROM fallas_comunes')
    if cursor.fetchone()[0] == 0:
        # Insertar fallas comunes predefinidas
        fallas = [
            # MOTOR
            ('Motor', 'El motor hace ruidos extraños, golpeteo, cascabeleo', 
             'Bajo nivel de aceite, piezas desgastadas, problemas de lubricación',
             'Verificar nivel de aceite, revisar filtros, inspeccionar componentes internos',
             'Media', '$500 - $3,000'),
            
            ('Motor', 'El motor no enciende, no arranca, no prende',
             'Batería descargada, problemas en el sistema de encendido, falta de combustible',
             'Revisar batería, verificar bujías, comprobar bomba de combustible',
             'Alta', '$200 - $1,500'),
            
            ('Motor', 'Pérdida de potencia, falta fuerza, no acelera bien',
             'Filtro de aire sucio, sistema de combustible obstruido, problemas en el sensor MAF',
             'Cambiar filtro de aire, limpiar sistema de inyección, revisar sensores',
             'Media', '$300 - $2,000'),
            
            ('Motor', 'Sobrecalentamiento, temperatura alta, se calienta',
             'Bajo nivel de refrigerante, termostato dañado, radiador obstruido',
             'Revisar nivel de anticongelante, verificar termostato, limpiar radiador',
             'Alta', '$400 - $2,500'),
            
            ('Motor', 'Humo blanco del escape',
             'Refrigerante entrando a la cámara de combustión, junta de culata dañada',
             'Revisar junta de culata, verificar bloque del motor',
             'Alta', '$1,000 - $3,500'),
            
            ('Motor', 'Humo azul del escape',
             'Consumo de aceite, anillos de pistón desgastados, sellos de válvulas',
             'Revisar nivel de aceite, inspeccionar anillos y sellos',
             'Media', '$800 - $3,000'),
            
            # FRENOS
            ('Frenos', 'Chirrido al frenar, ruido agudo',
             'Pastillas de freno desgastadas, disco rayado',
             'Cambiar pastillas de freno, rectificar o cambiar discos',
             'Alta', '$300 - $1,200'),
            
            ('Frenos', 'Pedal de freno blando, esponjoso',
             'Aire en el sistema de frenos, fuga de líquido de frenos',
             'Purgar sistema de frenos, revisar fugas, cambiar líquido',
             'Alta', '$200 - $800'),
            
            ('Frenos', 'Vibración al frenar',
             'Discos de freno deformados o desbalanceados',
             'Rectificar o cambiar discos de freno',
             'Media', '$400 - $1,000'),
            
            ('Frenos', 'El pedal de freno se hunde hasta el fondo',
             'Falla en el cilindro maestro, pastillas muy desgastadas',
             'Revisar cilindro maestro, cambiar pastillas y discos',
             'Alta', '$500 - $1,500'),
            
            # TRANSMISIÓN
            ('Transmisión', 'Cambios bruscos, golpeteo al cambiar',
             'Nivel bajo de aceite de transmisión, embrague desgastado',
             'Revisar nivel de aceite ATF, inspeccionar embrague',
             'Media', '$500 - $2,500'),
            
            ('Transmisión', 'No entra ninguna velocidad',
             'Embrague dañado, problemas en la caja de cambios',
             'Revisar sistema de embrague, inspeccionar caja de cambios',
             'Alta', '$1,000 - $4,000'),
            
            ('Transmisión', 'Patina el embrague, se resbala',
             'Embrague desgastado, problemas en el volante de inercia',
             'Cambiar kit de embrague completo',
             'Alta', '$800 - $2,500'),
            
            # SUSPENSIÓN
            ('Suspensión', 'Ruidos al pasar topes, crujidos',
             'Amortiguadores desgastados, bujes rotos',
             'Cambiar amortiguadores, revisar y cambiar bujes',
             'Media', '$600 - $2,000'),
            
            ('Suspensión', 'El auto se va de lado, jala hacia un lado',
             'Desalineación, presión desigual en llantas, suspensión dañada',
             'Realizar alineación y balanceo, revisar presión de llantas',
             'Media', '$200 - $800'),
            
            # SISTEMA ELÉCTRICO
            ('Eléctrico', 'Batería se descarga rápido',
             'Batería vieja, alternador no carga, fuga de corriente',
             'Revisar alternador, verificar consumos parásitos, cambiar batería',
             'Media', '$300 - $1,200'),
            
            ('Eléctrico', 'Luces tenues, parpadean',
             'Batería baja, alternador defectuoso, conexiones flojas',
             'Revisar alternador, limpiar terminales, verificar conexiones',
             'Baja', '$200 - $1,000'),
            
            ('Eléctrico', 'Check engine encendido',
             'Múltiples causas posibles, sensor defectuoso',
             'Escanear códigos de error con escáner OBD-II, revisar sensores',
             'Variable', '$100 - $2,000'),
            
            # LLANTAS
            ('Llantas', 'Desgaste irregular de llantas',
             'Desalineación, presión incorrecta, suspensión dañada',
             'Realizar alineación, balanceo, verificar presión',
             'Media', '$200 - $600'),
            
            ('Llantas', 'Vibración a alta velocidad',
             'Llantas desbalanceadas, deformación en rin',
             'Realizar balanceo de llantas, revisar rines',
             'Media', '$150 - $500'),
            
            # AIRE ACONDICIONADO
            ('Aire Acondicionado', 'No enfría, no sale aire frío',
             'Falta de gas refrigerante, compresor dañado, fuga',
             'Recargar gas refrigerante, buscar y reparar fugas',
             'Baja', '$400 - $1,500'),
            
            ('Aire Acondicionado', 'Olor desagradable al encender el AC',
             'Filtro de cabina sucio, hongos en el evaporador',
             'Cambiar filtro de cabina, sanitizar el sistema',
             'Baja', '$100 - $400'),
        ]
        
        cursor.executemany('''
            INSERT INTO fallas_comunes (categoria, sintomas, causa, solucion, urgencia, costo_estimado)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', fallas)
    
    # Verificar si ya hay códigos OBD en la tabla
    cursor.execute('SELECT COUNT(*) FROM codigos_obd')
    if cursor.fetchone()[0] == 0:
        # Insertar códigos OBD-II comunes
        codigos_obd = [
            # CÓDIGOS P0XXX - Sistema de control de emisiones (Powertrain)
            ('P0100', 'Powertrain', 'Circuito del sensor de flujo de aire (MAF) - mal funcionamiento',
             'Sensor MAF sucio, dañado o con cables sueltos',
             'Pérdida de potencia, consumo excesivo de combustible, motor en marcha irregular',
             'Limpiar o reemplazar sensor MAF, revisar cables y conexiones',
             'Media'),
            
            ('P0101', 'Powertrain', 'Sensor de flujo de aire (MAF) - rango/rendimiento',
             'Sensor MAF sucio, entrada de aire no medida, fuga de vacío',
             'Ralentí irregular, pérdida de potencia, alto consumo de combustible',
             'Limpiar sensor MAF, revisar mangueras de vacío, verificar filtro de aire',
             'Media'),
            
            ('P0171', 'Powertrain', 'Sistema demasiado pobre (Banco 1)',
             'Fuga de vacío, sensor MAF defectuoso, presión de combustible baja, inyectores sucios',
             'Motor se ahoga, ralentí irregular, falta de potencia',
             'Revisar fugas de vacío, verificar presión de combustible, limpiar inyectores',
             'Alta'),
            
            ('P0172', 'Powertrain', 'Sistema demasiado rico (Banco 1)',
             'Sensor de oxígeno defectuoso, inyectores con fugas, presión de combustible alta',
             'Olor a gasolina, humo negro del escape, bujías carbonizadas',
             'Revisar sensor de oxígeno, verificar inyectores, comprobar presión de combustible',
             'Alta'),
            
            ('P0300', 'Powertrain', 'Fallas de encendido aleatorias detectadas',
             'Bujías desgastadas, bobinas defectuosas, inyectores sucios, compresión baja',
             'Motor tiembla, pérdida de potencia, luz Check Engine parpadeando',
             'Reemplazar bujías y cables, revisar bobinas, verificar compresión',
             'Alta'),
            
            ('P0301', 'Powertrain', 'Falla de encendido detectada - Cilindro 1',
             'Bujía defectuosa, bobina de encendido mala, inyector obstruido, válvula pegada',
             'Vibración del motor, pérdida de potencia, ralentí irregular',
             'Reemplazar bujía del cilindro 1, revisar bobina, verificar inyector',
             'Alta'),
            
            ('P0302', 'Powertrain', 'Falla de encendido detectada - Cilindro 2',
             'Bujía defectuosa, bobina de encendido mala, inyector obstruido',
             'Vibración del motor, pérdida de potencia',
             'Reemplazar bujía del cilindro 2, revisar bobina',
             'Alta'),
            
            ('P0420', 'Powertrain', 'Eficiencia del catalizador por debajo del umbral (Banco 1)',
             'Catalizador deteriorado, sensor de oxígeno defectuoso, fuga de escape',
             'Pérdida leve de potencia, aumento en emisiones',
             'Reemplazar catalizador, verificar sensores de oxígeno',
             'Media'),
            
            ('P0440', 'Powertrain', 'Sistema de control de emisiones evaporativas - mal funcionamiento',
             'Tapa de gasolina floja o dañada, fuga en sistema EVAP, válvula purgadora defectuosa',
             'Olor a gasolina, luz Check Engine encendida',
             'Apretar o reemplazar tapa de gasolina, revisar mangueras EVAP',
             'Baja'),
            
            ('P0442', 'Powertrain', 'Sistema EVAP - fuga pequeña detectada',
             'Tapa de gasolina floja, mangueras agrietadas, válvula purgadora con fuga',
             'Olor leve a gasolina',
             'Revisar tapa de combustible, inspeccionar mangueras EVAP',
             'Baja'),
            
            ('P0455', 'Powertrain', 'Sistema EVAP - fuga grande detectada',
             'Tapa de gasolina faltante o muy floja, manguera EVAP desconectada',
             'Olor fuerte a gasolina',
             'Instalar tapa de gasolina, reconectar mangueras',
             'Media'),
            
            ('P0500', 'Powertrain', 'Sensor de velocidad del vehículo - mal funcionamiento',
             'Sensor VSS defectuoso, cables dañados, problema en transmisión',
             'Velocímetro no funciona, cambios de transmisión erráticos',
             'Reemplazar sensor de velocidad, revisar conexiones',
             'Media'),
            
            ('P0562', 'Powertrain', 'Voltaje del sistema bajo',
             'Batería descargada, alternador defectuoso, cables flojos',
             'Luces tenues, arranque difícil',
             'Revisar batería y alternador, limpiar terminales',
             'Alta'),
            
            ('P0601', 'Powertrain', 'Error de memoria de la PCM/ECM',
             'Computadora del motor defectuosa, problema de software',
             'Múltiples códigos de error, funcionamiento errático',
             'Reprogramar o reemplazar ECM',
             'Alta'),
            
            ('P0700', 'Powertrain', 'Sistema de control de transmisión - mal funcionamiento',
             'Problema interno de transmisión, sensor defectuoso, bajo nivel de fluido',
             'Cambios bruscos, transmisión no cambia correctamente',
             'Escanear códigos de transmisión, revisar nivel de fluido ATF',
             'Alta'),
            
            ('P0715', 'Powertrain', 'Sensor de velocidad de entrada de transmisión',
             'Sensor defectuoso, cableado dañado, bajo nivel de fluido ATF',
             'Cambios erráticos, velocímetro inestable',
             'Reemplazar sensor, verificar fluido de transmisión',
             'Media'),
            
            # CÓDIGOS B - Body (Carrocería)
            ('B0001', 'Body', 'Circuito del airbag del conductor',
             'Airbag defectuoso, cableado dañado, conector flojo',
             'Luz de airbag encendida',
             'Revisar conexiones del airbag, diagnosticar sistema SRS',
             'Alta'),
            
            ('B1318', 'Body', 'Batería baja',
             'Batería descargada o en mal estado',
             'Dificultad para arrancar',
             'Reemplazar batería',
             'Media'),
            
            # CÓDIGOS C - Chassis (Chasis)
            ('C1201', 'Chassis', 'Problema en el módulo de control del motor',
             'Comunicación perdida con ECM',
             'Funcionamiento errático del vehículo',
             'Revisar comunicación CAN, verificar ECM',
             'Alta'),
            
            ('C0035', 'Chassis', 'Sensor de velocidad de rueda izquierda delantera',
             'Sensor ABS defectuoso, cable dañado',
             'Luz ABS encendida, ABS no funciona',
             'Reemplazar sensor de velocidad de rueda',
             'Media'),
            
            # CÓDIGOS U - Network (Red de comunicación)
            ('U0100', 'Network', 'Comunicación perdida con ECM/PCM',
             'Problema de cableado, ECM defectuoso, bus CAN dañado',
             'Múltiples sistemas no funcionan, motor no arranca',
             'Revisar conexiones del bus CAN, verificar ECM',
             'Alta'),
            
            ('U0101', 'Network', 'Comunicación perdida con TCM',
             'Módulo de transmisión sin comunicación',
             'Problemas de transmisión, no cambia',
             'Revisar módulo TCM, verificar conexiones',
             'Alta'),
            
            ('U0140', 'Network', 'Comunicación perdida con BCM',
             'Módulo de carrocería sin comunicación',
             'Problemas eléctricos múltiples',
             'Revisar módulo BCM, verificar bus CAN',
             'Media'),
            
            # MÁS CÓDIGOS P - MOTOR Y TRANSMISIÓN
            ('P0010', 'Powertrain', 'Solenoide de control de tiempo de válvula (Banco 1)',
             'Solenoide VVT defectuoso, bajo nivel de aceite, filtro de aceite obstruido',
             'Ralentí irregular, pérdida de potencia, consumo excesivo',
             'Cambiar aceite, reemplazar solenoide VVT, verificar cableado',
             'Media'),
            
            ('P0011', 'Powertrain', 'Posición del árbol de levas avanzada (Banco 1)',
             'Falla en actuador VVT, bajo nivel de aceite, sensor de posición defectuoso',
             'Arranque difícil, ralentí inestable, check engine',
             'Verificar nivel de aceite, revisar actuador VVT',
             'Media'),
            
            ('P0016', 'Powertrain', 'Correlación cigüeñal/árbol de levas (Banco 1)',
             'Cadena de distribución estirada, sensor de posición defectuoso',
             'Ruido metálico del motor, pérdida de potencia',
             'Revisar cadena de distribución, verificar sensores CKP/CMP',
             'Alta'),
            
            ('P0030', 'Powertrain', 'Circuito calentador sensor O2 (Banco 1, Sensor 1)',
             'Sensor de oxígeno defectuoso, fusible quemado, cableado roto',
             'Mayor consumo de combustible, ralentí irregular',
             'Reemplazar sensor de oxígeno, verificar fusibles',
             'Media'),
            
            ('P0106', 'Powertrain', 'Sensor MAP - rango/rendimiento',
             'Sensor MAP defectuoso, fuga de vacío, mangueras dañadas',
             'Aceleración pobre, ralentí alto, pérdida de potencia',
             'Reemplazar sensor MAP, revisar mangueras de vacío',
             'Media'),
            
            ('P0115', 'Powertrain', 'Circuito sensor de temperatura del refrigerante',
             'Sensor ECT defectuoso, termostato pegado, bajo nivel de refrigerante',
             'Ventilador siempre encendido, mezcla aire/combustible incorrecta',
             'Reemplazar sensor ECT, verificar termostato',
             'Media'),
            
            ('P0120', 'Powertrain', 'Circuito sensor posición acelerador (TPS)',
             'Sensor TPS defectuoso, cableado dañado, cuerpo acelerador sucio',
             'Aceleración errática, ralentí inestable, motor se ahoga',
             'Reemplazar TPS, limpiar cuerpo de aceleración',
             'Media'),
            
            ('P0128', 'Powertrain', 'Temperatura refrigerante por debajo del umbral',
             'Termostato pegado abierto, sensor ECT defectuoso',
             'Calefacción insuficiente, mayor consumo de combustible',
             'Reemplazar termostato, verificar sensor ECT',
             'Baja'),
            
            ('P0130', 'Powertrain', 'Circuito sensor O2 (Banco 1, Sensor 1)',
             'Sensor de oxígeno defectuoso, cables dañados, fuga de escape',
             'Mayor consumo de combustible, falla en prueba de emisiones',
             'Reemplazar sensor de oxígeno, revisar fugas de escape',
             'Media'),
            
            ('P0133', 'Powertrain', 'Respuesta lenta sensor O2 (Banco 1, Sensor 1)',
             'Sensor de oxígeno envejecido, fuga de escape, catalizador deteriorado',
             'Mayor consumo de combustible, ralentí irregular',
             'Reemplazar sensor de oxígeno',
             'Media'),
            
            ('P0135', 'Powertrain', 'Circuito calentador sensor O2 (Banco 1, Sensor 1)',
             'Calentador del sensor O2 defectuoso, fusible quemado',
             'Mayor tiempo de calentamiento del motor',
             'Reemplazar sensor de oxígeno, verificar fusibles',
             'Media'),
            
            ('P0141', 'Powertrain', 'Circuito calentador sensor O2 (Banco 1, Sensor 2)',
             'Calentador del sensor O2 post-catalizador defectuoso',
             'Mayor consumo de combustible',
             'Reemplazar sensor de oxígeno posterior',
             'Baja'),
            
            ('P0174', 'Powertrain', 'Sistema demasiado pobre (Banco 2)',
             'Fuga de vacío, sensor MAF sucio, inyectores obstruidos',
             'Ralentí irregular, falta de potencia, motor se ahoga',
             'Revisar fugas de vacío, limpiar MAF, verificar inyectores',
             'Alta'),
            
            ('P0175', 'Powertrain', 'Sistema demasiado rico (Banco 2)',
             'Sensor O2 defectuoso, inyectores con fugas, presión de combustible alta',
             'Humo negro, olor a gasolina, bujías carbonizadas',
             'Revisar sensores O2, verificar inyectores',
             'Alta'),
            
            ('P0191', 'Powertrain', 'Sensor de presión de combustible - rango/rendimiento',
             'Sensor de presión defectuoso, bomba de combustible débil, filtro obstruido',
             'Arranque difícil, pérdida de potencia, motor se apaga',
             'Reemplazar sensor de presión, verificar bomba de combustible',
             'Alta'),
            
            ('P0193', 'Powertrain', 'Sensor de presión de combustible - señal alta',
             'Sensor defectuoso, regulador de presión pegado',
             'Pérdida de potencia, ralentí irregular',
             'Reemplazar sensor de presión de combustible',
             'Media'),
            
            ('P0200', 'Powertrain', 'Circuito inyector - mal funcionamiento',
             'Inyector defectuoso, cableado dañado, ECM defectuoso',
             'Motor no arranca, pérdida de potencia, ralentí irregular',
             'Verificar inyectores, revisar cableado, diagnosticar ECM',
             'Alta'),
            
            ('P0217', 'Powertrain', 'Sobrecalentamiento del motor',
             'Bajo nivel de refrigerante, termostato pegado, ventilador no funciona',
             'Temperatura alta, pérdida de potencia',
             'Verificar nivel de refrigerante, revisar ventilador',
             'Alta'),
            
            ('P0230', 'Powertrain', 'Circuito primario bomba de combustible',
             'Bomba de combustible defectuosa, relé dañado, fusible quemado',
             'Motor no arranca, motor se apaga mientras conduce',
             'Reemplazar bomba de combustible, verificar relé y fusibles',
             'Alta'),
            
            ('P0303', 'Powertrain', 'Falla de encendido detectada - Cilindro 3',
             'Bujía defectuosa, bobina mala, inyector obstruido',
             'Vibración del motor, pérdida de potencia',
             'Reemplazar bujía del cilindro 3, revisar bobina',
             'Alta'),
            
            ('P0304', 'Powertrain', 'Falla de encendido detectada - Cilindro 4',
             'Bujía defectuosa, bobina mala, compresión baja',
             'Vibración del motor, ralentí irregular',
             'Reemplazar bujía del cilindro 4, verificar compresión',
             'Alta'),
            
            ('P0305', 'Powertrain', 'Falla de encendido detectada - Cilindro 5',
             'Bujía desgastada, bobina defectuosa, cable de bujía dañado',
             'Motor tiembla, pérdida de potencia',
             'Reemplazar bujía y cables del cilindro 5',
             'Alta'),
            
            ('P0306', 'Powertrain', 'Falla de encendido detectada - Cilindro 6',
             'Bujía defectuosa, bobina mala, inyector con fuga',
             'Vibración excesiva, check engine parpadeando',
             'Reemplazar bujía del cilindro 6, revisar inyector',
             'Alta'),
            
            ('P0325', 'Powertrain', 'Circuito sensor detonación (Banco 1)',
             'Sensor de detonación defectuoso, cableado dañado',
             'Cascabeleo del motor, pérdida de potencia',
             'Reemplazar sensor de detonación',
             'Media'),
            
            ('P0335', 'Powertrain', 'Circuito sensor posición cigüeñal',
             'Sensor CKP defectuoso, reluctor dañado, cableado roto',
             'Motor no arranca, se apaga mientras conduce',
             'Reemplazar sensor de posición del cigüeñal',
             'Alta'),
            
            ('P0340', 'Powertrain', 'Circuito sensor posición árbol de levas',
             'Sensor CMP defectuoso, cableado dañado, cadena de distribución estirada',
             'Arranque difícil, pérdida de potencia, motor se apaga',
             'Reemplazar sensor CMP, verificar distribución',
             'Alta'),
            
            ('P0401', 'Powertrain', 'Flujo insuficiente EGR',
             'Válvula EGR obstruida, pasajes bloqueados con carbón',
             'Cascabeleo del motor, mayor consumo',
             'Limpiar o reemplazar válvula EGR',
             'Media'),
            
            ('P0402', 'Powertrain', 'Flujo excesivo EGR',
             'Válvula EGR pegada abierta, fuga de vacío',
             'Ralentí irregular, pérdida de potencia',
             'Reemplazar válvula EGR, revisar mangueras',
             'Media'),
            
            ('P0410', 'Powertrain', 'Sistema de aire secundario - mal funcionamiento',
             'Bomba de aire defectuosa, válvula check pegada, mangueras rotas',
             'Falla en prueba de emisiones',
             'Reemplazar bomba de aire secundario',
             'Baja'),
            
            ('P0430', 'Powertrain', 'Eficiencia catalizador bajo umbral (Banco 2)',
             'Catalizador deteriorado, sensor O2 defectuoso',
             'Pérdida leve de potencia, falla emisiones',
             'Reemplazar catalizador del banco 2',
             'Media'),
            
            ('P0443', 'Powertrain', 'Circuito válvula purgadora EVAP',
             'Válvula purgadora defectuosa, cableado dañado',
             'Olor a gasolina, ralentí irregular',
             'Reemplazar válvula purgadora',
             'Baja'),
            
            ('P0446', 'Powertrain', 'Circuito válvula ventilación EVAP',
             'Válvula de ventilación obstruida o defectuosa',
             'Presión en tanque de combustible',
             'Reemplazar válvula de ventilación EVAP',
             'Baja'),
            
            ('P0451', 'Powertrain', 'Sensor presión EVAP - rango/rendimiento',
             'Sensor de presión EVAP defectuoso, mangueras bloqueadas',
             'Check engine encendido',
             'Reemplazar sensor de presión EVAP',
             'Baja'),
            
            ('P0456', 'Powertrain', 'Sistema EVAP - fuga muy pequeña',
             'Tapa de gasolina ligeramente floja, micro fuga en manguera',
             'Olor leve a gasolina (ocasional)',
             'Apretar tapa de gasolina, inspeccionar mangueras',
             'Baja'),
            
            ('P0461', 'Powertrain', 'Sensor nivel combustible - rango/rendimiento',
             'Sensor de nivel defectuoso, flotador pegado',
             'Indicador de combustible errático',
             'Reemplazar sensor de nivel de combustible',
             'Baja'),
            
            ('P0505', 'Powertrain', 'Control IAC - mal funcionamiento',
             'Válvula IAC sucia, cuerpo acelerador sucio, fuga de vacío',
             'Ralentí alto o bajo, motor se apaga al detenerse',
             'Limpiar válvula IAC y cuerpo de aceleración',
             'Media'),
            
            ('P0506', 'Powertrain', 'Ralentí más bajo que lo esperado',
             'Válvula IAC defectuosa, fuga de vacío, cuerpo aceleración sucio',
             'Motor se apaga al detenerse, ralentí irregular',
             'Limpiar cuerpo de aceleración, revisar IAC',
             'Media'),
            
            ('P0507', 'Powertrain', 'Ralentí más alto que lo esperado',
             'Válvula IAC pegada, fuga de vacío, cuerpo aceleración sucio',
             'Ralentí alto (1200+ RPM), mayor consumo',
             'Limpiar válvula IAC, buscar fugas de vacío',
             'Media'),
            
            ('P0520', 'Powertrain', 'Sensor presión aceite - mal funcionamiento',
             'Sensor de presión de aceite defectuoso, bajo nivel de aceite',
             'Luz de aceite encendida, presión real desconocida',
             'Verificar nivel de aceite, reemplazar sensor',
             'Alta'),
            
            ('P0522', 'Powertrain', 'Sensor presión aceite - voltaje bajo',
             'Bajo nivel de aceite, bomba de aceite defectuosa, sensor dañado',
             'Luz de aceite encendida',
             'Verificar nivel de aceite, revisar bomba',
             'Alta'),
            
            ('P0560', 'Powertrain', 'Voltaje sistema - mal funcionamiento',
             'Batería descargada, alternador defectuoso, cables corroídos',
             'Luces tenues, accesorios no funcionan',
             'Revisar batería y alternador, limpiar terminales',
             'Media'),
            
            ('P0603', 'Powertrain', 'Error KAM (memoria) de la PCM',
             'Batería desconectada, PCM defectuosa',
             'Luz check engine, pérdida de configuraciones',
             'Reprogramar PCM o reemplazar',
             'Media'),
            
            ('P0606', 'Powertrain', 'Error procesador PCM',
             'Computadora del motor defectuosa',
             'Múltiples códigos, comportamiento errático',
             'Reemplazar o reprogramar PCM',
             'Alta'),
            
            ('P0741', 'Powertrain', 'Embrague convertidor torque - rendimiento',
             'Convertidor de torque defectuoso, bajo nivel ATF, válvula solenoide mala',
             'Transmisión patina, sobrecalentamiento, cambios bruscos',
             'Verificar nivel ATF, reemplazar solenoide o convertidor',
             'Alta'),
            
            ('P0743', 'Powertrain', 'Circuito embrague convertidor torque',
             'Solenoide del convertidor defectuoso, cableado dañado',
             'Transmisión no bloquea, mayor consumo',
             'Reemplazar solenoide del convertidor',
             'Media'),
            
            ('P0750', 'Powertrain', 'Solenoide cambio A - mal funcionamiento',
             'Solenoide de transmisión defectuoso, bajo nivel ATF',
             'No cambia a ciertas velocidades, transmisión en modo seguro',
             'Reemplazar solenoide, verificar nivel ATF',
             'Alta'),
            
            # CÓDIGOS B - CARROCERÍA Y SISTEMAS DEL VEHÍCULO
            ('B0002', 'Body', 'Circuito airbag pasajero',
             'Airbag del pasajero defectuoso, conector suelto',
             'Luz de airbag encendida',
             'Diagnosticar sistema SRS, revisar conexiones',
             'Alta'),
            
            ('B0100', 'Body', 'Resistencia airbag conductor fuera de rango',
             'Inflador de airbag deteriorado, cableado dañado',
             'Luz SRS encendida',
             'Reemplazar airbag del conductor',
             'Alta'),
            
            ('B1000', 'Body', 'Circuito bloqueo puerta conductor',
             'Actuador de puerta defectuoso, cableado roto',
             'Puerta no se bloquea/desbloquea',
             'Reemplazar actuador de puerta',
             'Baja'),
            
            ('B1200', 'Body', 'Sensor de lluvia - mal funcionamiento',
             'Sensor de lluvia defectuoso o sucio',
             'Limpiadores automáticos no funcionan',
             'Limpiar o reemplazar sensor de lluvia',
             'Baja'),
            
            ('B1317', 'Body', 'Voltaje batería bajo',
             'Batería descargada, alternador no carga correctamente',
             'Arranque difícil, luces débiles',
             'Cargar o reemplazar batería, revisar alternador',
             'Media'),
            
            ('B1342', 'Body', 'Módulo ECU defectuoso',
             'Computadora de carrocería dañada',
             'Múltiples funciones eléctricas no operan',
             'Reprogramar o reemplazar BCM',
             'Alta'),
            
            ('B1600', 'Body', 'Falla en módulo instrumentos',
             'Cluster de instrumentos defectuoso',
             'Velocímetro, tacómetro no funcionan',
             'Reemplazar cluster de instrumentos',
             'Media'),
            
            ('B2141', 'Body', 'Interruptor ignición atascado',
             'Switch de encendido defectuoso',
             'Dificultad para encender/apagar',
             'Reemplazar switch de ignición',
             'Media'),
            
            # CÓDIGOS C - CHASIS (ABS, SUSPENSIÓN, DIRECCIÓN)
            ('C0040', 'Chassis', 'Sensor velocidad rueda derecha delantera',
             'Sensor ABS dañado, cable roto, reluctor sucio',
             'Luz ABS encendida, ABS no funciona',
             'Limpiar o reemplazar sensor ABS',
             'Media'),
            
            ('C0045', 'Chassis', 'Sensor velocidad rueda izquierda trasera',
             'Sensor ABS defectuoso, conexión floja',
             'Sistema ABS deshabilitado',
             'Reemplazar sensor de velocidad',
             'Media'),
            
            ('C0050', 'Chassis', 'Sensor velocidad rueda derecha trasera',
             'Sensor ABS dañado, cable cortado',
             'Luz ABS encendida',
             'Reemplazar sensor de velocidad trasera',
             'Media'),
            
            ('C0110', 'Chassis', 'Bomba ABS - mal funcionamiento',
             'Motor de bomba ABS defectuoso, relé dañado',
             'Pedal de freno duro, ABS no funciona',
             'Reemplazar bomba ABS',
             'Alta'),
            
            ('C0121', 'Chassis', 'Válvula solenoide ABS (rueda delantera izquierda)',
             'Válvula solenoide pegada, cableado dañado',
             'ABS funciona incorrectamente',
             'Reemplazar válvula solenoide',
             'Media'),
            
            ('C1095', 'Chassis', 'Bomba hidráulica ABS defectuosa',
             'Bomba hidráulica no funciona correctamente',
             'Pedal pulsante anormal, ABS errático',
             'Reemplazar módulo ABS',
             'Alta'),
            
            ('C1200', 'Chassis', 'Sensor ángulo dirección - mal funcionamiento',
             'Sensor de ángulo defectuoso, desalineado',
             'Control de estabilidad no funciona',
             'Calibrar o reemplazar sensor de ángulo',
             'Media'),
            
            ('C1233', 'Chassis', 'Sensor velocidad rueda - señal errática',
             'Reluctor dañado, bearing de rueda desgastado',
             'ABS activándose aleatoriamente',
             'Reemplazar bearing de rueda',
             'Alta'),
            
            ('C1288', 'Chassis', 'Módulo ABS desconectado temporalmente',
             'Conexión intermitente, problema eléctrico',
             'Luz ABS enciende y apaga',
             'Revisar conexiones eléctricas',
             'Media'),
            
            # CÓDIGOS U - RED DE COMUNICACIÓN
            ('U0001', 'Network', 'Bus CAN alto - circuito abierto',
             'Cable CAN cortado, módulo sin alimentación',
             'Múltiples sistemas no funcionan',
             'Revisar integridad del bus CAN',
             'Alta'),
            
            ('U0073', 'Network', 'Bus CAN deshabilitado',
             'Falla en red de comunicación, módulo defectuoso',
             'Varios sistemas eléctricos inoperables',
             'Diagnosticar comunicación CAN',
             'Alta'),
            
            ('U0102', 'Network', 'Comunicación perdida con módulo transmisión (TCM)',
             'TCM sin alimentación, bus CAN dañado',
             'Transmisión en modo seguro',
             'Verificar TCM, revisar bus CAN',
             'Alta'),
            
            ('U0121', 'Network', 'Comunicación perdida con módulo ABS',
             'Módulo ABS sin comunicación',
             'ABS y ESP no funcionan',
             'Revisar módulo ABS, verificar conexiones',
             'Alta'),
            
            ('U0155', 'Network', 'Comunicación perdida con módulo instrumentos',
             'Cluster sin comunicación en bus CAN',
             'Indicadores no funcionan',
             'Revisar conexiones del cluster',
             'Media'),
            
            ('U0164', 'Network', 'Comunicación perdida con módulo HVAC',
             'Módulo clima sin comunicación',
             'Controles de clima no responden',
             'Diagnosticar módulo HVAC',
             'Baja'),
            
            ('U1000', 'Network', 'Código CAN de fabricante',
             'Código específico del fabricante del vehículo',
             'Variable según fabricante',
             'Consultar manual de servicio del fabricante',
             'Media'),
        ]
        
        cursor.executemany('''
            INSERT INTO codigos_obd (codigo, tipo, descripcion, causa_probable, sintomas, solucion, severidad)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', codigos_obd)
    
    conn.commit()
    conn.close()
    print("✅ Base de datos inicializada correctamente")
    print("✅ Tablas creadas: vehiculos, mantenimientos, fallas_comunes, codigos_obd")
    print(f"✅ {len(fallas)} fallas comunes agregadas")
    print(f"✅ {len(codigos_obd)} códigos OBD-II agregados")

if __name__ == '__main__':
    init_database()