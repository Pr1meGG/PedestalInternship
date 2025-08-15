#!/usr/bin/env python3
import json, csv, os, sys, re, datetime
from dataclasses import dataclass, asdict

DATA_FILE = "inventory.json"
LOG_FILE = "stock_log.csv"
LOW_STOCK_THRESHOLD = 10

def now(): return datetime.datetime.now().isoformat(timespec="seconds")

@dataclass
class Product:
    id: str
    name: str
    quantity: int
    price: float
    category: str
    def validate(self):
        if not re.fullmatch(r"[A-Za-z0-9_\-]{1,32}", self.id): raise ValueError("Invalid ID")
        if not self.name or len(self.name) > 100: raise ValueError("Invalid name")
        if self.quantity < 0: raise ValueError("Quantity must be >= 0")
        if self.price < 0: raise ValueError("Price must be >= 0")
        if not self.category or len(self.category) > 50: raise ValueError("Invalid category")

class Inventory:
    def __init__(self, path=DATA_FILE):
        self.path = path
        self.items = {}
        self.load()
        self._ensure_log()

    def _ensure_log(self):
        if not os.path.exists(LOG_FILE):
            with open(LOG_FILE, "w", newline="") as f:
                csv.writer(f).writerow(["timestamp","product_id","change","new_quantity","reason"])

    def load(self):
        try:
            if os.path.exists(self.path):
                with open(self.path) as f:
                    for row in json.load(f):
                        p = Product(**row)
                        self.items[p.id] = p
        except Exception as e:
            print(f"Load error: {e}"); self.items = {}

    def save(self):
        try:
            with open(self.path,"w") as f:
                json.dump([asdict(p) for p in self.items.values()], f, indent=2)
        except Exception as e:
            print(f"Save error: {e}")

    def add(self, p: Product):
        p.validate()
        if p.id in self.items: raise ValueError("ID exists")
        self.items[p.id] = p
        self._log(p.id, p.quantity, p.quantity, "add")
        self.save()

    def update(self, pid, **fields):
        if pid not in self.items: raise KeyError("Not found")
        p = self.items[pid]
        old_qty = p.quantity
        for k,v in fields.items():
            if v is None: continue
            if k == "quantity": v = int(v)
            if k == "price": v = float(v)
            setattr(p,k,v)
        p.validate()
        self.items[pid] = p
        if p.quantity != old_qty:
            self._log(pid, p.quantity-old_qty, p.quantity, "update")
        self.save()

    def delete(self, pid):
        if pid not in self.items: raise KeyError("Not found")
        del self.items[pid]
        self._log(pid, 0, 0, "delete")
        self.save()

    def search(self, key):
        key_lower = key.lower()
        if key in self.items: return [self.items[key]]
        return [p for p in self.items.values() if key_lower in p.name.lower()]

    def all(self):
        return sorted(self.items.values(), key=lambda p: p.id)

    def total_value(self):
        return sum(p.quantity * p.price for p in self.items.values())

    def low_stock(self, threshold=LOW_STOCK_THRESHOLD):
        return [p for p in self.items.values() if p.quantity < threshold]

    def export_csv(self, out_path="inventory.csv"):
        with open(out_path,"w",newline="") as f:
            w=csv.writer(f); w.writerow(["id","name","quantity","price","category","value"])
            for p in self.all():
                w.writerow([p.id,p.name,p.quantity,f"{p.price:.2f}",p.category,f"{p.quantity*p.price:.2f}"])
        return out_path

    def _log(self, pid, change, new_qty, reason):
        try:
            with open(LOG_FILE,"a",newline="") as f:
                csv.writer(f).writerow([now(), pid, change, new_qty, reason])
        except Exception as e:
            print(f"Log error: {e}")

class CLI:
    def __init__(self):
        self.inv = Inventory()

    def run(self):
        actions = {
            "1": self.add_product,
            "2": self.view_all,
            "3": self.search_product,
            "4": self.update_product,
            "5": self.delete_product,
            "6": self.report,
            "7": self.export_csv,
            "8": self.adjust_stock,
            "9": self.view_log,
            "0": self.exit_app
        }
        while True:
            print("\n1 Add  2 View  3 Search  4 Update  5 Delete  6 Report  7 Export CSV  8 Adjust Stock  9 View Log  0 Exit")
            action = actions.get(input("Choose: ").strip())
            try:
                if action: action()
                else: print("Invalid")
            except Exception as e:
                print(f"Error: {e}")

    def add_product(self):
        p = Product(
            id=input("ID: ").strip(),
            name=input("Name: ").strip(),
            quantity=int(input("Quantity: ").strip()),
            price=float(input("Price: ").strip()),
            category=input("Category: ").strip()
        )
        self.inv.add(p); print("Added")

    def view_all(self):
        rows = self.inv.all()
        if not rows: print("Empty"); return
        self._print_table(rows)

    def search_product(self):
        key = input("ID or name: ").strip()
        rows = self.inv.search(key)
        if not rows: print("No match"); return
        self._print_table(rows)

    def update_product(self):
        pid = input("ID to update: ").strip()
        if pid not in self.inv.items: print("Not found"); return
        p = self.inv.items[pid]
        name = input(f"Name [{p.name}]: ").strip() or p.name
        qs = input(f"Quantity [{p.quantity}]: ").strip()
        ps = input(f"Price [{p.price}]: ").strip()
        cat = input(f"Category [{p.category}]: ").strip() or p.category
        qty = int(qs) if qs else p.quantity
        price = float(ps) if ps else p.price
        self.inv.update(pid, name=name, quantity=qty, price=price, category=cat); print("Updated")

    def delete_product(self):
        pid = input("ID to delete: ").strip()
        self.inv.delete(pid); print("Deleted")

    def report(self):
        tv = self.inv.total_value()
        lows = self.inv.low_stock()
        print(f"Total inventory value: {tv:.2f}")
        print("Low-stock items (< {t}):".format(t=LOW_STOCK_THRESHOLD))
        if not lows: print("None")
        else: self._print_table(lows)

    def export_csv(self):
        path = self.inv.export_csv()
        print(f"Exported -> {path}")

    def adjust_stock(self):
        pid = input("ID: ").strip()
        if pid not in self.inv.items: print("Not found"); return
        delta = int(input("Change (+/-): ").strip())
        p = self.inv.items[pid]
        newq = p.quantity + delta
        if newq < 0: raise ValueError("Resulting quantity < 0")
        self.inv.update(pid, quantity=newq); print("Stock adjusted")

    def view_log(self):
        if not os.path.exists(LOG_FILE): print("No log"); return
        with open(LOG_FILE) as f:
            for i,row in enumerate(csv.reader(f)):
                if i==0: print(" | ".join(row)); continue
                print(" | ".join(row))

    def _print_table(self, rows):
        print(f"{'ID':<12} {'Name':<24} {'Qty':>5} {'Price':>10} {'Category':<16} {'Value':>12}")
        print("-"*84)
        for p in rows:
            val = p.quantity * p.price
            print(f"{p.id:<12} {p.name:<24} {p.quantity:>5} {p.price:>10.2f} {p.category:<16} {val:>12.2f}")

    def exit_app(self):
        print("Bye"); sys.exit(0)

if __name__ == "__main__":
    try:
        CLI().run()
    except KeyboardInterrupt:
        print("\nBye"); sys.exit(0)
