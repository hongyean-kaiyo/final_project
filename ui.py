"""Console screens, menus and Pandas reports"""

import pandas as pd


def ask(text):
    return input(text).strip()


def ask_int(text):
    while True:
        try:
            return int(input(text))
        except ValueError:
            print("Please enter a whole number.")


def ask_float(text):
    while True:
        try:
            return float(input(text))
        except ValueError:
            print("Please enter a number.")


def show_table(headers, rows):
    if not rows:
        print("No data to show.")
        return
    widths = []
    for i, h in enumerate(headers):
        widths.append(max(len(str(r[i])) for r in rows + [headers]))
    line = " | ".join(str(h).ljust(w) for h, w in zip(headers, widths))
    print(line)
    print("-" * len(line))
    for r in rows:
        print(" | ".join(str(c).ljust(w) for c, w in zip(r, widths)))


def show_products(system, products):
    rows = []
    for p in products:
        status = "Active" if p.active else "Inactive"
        if p.active and p.is_low():
            status = "LOW STOCK"
        rows.append([p.product_id, p.name, system.category_name(p.category_id),
                     f"{p.price:.2f}", p.quantity, p.min_stock, p.shelf, status])
    show_table(["ID", "Name", "Category", "Price", "Qty", "Min", "Shelf", "Status"], rows)


def show_categories(categories):
    show_table(["ID", "Name"], [[c.cat_id, c.name] for c in categories])


def show_suppliers(suppliers):
    show_table(["ID", "Name", "Contact", "Address"],
               [[s.supplier_id, s.name, s.contact, s.address] for s in suppliers])


# =====================================================================
# MENU ACTIONS  (each one calls the system, which checks permissions)
# =====================================================================
def ui_view_inventory(system, user):
    print("\n--- Inventory ---")
    show_products(system, system.list_products(user))


def ui_search(system, user):
    keyword = ask("Search (name, ID, category or shelf): ")
    show_products(system, system.search_products(user, keyword))


def ui_add_product(system, user):
    print("\n--- Add Product ---")
    show_categories(system.list_categories(user))
    product_id = ask("Product ID: ")
    name = ask("Name: ")
    category_id = ask_int("Category ID: ")
    price = ask_float("Price: ")
    quantity = ask_int("Quantity: ")
    shelf = ask("Shelf location: ")
    min_stock = ask_int("Minimum stock level: ")
    system.add_product(user, product_id, name, category_id,
                       price, quantity, shelf, min_stock)
    print("Product added.")


def ui_update_product(system, user):
    print("\n--- Update Product (press Enter to keep old value) ---")
    product_id = ask("Product ID: ")
    system.get_product(product_id)
    name = ask("New name: ")
    category = ask("New category ID: ")
    price = ask("New price: ")
    shelf = ask("New shelf: ")
    system.update_product(
        user, product_id, name or None,
        int(category) if category else None,
        float(price) if price else None,
        shelf or None)
    print("Product updated.")


def ui_delete_product(system, user):
    product_id = ask("Product ID to delete: ")
    print(system.delete_product(user, product_id))


def ui_stock_in(system, user):
    print("\n--- Stock In ---")
    product_id = ask("Product ID: ")
    show_suppliers(system.list_suppliers(user))
    supplier_id = ask_int("Supplier ID: ")
    quantity = ask_int("Quantity received: ")
    p = system.stock_in(user, product_id, quantity, supplier_id)
    print(f"Stock added. {p.name} now has {p.quantity} units.")


def ui_stock_out(system, user):
    print("\n--- Stock Out ---")
    product_id = ask("Product ID: ")
    quantity = ask_int("Quantity to remove: ")
    p = system.stock_out(user, product_id, quantity)
    print(f"Stock removed. {p.name} now has {p.quantity} units.")
    if p.is_low():
        print(f"WARNING: {p.name} is below the minimum level ({p.min_stock})!")


def ui_low_stock(system, user):
    print("\n--- Low Stock Alert ---")
    products = system.low_stock_products(user)
    if products:
        show_products(system, products)
    else:
        print("All products have enough stock.")


def ui_set_min_stock(system, user):
    product_id = ask("Product ID: ")
    value = ask_int("New minimum stock level: ")
    system.set_min_stock(user, product_id, value)
    print("Minimum stock updated.")


def ui_history(system, user):
    print("\n--- Stock Movement History ---")
    rows = []
    for t in system.get_history(user):
        p = system.find_product(t.product_id)
        rows.append([t.tx_id, t.date, t.product_id, p.name if p else "-",
                     t.kind, t.quantity, system.supplier_name(t.supplier_id), t.username])
    show_table(["No", "Date", "ID", "Product", "Type", "Qty", "Supplier", "User"], rows)


def ui_categories(system, user):
    while True:
        print("\n--- Category Management ---")
        show_categories(system.list_categories(user))
        print("1. Add   2. Rename   3. Delete   0. Back")
        choice = ask("Choose: ")
        if choice == "1":
            system.add_category(user, ask("Category name: "))
            print("Category added.")
        elif choice == "2":
            system.rename_category(user, ask_int("Category ID: "), ask("New name: "))
            print("Category renamed.")
        elif choice == "3":
            system.delete_category(user, ask_int("Category ID: "))
            print("Category deleted.")
        elif choice == "0":
            break


def ui_suppliers(system, user):
    while True:
        print("\n--- Supplier Management ---")
        show_suppliers(system.list_suppliers(user))
        print("1. Add   2. Update   3. Delete   0. Back")
        choice = ask("Choose: ")
        if choice == "1":
            system.add_supplier(user, ask("Name: "), ask("Contact: "), ask("Address: "))
            print("Supplier added.")
        elif choice == "2":
            system.update_supplier(user, ask_int("Supplier ID: "),
                                   ask("New name: "), ask("New contact: "), ask("New address: "))
            print("Supplier updated.")
        elif choice == "3":
            system.delete_supplier(user, ask_int("Supplier ID: "))
            print("Supplier deleted.")
        elif choice == "0":
            break


def ui_users(system, user):
    while True:
        print("\n--- User Management ---")
        show_table(["Username", "Role"], [[u.username, u.role] for u in system.list_users(user)])
        print("1. Create Staff   2. Delete Staff   0. Back")
        choice = ask("Choose: ")
        if choice == "1":
            system.add_staff(user, ask("New username: "), ask("Password: "))
            print("Staff account created.")
        elif choice == "2":
            system.delete_staff(user, ask("Username to delete: "))
            print("Staff account deleted.")
        elif choice == "0":
            break


def ui_dashboard(system, user):
    d = system.dashboard(user)
    print("\n========== DASHBOARD ==========")
    print("Total products       :", d["total_products"])
    print("Total stock quantity :", d["total_quantity"])
    print(f"Inventory value      : {d['total_value']:.2f}")
    print("Low-stock products   :", len(d["low_stock"]))
    for p in d["low_stock"]:
        print(f"   - {p.product_id} {p.name}: {p.quantity} (min {p.min_stock})")


def ui_reports(system, user):
    system.check(user, "reports")
    products = [p for p in system.products if p.active]
    if not products:
        print("No products yet.")
        return

    # Pandas: inventory value
    df = pd.DataFrame([{"Category": system.category_name(p.category_id),
                        "Price": p.price, "Qty": p.quantity} for p in products])
    df["Value"] = df["Price"] * df["Qty"]
    print("\n========== INVENTORY REPORT ==========")
    print("Total stock quantity :", df["Qty"].sum())
    print(f"Total inventory value: {df['Value'].sum():.2f}")
    print("\nValue by category:")
    print(df.groupby("Category")[["Qty", "Value"]].sum().round(2).to_string())

    # Pandas: stock movement
    if not system.transactions:
        print("\nNo transactions yet.")
        return
    tx = pd.DataFrame([t.to_dict() for t in system.transactions])
    moves = tx.pivot_table(index="product_id", columns="kind",
                           values="quantity", aggfunc="sum", fill_value=0)
    moves = moves.reindex(columns=["IN", "OUT"], fill_value=0)
    moves["TOTAL"] = moves["IN"] + moves["OUT"]
    print("\nTop 5 products by stock movement:")
    print(moves.sort_values("TOTAL", ascending=False).head(5).to_string())

def ui_change_password(system, user):
    old = ask("Old password: ")
    new = ask("New password: ")
    system.change_password(user, old, new)
    print("Password changed.")

# (menu label, permission needed, function)
MENU = [
    ("Dashboard", "dashboard", ui_dashboard),
    ("View inventory", "view_products", ui_view_inventory),
    ("Search / filter products", "view_products", ui_search),
    ("Add product", "manage_products", ui_add_product),
    ("Update product", "manage_products", ui_update_product),
    ("Delete product", "manage_products", ui_delete_product),
    ("Stock in (receive goods)", "stock_in", ui_stock_in),
    ("Stock out (send / sell goods)", "stock_out", ui_stock_out),
    ("Low-stock alert", "low_stock", ui_low_stock),
    ("Set minimum stock level", "set_min_stock", ui_set_min_stock),
    ("Stock movement history (all)", "view_all_history", ui_history),
    ("My stock movement history", "view_own_history", ui_history),
    ("Category management", "manage_categories", ui_categories),
    ("Supplier management", "manage_suppliers", ui_suppliers),
    ("User management", "manage_users", ui_users),
    ("Reports", "reports", ui_reports),
    ("Change my password", "change_password", ui_change_password),
]


def run_menu(system, user):
    # Menu only shows allowed options, but every action is ALSO checked in the system.
    items = [m for m in MENU if user.can(m[1])]
    while True:
        print(f"\n===== MAIN MENU  ({user.username} - {user.role}) =====")
        for number, item in enumerate(items, 1):
            print(f"{number}. {item[0]}")
        print("0. Logout")
        choice = ask("Choose: ")
        if choice == "0":
            print("Logged out. Goodbye!")
            break
        if not choice.isdigit() or not 1 <= int(choice) <= len(items):
            print("Invalid choice.")
            continue
        try:
            items[int(choice) - 1][2](system, user)
        except (ValueError, PermissionError) as error:
            print("Error:", error)

