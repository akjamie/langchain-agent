import psycopg
from app.config.config import get_settings

# Get database connection settings
settings = get_settings()

def check_checkpoint_data():
    try:
        # Connect to PostgreSQL using the same method as in your notebook
        conn = psycopg.connect(settings.PG_DB_URI)
        cur = conn.cursor()
        
        # Check what tables exist
        cur.execute("SELECT tablename FROM pg_tables WHERE schemaname = 'public';")
        tables = cur.fetchall()
        print("Tables in the database:")
        for table in tables:
            print(f"  - {table[0]}")
            
        # Check specifically for checkpoint tables
        cur.execute("SELECT tablename FROM pg_tables WHERE schemaname = 'public' AND tablename LIKE '%checkpoints%';")
        checkpoint_tables = cur.fetchall()
        print("\nCheckpoint tables:")
        for table in checkpoint_tables:
            print(f"  - {table[0]}")
            
        # Also check for any tables with 'checkpoint' in the name
        cur.execute("SELECT tablename FROM pg_tables WHERE schemaname = 'public' AND tablename LIKE '%checkpoint%';")
        checkpoint_tables = cur.fetchall()
        print("\nAll checkpoint-related tables:")
        for table in checkpoint_tables:
            print(f"  - {table[0]}")
            
        # Check for langgraph tables
        cur.execute("SELECT tablename FROM pg_tables WHERE schemaname = 'public';")
        all_tables = cur.fetchall()
        langgraph_tables = [table for table in all_tables if 'langgraph' in table[0].lower()]
        print("\nLanggraph tables:")
        for table in langgraph_tables:
            print(f"  - {table[0]}")
            
        # If there are checkpoint tables, let's see their structure and data
        for table in checkpoint_tables + langgraph_tables:
            table_name = table[0]
            print(f"\n--- Structure of {table_name} ---")
            cur.execute("""
                SELECT column_name, data_type 
                FROM information_schema.columns 
                WHERE table_name = %s AND table_schema = 'public'
                ORDER BY ordinal_position;
            """, (table_name,))
            columns = cur.fetchall()
            for column in columns:
                print(f"  {column[0]}: {column[1]}")
                
            print(f"\n--- Data in {table_name} ---")
            cur.execute(f"SELECT COUNT(*) FROM {table_name};")
            count = cur.fetchone()[0]
            print(f"  Total rows: {count}")
            
            if count > 0:
                # Get column names for display
                column_names = [col[0] for col in columns]
                print(f"  Columns: {', '.join(column_names)}")
                
                # Show first few rows
                cur.execute(f"SELECT * FROM {table_name} LIMIT 3;")
                rows = cur.fetchall()
                for i, row in enumerate(rows):
                    print(f"  Row {i+1}: {row}")
            else:
                print("  (No data)")
                
        cur.close()
        conn.close()
        print("\nDatabase check completed.")
        
    except Exception as e:
        print(f"Error connecting to database: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_checkpoint_data()