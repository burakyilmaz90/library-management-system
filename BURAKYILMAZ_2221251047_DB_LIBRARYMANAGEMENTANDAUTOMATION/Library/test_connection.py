from database import get_connection

conn = get_connection()
print("Bağlantı tamam!", conn)
