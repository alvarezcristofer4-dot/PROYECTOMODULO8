import MySQLdb
from sqlalchemy import create_engine, text

def test_db_connection():
    try:
        connection = MySQLdb.connect(
            host="localhost",
            user="root",
            passwd="root2025",
            db="db_g6"
        )
        cursor = connection.cursor()
        cursor.execute("SELECT 1")
        result = cursor.fetchone()
        
        if result:
            print("✓ Conexión exitosa a la base de datos MySQL")
        
        cursor.close()
        connection.close()
        
    except MySQLdb.Error as e:
        print(f"✗ Error de conexión: {e}")
        
def test_db_connection_sqlalchemy():
    
    try:
        engine = create_engine("mysql://root:root2025@localhost/db_g6")
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            if result.fetchone():
                print("✓ Conexión exitosa con SQLAlchemy")
    except Exception as e:
        print(f"✗ Error de conexión SQLAlchemy: {e}")

if __name__ == "__main__":
    test_db_connection()
    test_db_connection_sqlalchemy()