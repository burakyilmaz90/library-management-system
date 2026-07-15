import pyodbc

def get_connection():
    try:
        conn = pyodbc.connect(
            "DRIVER={SQL Server};"
            "SERVER=LAPTOP-O2BCT1H2;"
            "DATABASE=LIBRARY;"
            "Trusted_Connection=yes;"
        )

        print("Database bağlantısı başarılı!")
        return conn
    except Exception as e:
        print("Database bağlantı hatası:", e)
        return None
