import pandas as pd
import mysql.connector
from mysql.connector import errorcode

def get_mysql_connection(host, user, password, database):
    try:
        connection = mysql.connector.connect(
            host=host,
            user=user,
            password=password,
            database=database
        )
        return connection
    except mysql.connector.Error as err:
        if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            print("Something is wrong with your user name or password")
        elif err.errno == errorcode.ER_BAD_DB_ERROR:
            print("Database does not exist")
        else:
            print(err)
    return None

def read_excel_file(file_path):
    df = pd.read_excel(file_path)
    return df

def create_dynamic_table(cursor, table_name, df):
    columns = df.columns
    column_types = []
    
    for col in columns:
        if pd.api.types.is_integer_dtype(df[col]):
            column_type = "INT"
        elif pd.api.types.is_float_dtype(df[col]):
            column_type = "FLOAT"
        elif pd.api.types.is_bool_dtype(df[col]):
            column_type = "BOOLEAN"
        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            column_type = "DATETIME"
        else:
            column_type = "VARCHAR(255)"
        column_types.append(f"`{col}` {column_type}")
    
    columns_with_types = ", ".join(column_types)
    create_table_query = f"""
    CREATE TABLE IF NOT EXISTS `{table_name}` (
        id INT AUTO_INCREMENT PRIMARY KEY,
        {columns_with_types}
    );
    """
    cursor.execute(create_table_query)

def insert_data_into_table(cursor, table_name, df):
    # Convert datetime columns to string format suitable for MySQL
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            df[col] = df[col].dt.strftime('%Y-%m-%d %H:%M:%S')
    
    placeholders = ", ".join(["%s"] * len(df.columns))
    columns = ", ".join([f"`{col}`" for col in df.columns])
    insert_query = f"INSERT INTO `{table_name}` ({columns}) VALUES ({placeholders})"
    
    for index, row in df.iterrows():
        cursor.execute(insert_query, tuple(row))

def main():
    # MySQL connection details
    host = 'localhost'
    user = 'root'
    password = 'Maazkhan4202'
    database = 'etl'
    table_name = 'ETL_table'
    
    # Excel file path
    file_path = 'C:/Users/Hp/Downloads/Orders-With Nulls.xlsx'
    
    # Establish connection to MySQL
    conn = get_mysql_connection(host, user, password, database)
    if conn is None:
        return
    
    cursor = conn.cursor()

    # Read the Excel file
    df = read_excel_file(file_path)
    
    # Create a dynamic table
    create_dynamic_table(cursor, table_name, df)
    
    # Insert data into the table
    insert_data_into_table(cursor, table_name, df)
    
    # Commit and close the connection
    conn.commit()
    cursor.close()
    conn.close()
    print("ETL process completed successfully!")

if __name__ == "__main__":
    main()
