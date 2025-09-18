import pymysql

def conectar_bd():
    try:
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='12345678',
            database='escuela',
            port=3307,
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        print("✅ Conexión exitosa a la base de datos")
        return connection
    except Exception as e:
        print(f"❌ Error al conectar con la base de datos: {e}")
        exit()
