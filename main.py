import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()


class ExpenseTracker:
    def __init__(self):
        self.conn = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD") or os.getenv("password"),
            database=os.getenv("DB_NAME", "expensive_db"),
        )
        self.cursor = self.conn.cursor()

    def add_expense(self):
        try:
            amount = float(input("Enter the amount: "))
        except ValueError:
            print("Invalid amount.")
            return

        if amount < 0:
            print("Amount cannot be negative.")
            return

        category = input("Enter category: ").strip()
        about = input("Describe about: ").strip()
        query = """
            INSERT INTO expensive (amount, category, about)
            VALUES (%s, %s, %s)
        """
        self.cursor.execute(query, (amount, category, about))
        self.conn.commit()
        print("Expense added successfully.")

    def view_expensive(self):
        self.cursor.execute(
            "SELECT id, amount, category, about FROM expensive ORDER BY id"
        )
        expenses = self.cursor.fetchall()
        if not expenses:
            print("No expenses found.")
            return

        for expense_id, amount, category, about in expenses:
            print(f"ID: {expense_id} | Amount: {amount:.2f} | "
                  f"Category: {category} | About: {about}")

    def total_expenses(self):
        self.cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM expensive")
        total = self.cursor.fetchone()[0]
        print(f"Total expenses: {total:.2f}")

    def search_expensive(self):
        category = input("Enter category: ").strip()
        query = "SELECT id, amount, category, about FROM expensive WHERE category=%s"
        self.cursor.execute(query, (category,))
        results = self.cursor.fetchall()
        if not results:
            print("No expenses found for that category.")
            return

        for expense_id, amount, found_category, about in results:
            print(f"ID: {expense_id} | Amount: {amount:.2f} | "
                  f"Category: {found_category} | About: {about}")

    def delete_expensive(self):
        try:
            expense_id = int(input("Enter expense ID: "))
        except ValueError:
            print("Invalid expense ID.")
            return

        query = "DELETE FROM expensive WHERE id=%s"
        self.cursor.execute(query, (expense_id,))
        self.conn.commit()
        if self.cursor.rowcount:
            print("Expense deleted.")
        else:
            print("No expense found with that ID.")

    def close(self):
        self.cursor.close()
        self.conn.close()


def main():
    print("======== EXPENSE_TRACKER ========")
    try:
        tracker = ExpenseTracker()
    except mysql.connector.Error as error:
        print(f"Database connection error: {error}")
        return

    try:
        while True:
            print(
                "\n1. Add expense"
                "\n2. View expenses"
                "\n3. View total expenses"
                "\n4. Search by category"
                "\n5. Delete expense"
                "\n6. Exit"
            )
            try:
                choice = input("Choose an option: ").strip()
            except EOFError:
                print("\nNo input available. Exiting...")
                break

            if choice == "1":
                tracker.add_expense()
            elif choice == "2":
                tracker.view_expensive()
            elif choice == "3":
                tracker.total_expenses()
            elif choice == "4":
                tracker.search_expensive()
            elif choice == "5":
                tracker.delete_expensive()
            elif choice == "6":
                break
            else:
                print("Invalid option.")
    except EOFError:
        print("\nNo input available. Exiting...")
    except KeyboardInterrupt:
        print("\nExiting...")
    finally:
        tracker.close()


if __name__ == "__main__":
    main()
