from Core.Database.Connections.BuildConn import build_conn, close_conn

def health_check():
    conn = build_conn()
    try:
        conn.execute("SELECT 1")
        return {"status": "ok"}
    except Exception as e:
        return {"status": "error", "message": str(e)}
    finally:
        close_conn(conn)