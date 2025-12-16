import mysql.connector
from mysql.connector import Error

def setup_database():
    try:
        # Connect to MySQL server (without specifying database)
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='Sakshi1312@'
        )
        cursor = conn.cursor()
        
        # Create database
        cursor.execute("CREATE DATABASE IF NOT EXISTS sustainable_shop")
        print("✅ Database 'sustainable_shop' created successfully!")
        
        cursor.execute("USE sustainable_shop")
        
        # Execute all table creation queries
        tables_sql = [
            # Users table
            """
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(100) NOT NULL UNIQUE,
                email VARCHAR(255) NOT NULL UNIQUE,
                password_hash VARCHAR(255) NOT NULL,
                first_name VARCHAR(100),
                last_name VARCHAR(100),
                profile_image VARCHAR(255),
                phone VARCHAR(20),
                address TEXT,
                city VARCHAR(100),
                state VARCHAR(100),
                zip_code VARCHAR(20),
                country VARCHAR(100),
                eco_score INT DEFAULT 0,
                total_carbon_saved DECIMAL(10,2) DEFAULT 0.00,
                total_water_saved INT DEFAULT 0,
                membership_type ENUM('basic', 'premium', 'eco_warrior') DEFAULT 'basic',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                last_login TIMESTAMP NULL,
                is_active BOOLEAN DEFAULT TRUE
            )
            """,
            
            # Categories table
            """
            CREATE TABLE IF NOT EXISTS categories (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL UNIQUE,
                description TEXT,
                image_url VARCHAR(255),
                parent_category_id INT NULL,
                sustainability_focus TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (parent_category_id) REFERENCES categories(id) ON DELETE SET NULL
            )
            """,
            
            # Products table (shortened for example - include full version from above)
            """
            CREATE TABLE IF NOT EXISTS products (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                description TEXT NOT NULL,
                short_description VARCHAR(500),
                price DECIMAL(10,2) NOT NULL,
                sustainability_score INT NOT NULL CHECK (sustainability_score >= 0 AND sustainability_score <= 100),
                category_id INT NOT NULL,
                brand VARCHAR(100),
                carbon_footprint_kg DECIMAL(8,2) DEFAULT 0.00,
                water_usage_liters INT DEFAULT 0,
                is_organic BOOLEAN DEFAULT FALSE,
                is_recyclable BOOLEAN DEFAULT FALSE,
                is_biodegradable BOOLEAN DEFAULT FALSE,
                materials TEXT,
                stock_quantity INT DEFAULT 0,
                main_image_url VARCHAR(255),
                view_count INT DEFAULT 0,
                purchase_count INT DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (category_id) REFERENCES categories(id)
            )
            """,
            
            # Include all other tables similarly...
        ]
        
        for i, table_sql in enumerate(tables_sql):
            cursor.execute(table_sql)
            print(f"✅ Table {i+1} created successfully!")
        
        # Insert sample data
        print("📊 Inserting sample data...")
        
        # Insert categories
        categories = [
            ("Personal Care", "Eco-friendly personal care products", "health-beauty"),
            ("Kitchen & Dining", "Sustainable kitchen essentials", "home"),
            ("Clothing", "Organic and sustainable clothing", "fashion"),
            ("Home & Living", "Eco-friendly home products", "home"),
            ("Accessories", "Sustainable accessories", "lifestyle")
        ]
        
        for category in categories:
            cursor.execute(
                "INSERT IGNORE INTO categories (name, description, image_url) VALUES (%s, %s, %s)",
                category
            )
        
        conn.commit()
        print("✅ Sample categories inserted!")
        
        cursor.close()
        conn.close()
        
        print("🎉 Database setup completed successfully!")
        
    except Error as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    setup_database()