"""
Like an Echo Café Management System
A comprehensive café management solution with MySQL backend.
Class XII Computer Science Project
"""

import mysql.connector
from mysql.connector import Error
from tabulate import tabulate
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database Configuration from environment variables
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'like_an_echo_cafe')
}

class CafeManagementSystem:
    """Main class for the Cafe Management System"""
    
    def __init__(self):
        """Initialize database connection"""
        self.conn = None
        self.cursor = None
        self.connect_db()
    
    def connect_db(self):
        """Establish database connection with error handling"""
        try:
            self.conn = mysql.connector.connect(**DB_CONFIG)
            self.cursor = self.conn.cursor(dictionary=True)
            print("✅ Connected to database successfully!")
            return True
        except Error as e:
            print(f"❌ Database connection failed: {e}")
            print("Please check your database credentials in .env file")
            return False
    
    def execute_query(self, query, params=None):
        """Execute query with error handling"""
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            self.conn.commit()
            return True
        except Error as e:
            print(f"❌ Database error: {e}")
            self.conn.rollback()
            return False
    
    def fetch_all(self, query, params=None):
        """Fetch all results with error handling"""
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            return self.cursor.fetchall()
        except Error as e:
            print(f"❌ Error fetching data: {e}")
            return []
    
    def fetch_one(self, query, params=None):
        """Fetch one result with error handling"""
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            return self.cursor.fetchone()
        except Error as e:
            print(f"❌ Error fetching data: {e}")
            return None

    # ============= MENU MANAGEMENT =============
    def show_menu(self):
        """Display all available menu items"""
        results = self.fetch_all("SELECT * FROM menu WHERE availability = TRUE")
        if not results:
            print("\n📋 No items in menu.")
            return
        
        print("\n" + "="*50)
        print("📋 LIKE AN ECHO CAFÉ - MENU")
        print("="*50)
        
        table_data = [[r['item_id'], r['item_name'], r['category'], f"₹{r['price']:.2f}", "✅" if r['availability'] else "❌"] for r in results]
        print(tabulate(table_data, 
                      headers=["ID", "Name", "Category", "Price", "Available"], 
                      tablefmt="grid"))
    
    def add_menu_item(self):
        """Add a new item to the menu"""
        print("\n➕ ADD NEW MENU ITEM")
        name = input("Enter item name: ").strip()
        if not name:
            print("❌ Item name cannot be empty!")
            return
        
        category = input("Enter category (Coffee/Snack/Dessert/Beverage): ").strip()
        try:
            price = float(input("Enter price: ₹"))
            if price < 0:
                print("❌ Price cannot be negative!")
                return
            
            query = "INSERT INTO menu (item_name, category, price) VALUES (%s, %s, %s)"
            if self.execute_query(query, (name, category, price)):
                print(f"✅ '{name}' added to menu successfully!")
        except ValueError:
            print("❌ Invalid price! Please enter a valid number.")
    
    def update_menu_item(self):
        """Update menu item price"""
        self.show_menu()
        try:
            item_id = int(input("\nEnter item ID to update: "))
            new_price = float(input("Enter new price: ₹"))
            if new_price < 0:
                print("❌ Price cannot be negative!")
                return
            
            query = "UPDATE menu SET price = %s WHERE item_id = %s"
            if self.execute_query(query, (new_price, item_id)):
                print("✅ Menu updated successfully!")
        except ValueError:
            print("❌ Invalid input! Please enter valid numbers.")
    
    def delete_menu_item(self):
        """Delete (soft delete) a menu item"""
        self.show_menu()
        try:
            item_id = int(input("\nEnter item ID to remove from menu: "))
            query = "UPDATE menu SET availability = FALSE WHERE item_id = %s"
            if self.execute_query(query, (item_id,)):
                print("✅ Item removed from menu successfully!")
        except ValueError:
            print("❌ Invalid input!")

    # ============= ORDER MANAGEMENT =============
    def place_order(self):
        """Place a new order"""
        print("\n🛒 PLACE ORDER")
        
        self.show_customers()
        
        try:
            customer_id = int(input("\nEnter customer ID: "))
            customer = self.fetch_one("SELECT name FROM customers WHERE customer_id = %s", (customer_id,))
            if not customer:
                print("❌ Customer not found! Please add customer first.")
                return
            
            print(f"\n👤 Customer: {customer['name']}")
            
            order_type = input("Order type (Dine-In/Takeaway/Online): ").strip()
            if order_type not in ['Dine-In', 'Takeaway', 'Online']:
                print("❌ Invalid order type!")
                return
            
            total = 0
            order_items = []
            
            while True:
                self.show_menu()
                item_id_input = input("\nEnter item ID to order (or 'q' to finish): ").strip()
                if item_id_input.lower() == 'q':
                    break
                
                try:
                    item_id = int(item_id_input)
                    item = self.fetch_one("SELECT price, item_name FROM menu WHERE item_id = %s AND availability = TRUE", (item_id,))
                    if not item:
                        print("❌ Item not found or not available!")
                        continue
                    
                    qty = int(input("Enter quantity: "))
                    if qty <= 0:
                        print("❌ Quantity must be positive!")
                        continue
                    
                    subtotal = item['price'] * qty
                    total += subtotal
                    order_items.append((item_id, item['item_name'], qty, item['price'], subtotal))
                    print(f"✅ Added {qty}x {item['item_name']} - ₹{subtotal:.2f}")
                    
                except ValueError:
                    print("❌ Invalid input! Please enter numbers only.")
            
            if not order_items:
                print("❌ No items in order!")
                return
            
            # Show order summary
            print("\n" + "="*40)
            print("📝 ORDER SUMMARY")
            print("="*40)
            for _, name, qty, price, subtotal in order_items:
                print(f"  {qty}x {name} @ ₹{price:.2f} = ₹{subtotal:.2f}")
            print("-"*40)
            print(f"  TOTAL: ₹{total:.2f}")
            print("="*40)
            
            confirm = input("\nConfirm order? (y/n): ").strip().lower()
            if confirm != 'y':
                print("❌ Order cancelled.")
                return
            
            query = "INSERT INTO orders (customer_id, order_type, total_amount) VALUES (%s, %s, %s)"
            if self.execute_query(query, (customer_id, order_type, total)):
                print(f"✅ Order placed successfully! Total Bill: ₹{total:.2f}")
                
                # Update loyalty points
                points_earned = int(total // 100)
                if points_earned > 0:
                    self.execute_query(
                        "UPDATE customers SET loyalty_points = loyalty_points + %s WHERE customer_id = %s",
                        (points_earned, customer_id)
                    )
                    print(f"⭐ Earned {points_earned} loyalty points!")
            
        except ValueError:
            print("❌ Invalid input! Please enter valid numbers.")
    
    def view_orders(self):
        """View all orders"""
        print("\n📋 VIEW ORDERS")
        print("1. Pending Orders")
        print("2. All Orders")
        print("3. Completed Orders")
        
        choice = input("Enter choice: ").strip()
        
        if choice == '1':
            query = "SELECT * FROM orders WHERE status = 'Pending'"
        elif choice == '2':
            query = "SELECT * FROM orders ORDER BY order_time DESC"
        elif choice == '3':
            query = "SELECT * FROM orders WHERE status = 'Completed'"
        else:
            print("❌ Invalid choice!")
            return
        
        results = self.fetch_all(query)
        if not results:
            print("\n📋 No orders found.")
            return
        
        print("\n" + "="*60)
        print("📋 ORDERS")
        print("="*60)
        
        table_data = [[
            r['order_id'], 
            r['customer_id'], 
            r['order_type'], 
            f"₹{r['total_amount']:.2f}", 
            r['status'],
            r['order_time'].strftime("%Y-%m-%d %H:%M") if r['order_time'] else "N/A"
        ] for r in results]
        
        print(tabulate(table_data, 
                      headers=["ID", "Customer", "Type", "Total", "Status", "Time"], 
                      tablefmt="grid"))
    
    def update_order_status(self):
        """Update order status"""
        self.view_orders()
        try:
            order_id = int(input("\nEnter order ID to update: "))
            print("1. Pending")
            print("2. Completed")
            print("3. Cancelled")
            
            status_choice = input("Select new status (1-3): ").strip()
            status_map = {'1': 'Pending', '2': 'Completed', '3': 'Cancelled'}
            
            if status_choice not in status_map:
                print("❌ Invalid choice!")
                return
            
            new_status = status_map[status_choice]
            query = "UPDATE orders SET status = %s WHERE order_id = %s"
            if self.execute_query(query, (new_status, order_id)):
                print(f"✅ Order #{order_id} status updated to '{new_status}'!")
        except ValueError:
            print("❌ Invalid input!")

    # ============= INVENTORY MANAGEMENT =============
    def show_inventory(self):
        """Display current inventory"""
        results = self.fetch_all("SELECT * FROM inventory")
        if not results:
            print("\n📦 No inventory items found.")
            return
        
        print("\n" + "="*50)
        print("📦 INVENTORY STATUS")
        print("="*50)
        
        table_data = [[
            r['item_id'],
            r['item_name'],
            r['quantity'],
            r['last_updated'].strftime("%Y-%m-%d %H:%M") if r['last_updated'] else "N/A"
        ] for r in results]
        
        print(tabulate(table_data, 
                      headers=["ID", "Name", "Quantity", "Last Updated"], 
                      tablefmt="grid"))
    
    def update_inventory(self):
        """Update inventory quantity"""
        self.show_inventory()
        try:
            item_id = int(input("\nEnter inventory item ID to update: "))
            qty = int(input("Enter quantity to add (use negative to remove): "))
            
            query = "UPDATE inventory SET quantity = quantity + %s WHERE item_id = %s"
            if self.execute_query(query, (qty, item_id)):
                print("✅ Inventory updated successfully!")
        except ValueError:
            print("❌ Invalid input!")
    
    def add_inventory_item(self):
        """Add new inventory item"""
        print("\n➕ ADD INVENTORY ITEM")
        name = input("Enter item name: ").strip()
        if not name:
            print("❌ Item name cannot be empty!")
            return
        
        try:
            qty = int(input("Enter initial quantity: "))
            if qty < 0:
                print("❌ Quantity cannot be negative!")
                return
            
            query = "INSERT INTO inventory (item_name, quantity) VALUES (%s, %s)"
            if self.execute_query(query, (name, qty)):
                print(f"✅ '{name}' added to inventory!")
        except ValueError:
            print("❌ Invalid input!")

    # ============= CUSTOMER MANAGEMENT =============
    def add_customer(self):
        """Add new customer"""
        print("\n➕ ADD NEW CUSTOMER")
        name = input("Enter customer name: ").strip()
        if not name:
            print("❌ Name cannot be empty!")
            return
        
        phone = input("Enter phone number: ").strip()
        email = input("Enter email: ").strip()
        
        query = "INSERT INTO customers (name, phone, email) VALUES (%s, %s, %s)"
        if self.execute_query(query, (name, phone, email)):
            print(f"✅ Customer '{name}' added successfully!")
    
    def show_customers(self):
        """Display all customers"""
        results = self.fetch_all("SELECT * FROM customers")
        if not results:
            print("\n👥 No customers found.")
            return
        
        print("\n" + "="*60)
        print("👥 CUSTOMER LIST")
        print("="*60)
        
        table_data = [[
            r['customer_id'],
            r['name'],
            r['phone'] or "N/A",
            r['email'] or "N/A",
            r['loyalty_points'] or 0,
            (r['feedback'] or "N/A")[:30] + "..." if r['feedback'] and len(str(r['feedback'])) > 30 else r['feedback'] or "N/A"
        ] for r in results]
        
        print(tabulate(table_data, 
                      headers=["ID", "Name", "Phone", "Email", "Loyalty Points", "Feedback"], 
                      tablefmt="grid"))
    
    def add_feedback(self):
        """Add customer feedback"""
        self.show_customers()
        try:
            customer_id = int(input("\nEnter customer ID: "))
            feedback = input("Enter feedback: ").strip()
            if not feedback:
                print("❌ Feedback cannot be empty!")
                return
            
            query = "UPDATE customers SET feedback = %s WHERE customer_id = %s"
            if self.execute_query(query, (feedback, customer_id)):
                print("✅ Feedback added successfully! Thank you for your feedback.")
        except ValueError:
            print("❌ Invalid input!")

    # ============= STAFF MANAGEMENT =============
    def show_staff(self):
        """Display all staff members"""
        results = self.fetch_all("SELECT * FROM staff")
        if not results:
            print("\n👨‍💼 No staff members found.")
            return
        
        print("\n" + "="*60)
        print("👨‍💼 STAFF LIST")
        print("="*60)
        
        table_data = [[
            r['staff_id'],
            r['name'],
            r['role'],
            r['attendance'] or 0,
            f"₹{r['salary']:.2f}" if r['salary'] else "N/A"
        ] for r in results]
        
        print(tabulate(table_data, 
                      headers=["ID", "Name", "Role", "Attendance", "Salary"], 
                      tablefmt="grid"))
    
    def add_staff(self):
        """Add new staff member"""
        print("\n➕ ADD STAFF MEMBER")
        name = input("Enter staff name: ").strip()
        if not name:
            print("❌ Name cannot be empty!")
            return
        
        role = input("Enter role (Barista/Cashier/Manager/Server): ").strip()
        try:
            salary = float(input("Enter salary: ₹"))
            if salary < 0:
                print("❌ Salary cannot be negative!")
                return
            
            query = "INSERT INTO staff (name, role, salary) VALUES (%s, %s, %s)"
            if self.execute_query(query, (name, role, salary)):
                print(f"✅ Staff '{name}' added successfully!")
        except ValueError:
            print("❌ Invalid salary!")
    
    def mark_attendance(self):
        """Mark staff attendance"""
        self.show_staff()
        try:
            staff_id = int(input("\nEnter staff ID to mark attendance: "))
            query = "UPDATE staff SET attendance = attendance + 1 WHERE staff_id = %s"
            if self.execute_query(query, (staff_id,)):
                print("✅ Attendance marked successfully!")
        except ValueError:
            print("❌ Invalid input!")

    # ============= RESERVATION MANAGEMENT =============
    def make_reservation(self):
        """Create a new reservation"""
        print("\n📅 MAKE RESERVATION")
        self.show_customers()
        
        try:
            customer_id = int(input("\nEnter customer ID: "))
            customer = self.fetch_one("SELECT name FROM customers WHERE customer_id = %s", (customer_id,))
            if not customer:
                print("❌ Customer not found!")
                return
            
            table_no = int(input("Enter table number: "))
            if table_no <= 0:
                print("❌ Invalid table number!")
                return
            
            date_str = input("Enter reservation date (YYYY-MM-DD): ").strip()
            time_str = input("Enter reservation time (HH:MM): ").strip()
            
            try:
                reservation_time = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
            except ValueError:
                print("❌ Invalid date/time format!")
                return
            
            # Check if table is already reserved
            existing = self.fetch_one(
                "SELECT * FROM reservations WHERE table_no = %s AND reservation_time = %s AND status = 'Booked'",
                (table_no, reservation_time)
            )
            if existing:
                print("❌ Table already reserved at this time!")
                return
            
            query = "INSERT INTO reservations (customer_id, table_no, reservation_time) VALUES (%s, %s, %s)"
            if self.execute_query(query, (customer_id, table_no, reservation_time)):
                print(f"✅ Reservation booked for {customer['name']} at table {table_no} on {date_str} at {time_str}")
        except ValueError:
            print("❌ Invalid input!")
    
    def show_reservations(self):
        """Display all reservations"""
        results = self.fetch_all("SELECT * FROM reservations ORDER BY reservation_time")
        if not results:
            print("\n📅 No reservations found.")
            return
        
        print("\n" + "="*60)
        print("📅 RESERVATIONS")
        print("="*60)
        
        table_data = [[
            r['reservation_id'],
            r['customer_id'],
            r['table_no'],
            r['reservation_time'].strftime("%Y-%m-%d %H:%M") if r['reservation_time'] else "N/A",
            r['status']
        ] for r in results]
        
        print(tabulate(table_data, 
                      headers=["ID", "Customer", "Table", "Time", "Status"], 
                      tablefmt="grid"))
    
    def update_reservation(self):
        """Update reservation status"""
        self.show_reservations()
        try:
            res_id = int(input("\nEnter reservation ID to update: "))
            print("1. Booked")
            print("2. Completed")
            print("3. Cancelled")
            
            status_choice = input("Select new status (1-3): ").strip()
            status_map = {'1': 'Booked', '2': 'Completed', '3': 'Cancelled'}
            
            if status_choice not in status_map:
                print("❌ Invalid choice!")
                return
            
            new_status = status_map[status_choice]
            query = "UPDATE reservations SET status = %s WHERE reservation_id = %s"
            if self.execute_query(query, (new_status, res_id)):
                print(f"✅ Reservation #{res_id} status updated to '{new_status}'!")
        except ValueError:
            print("❌ Invalid input!")

    # ============= ANALYTICS =============
    def sales_report(self):
        """Generate sales report"""
        print("\n📊 SALES REPORT")
        print("1. Daily Sales")
        print("2. Weekly Sales")
        print("3. Monthly Sales")
        print("4. Total Sales")
        
        choice = input("Select report type (1-4): ").strip()
        
        if choice == '1':
            query = "SELECT DATE(order_time) as date, COUNT(*) as orders, SUM(total_amount) as total FROM orders WHERE status = 'Completed' GROUP BY DATE(order_time) ORDER BY date DESC"
            title = "📊 DAILY SALES REPORT"
        elif choice == '2':
            query = "SELECT YEARWEEK(order_time) as week, MIN(DATE(order_time)) as start_date, COUNT(*) as orders, SUM(total_amount) as total FROM orders WHERE status = 'Completed' GROUP BY YEARWEEK(order_time) ORDER BY week DESC"
            title = "📊 WEEKLY SALES REPORT"
        elif choice == '3':
            query = "SELECT DATE_FORMAT(order_time, '%Y-%m') as month, COUNT(*) as orders, SUM(total_amount) as total FROM orders WHERE status = 'Completed' GROUP BY DATE_FORMAT(order_time, '%Y-%m') ORDER BY month DESC"
            title = "📊 MONTHLY SALES REPORT"
        elif choice == '4':
            query = "SELECT COUNT(*) as orders, SUM(total_amount) as total, AVG(total_amount) as average FROM orders WHERE status = 'Completed'"
            title = "📊 TOTAL SALES SUMMARY"
        else:
            print("❌ Invalid choice!")
            return
        
        results = self.fetch_all(query)
        if not results:
            print("📊 No sales data available.")
            return
        
        print("\n" + "="*60)
        print(title)
        print("="*60)
        
        if choice == '4':
            for r in results:
                print(f"  Total Orders: {r['orders']}")
                print(f"  Total Revenue: ₹{r['total']:.2f}")
                print(f"  Average Order Value: ₹{r['average']:.2f}")
        else:
            table_data = [[list(r.values())[i] for i in range(len(r))] for r in results]
            headers = list(results[0].keys())
            print(tabulate(table_data, headers=headers, tablefmt="grid"))
    
    def popular_items(self):
        """Show popular items"""
        query = """
            SELECT m.item_name, m.category, COUNT(oi.order_item_id) as times_ordered, SUM(oi.quantity) as total_sold
            FROM menu m
            LEFT JOIN order_items oi ON m.item_id = oi.item_id
            GROUP BY m.item_id
            ORDER BY total_sold DESC
            LIMIT 10
        """
        
        results = self.fetch_all(query)
        if not results:
            print("📊 No popularity data available.")
            return
        
        print("\n" + "="*60)
        print("🌟 POPULAR ITEMS")
        print("="*60)
        
        table_data = [[r['item_name'], r['category'], r['times_ordered'] or 0, r['total_sold'] or 0] for r in results]
        print(tabulate(table_data, headers=["Item", "Category", "Times Ordered", "Total Sold"], tablefmt="grid"))

    # ============= MAIN MENU =============
    def main_menu(self):
        """Display main menu and handle user input"""
        if not self.conn or not self.cursor:
            print("❌ Cannot start application. Database connection failed.")
            return
        
        while True:
            print("\n" + "="*50)
            print("☕ LIKE AN ECHO CAFÉ MANAGEMENT SYSTEM")
            print("="*50)
            print("📋 MAIN MENU")
            print("-"*50)
            print("  1. 📋 Show Menu")
            print("  2. ➕ Add Menu Item")
            print("  3. ✏️ Update Menu Item")
            print("  4. 🗑️ Delete Menu Item")
            print("  5. 🛒 Place Order")
            print("  6. 📋 View Orders")
            print("  7. 🔄 Update Order Status")
            print("  8. 📦 Show Inventory")
            print("  9. ➕ Update Inventory")
            print(" 10. 📦 Add Inventory Item")
            print(" 11. 👥 Show Customers")
            print(" 12. ➕ Add Customer")
            print(" 13. 💬 Add Feedback")
            print(" 14. 👨‍💼 Show Staff")
            print(" 15. ➕ Add Staff")
            print(" 16. ✅ Mark Attendance")
            print(" 17. 📅 Make Reservation")
            print(" 18. 📅 Show Reservations")
            print(" 19. 🔄 Update Reservation")
            print(" 20. 📊 Sales Report")
            print(" 21. 🌟 Popular Items")
            print("  0. 🚪 Exit")
            print("-"*50)
            
            choice = input("Enter your choice: ").strip()
            
            menu_actions = {
                '1': self.show_menu,
                '2': self.add_menu_item,
                '3': self.update_menu_item,
                '4': self.delete_menu_item,
                '5': self.place_order,
                '6': self.view_orders,
                '7': self.update_order_status,
                '8': self.show_inventory,
                '9': self.update_inventory,
                '10': self.add_inventory_item,
                '11': self.show_customers,
                '12': self.add_customer,
                '13': self.add_feedback,
                '14': self.show_staff,
                '15': self.add_staff,
                '16': self.mark_attendance,
                '17': self.make_reservation,
                '18': self.show_reservations,
                '19': self.update_reservation,
                '20': self.sales_report,
                '21': self.popular_items,
                '0': None
            }
            
            if choice == '0':
                print("\n👋 Thank you for using Like an Echo Café Management System!")
                print("☕ Have a great day!")
                break
            elif choice in menu_actions:
                menu_actions[choice]()
            else:
                print("❌ Invalid choice! Please try again.")
        
        self.close_connection()
    
    def close_connection(self):
        """Close database connection"""
        try:
            if self.cursor:
                self.cursor.close()
            if self.conn:
                self.conn.close()
            print("✅ Database connection closed.")
        except Exception as e:
            print(f"⚠️ Error closing connection: {e}")


# ============= APPLICATION ENTRY POINT =============
if __name__ == "__main__":
    print("\n☕ LIKE AN ECHO CAFÉ MANAGEMENT SYSTEM")
    print("="*50)
    print("Starting application...")
    
    # Create .env file if it doesn't exist
    if not os.path.exists('.env'):
        with open('.env', 'w') as f:
            f.write("""# Database Configuration
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=KMRS1205@
DB_NAME=like_an_echo_cafe
""")
        print("📝 Created .env file. Please update your database credentials.")
        print("⚠️ Note: The default password is set. Please change it for security!")
    
    app = CafeManagementSystem()
    app.main_menu()
