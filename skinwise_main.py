VAULT_FILE = "skinwise_vault.txt"

ROUTINE_ORDER = ("Cleanser", "Toner", "Serum", "Exfoliant", "Moisturiser", "Sunscreen")

INGREDIENT_GUIDE = {
    "glycerin": ("Humectant", "Draws water into the top layer of the skin."),
    "hyaluronic acid": ("Humectant", "Holds water and helps the skin feel hydrated."),
    "panthenol": ("Humectant", "A form of vitamin B5 used for soothing and moisture."),
    "niacinamide": ("Antioxidant", "Vitamin B3, often used for an even-looking skin tone."),
    "tocopherol": ("Antioxidant", "Vitamin E, helps protect the formula and the skin surface."),
    "zinc pca": ("Skin conditioner", "Often used in products for oily-looking skin."),
    "ceramides": ("Emollient", "Lipids that support the skin's natural barrier."),
    "squalane": ("Emollient", "A light oil that softens the skin."),
    "shea butter": ("Emollient", "A rich butter that softens and smooths."),
    "dimethicone": ("Occlusive", "A silicone that forms a thin layer to reduce water loss."),
    "zinc oxide": ("UV filter", "A mineral sunscreen filter."),
    "retinol": ("Active ingredient", "A form of vitamin A. Labels usually advise night use."),
    "glycolic acid": ("Exfoliant", "An AHA that removes dead surface cells."),
    "salicylic acid": ("Exfoliant", "A BHA that works inside pores."),
    "benzoyl peroxide": ("Active ingredient", "Used in some acne products."),
}

FLAGGED_PAIRS = (
    ("retinol", "glycolic acid"),
    ("retinol", "salicylic acid"),
    ("retinol", "benzoyl peroxide"),
)


def validate_text(text, field_name):
    text = text.strip()
    if text == "":
        return False, "Enter the " + field_name + "."
    if "|" in text or ";" in text:
        return False, "The " + field_name + " cannot contain | or ;."
    return True, text


def validate_price(price_text, field_name="price"):
    try:
        price = float(price_text)
    except ValueError:
        return False, "Enter a valid " + field_name + " greater than zero."
    if not (0 < price < float("inf")):
        return False, "Enter a valid " + field_name + " greater than zero."
    return True, price


def validate_expiry(expiry_text):
    expiry = expiry_text.strip()
    message = "Enter expiry as YYYY-MM, for example 2027-03."
    if len(expiry) != 7 or expiry[4] != "-":
        return False, message
    if not expiry[:4].isdigit() or not expiry[5:].isdigit():
        return False, message
    month = int(expiry[5:])
    if month < 1 or month > 12:
        return False, message
    return True, expiry


def clean_ingredients(ingredient_text):
    ingredients = []
    for part in ingredient_text.split(","):
        part = part.strip().lower()
        if part == "":
            continue
        if part not in ingredients:
            ingredients.append(part)
    if len(ingredients) == 0:
        return False, "Enter at least one ingredient, separated by commas."
    return True, ingredients


def lookup_ingredient(name):
    name = name.strip().lower()
    if name == "":
        return False, "Enter an ingredient name."
    if name in INGREDIENT_GUIDE:
        function, description = INGREDIENT_GUIDE[name]
        return True, name.title() + "\nFunction: " + function + "\n" + description
    return True, name.title() + " is not in the guide yet. Check the product label."


class SkincareProduct:
    def __init__(self, name, brand, category, price, expiry, ingredients):
        self.identity = (name, brand)
        self.category = category
        self.price = price
        self.expiry = expiry
        self.ingredients = ingredients

    def routine_times(self):
        return ("AM", "PM")

    def months_to_expiry(self, this_year, this_month):
        year = int(self.expiry[:4])
        month = int(self.expiry[5:])
        return (year * 12 + month) - (this_year * 12 + this_month)

    def expiry_status(self, this_year, this_month):
        months_left = self.months_to_expiry(this_year, this_month)
        if months_left < 0:
            return "Expired"
        elif months_left <= 2:
            return "Expiring soon"
        else:
            return "OK"


class Sunscreen(SkincareProduct):
    def routine_times(self):
        return ("AM",)


class ActiveTreatment(SkincareProduct):
    def routine_times(self):
        return ("PM",)


def make_product(name, brand, category, price, expiry, ingredients):
    if category == "Sunscreen":
        return Sunscreen(name, brand, category, price, expiry, ingredients)
    elif category == "Exfoliant":
        return ActiveTreatment(name, brand, category, price, expiry, ingredients)
    else:
        return SkincareProduct(name, brand, category, price, expiry, ingredients)


class SkincareVault:
    def __init__(self, budget=300.0):
        self.products = []
        self.budget = budget

    def find_product(self, name):
        for product in self.products:
            if product.identity[0].lower() == name.strip().lower():
                return product
        return None

    def add_product(self, name, brand, category, price_text, expiry_text, ingredient_text):
        ok, name = validate_text(name, "product name")
        if not ok:
            return False, name
        ok, brand = validate_text(brand, "brand")
        if not ok:
            return False, brand
        if category not in ROUTINE_ORDER:
            return False, "Choose a category."
        ok, price = validate_price(price_text)
        if not ok:
            return False, price
        ok, expiry = validate_expiry(expiry_text)
        if not ok:
            return False, expiry
        ok, ingredients = clean_ingredients(ingredient_text)
        if not ok:
            return False, ingredients
        if self.find_product(name) is not None:
            return False, name + " is already in your vault."
        product = make_product(name, brand, category, price, expiry, ingredients)
        self.products.append(product)
        return True, name + " added."

    def remove_product(self, name):
        product = self.find_product(name)
        if product is None:
            return False, "Choose a product from your vault."
        self.products.remove(product)
        return True, product.identity[0] + " removed."

    def save_vault(self, filename=VAULT_FILE):
        lines = ["budget|" + str(self.budget)]
        for product in self.products:
            name, brand = product.identity
            fields = (name, brand, product.category, str(product.price),
                      product.expiry, ";".join(product.ingredients))
            lines.append("|".join(fields))
        file = open(filename, "w")
        file.write("\n".join(lines))
        file.close()
        return "Saved " + str(len(self.products)) + " products to " + filename + "."

    def load_vault(self, filename=VAULT_FILE):
        try:
            file = open(filename, "r")
            text = file.read()
            file.close()
        except FileNotFoundError:
            return False, "No saved vault yet. Starting an empty vault."
        self.products = []
        for line in text.split("\n"):
            if line.strip() == "":
                continue
            parts = line.split("|")
            if parts[0] == "budget":
                self.budget = float(parts[1])
                continue
            product = make_product(parts[0], parts[1], parts[2], float(parts[3]),
                                   parts[4], parts[5].split(";"))
            self.products.append(product)
        return True, "Loaded " + str(len(self.products)) + " products from " + filename + "."

    def table_rows(self, this_year, this_month):
        rows = []
        for product in self.products:
            name, brand = product.identity
            rows.append([name, brand, product.category, f"{product.price:.2f}",
                         product.expiry, product.expiry_status(this_year, this_month)])
        return rows

    def compare_products(self, name_a, name_b):
        product_a = self.find_product(name_a)
        product_b = self.find_product(name_b)
        if product_a is None or product_b is None:
            return False, "Choose a product from your vault."
        if product_a == product_b:
            return False, "Choose two different products."
        shared = []
        for ingredient in product_a.ingredients:
            if ingredient in product_b.ingredients:
                shared.append(ingredient)
        lines = [product_a.identity[0] + " and " + product_b.identity[0]]
        if len(shared) > 0:
            lines.append("Shared ingredients: " + ", ".join(shared))
        else:
            lines.append("Shared ingredients: none")
        for first, second in FLAGGED_PAIRS:
            a_has_first = first in product_a.ingredients and second in product_b.ingredients
            b_has_first = first in product_b.ingredients and second in product_a.ingredients
            if a_has_first or b_has_first:
                lines.append("Flag: " + first + " with " + second +
                             ". Check the product labels before using these together.")
        return True, "\n".join(lines)

    def build_routine(self, time):
        steps = []
        for category in ROUTINE_ORDER:
            for product in self.products:
                if product.category == category and time in product.routine_times():
                    steps.append(str(len(steps) + 1) + ". " + category + ": " + product.identity[0])
        if len(steps) == 0:
            return time + " routine: no products recorded yet."
        return time + " routine\n" + "\n".join(steps)

    def set_budget(self, budget_text):
        ok, budget = validate_price(budget_text, "budget")
        if not ok:
            return False, budget
        self.budget = budget
        return True, "Budget set to AED " + f"{budget:.2f}" + "."

    def vault_insights(self, this_year, this_month):
        total = 0.0
        category_counts = {}
        category_spend = {}
        expiring = []
        for product in self.products:
            total = total + product.price
            category_counts[product.category] = category_counts.get(product.category, 0) + 1
            category_spend[product.category] = category_spend.get(product.category, 0) + product.price
            status = product.expiry_status(this_year, this_month)
            if status != "OK":
                months_left = product.months_to_expiry(this_year, this_month)
                if months_left == 1:
                    left_text = "1 month left"
                else:
                    left_text = str(months_left) + " months left"
                expiring.append(product.identity[0] + " (" + status + ", " + left_text + ")")
        duplicates = []
        for category, count in category_counts.items():
            if count > 1:
                duplicates.append(category + " (" + str(count) + ")")
        remaining = self.budget - total
        if remaining < 0:
            budget_line = "Over budget by AED " + f"{-remaining:.2f}"
        elif remaining == 0:
            budget_line = "Budget fully used"
        else:
            budget_line = "Budget remaining: AED " + f"{remaining:.2f}"
        return {"count": len(self.products), "categories": len(category_counts),
                "total": total, "remaining": remaining, "budget_line": budget_line,
                "duplicates": duplicates, "expiring": expiring,
                "category_spend": category_spend}

    def insights_text(self, this_year, this_month):
        info = self.vault_insights(this_year, this_month)
        lines = [
            "Products owned : " + str(info["count"]) + " across " + str(info["categories"]) + " categories",
            "Total spent    : AED " + f"{info['total']:.2f}",
            "Monthly budget : AED " + f"{self.budget:.2f}",
            info["budget_line"],
        ]
        if len(info["duplicates"]) > 0:
            lines.append("Duplicate categories: " + ", ".join(info["duplicates"]) +
                         ". Check their ingredients before buying another.")
        if len(info["expiring"]) > 0:
            lines.append("Check expiry: " + ", ".join(info["expiring"]))
        return "\n".join(lines)

    def spend_rows(self, this_year, this_month):
        info = self.vault_insights(this_year, this_month)
        rows = []
        for category, spend in info["category_spend"].items():
            rows.append([category, f"{spend:.2f}"])
        return rows


if __name__ == "__main__":
    THIS_YEAR = 2026
    THIS_MONTH = 12
    TEST_FILE = "test_vault.txt"

    results = []


    def check(number, test_type, test_input, expected, actual):
        if expected == actual:
            outcome = "PASS"
        else:
            outcome = "FAIL"
        results.append((number, test_type, test_input, expected, actual, outcome))


    def sample_vault():
        vault = SkincareVault(300)
        vault.add_product("Gentle Cleanser", "PureLeaf", "Cleanser", "45", "2027-06", "glycerin, ceramides, niacinamide")
        vault.add_product("Niacinamide Serum", "PureLeaf", "Serum", "65", "2027-03", "niacinamide, zinc pca, glycerin")
        vault.add_product("Hydrating Serum", "AquaRoot", "Serum", "55", "2027-05", "hyaluronic acid, glycerin, panthenol")
        vault.add_product("Barrier Moisturiser", "AquaRoot", "Moisturiser", "50", "2027-08", "ceramides, glycerin, dimethicone")
        vault.add_product("Daily Sunscreen", "DermaLab", "Sunscreen", "60", "2027-01", "zinc oxide, glycerin, tocopherol")
        return vault


    vault = sample_vault()
    info = vault.vault_insights(THIS_YEAR, THIS_MONTH)
    check(1, "Normal", "Add the five sample products",
          "5 products, total AED 275.00",
          str(info["count"]) + " products, total AED " + f"{info['total']:.2f}")

    check(2, "Normal", "Budget AED 300", "Budget remaining: AED 25.00", info["budget_line"])

    vault.set_budget("275")
    check(3, "Boundary", "Budget exactly AED 275", "Budget fully used",
          vault.vault_insights(THIS_YEAR, THIS_MONTH)["budget_line"])

    vault.set_budget("274.99")
    check(4, "Boundary", "Budget AED 274.99", "Over budget by AED 0.01",
          vault.vault_insights(THIS_YEAR, THIS_MONTH)["budget_line"])
    vault.set_budget("300")

    vault.add_product("Test Toner A", "Brand", "Toner", "20", "2027-02", "glycerin")
    vault.add_product("Test Toner B", "Brand", "Toner", "20", "2027-03", "glycerin")
    status_a = vault.find_product("Test Toner A").expiry_status(THIS_YEAR, THIS_MONTH)
    status_b = vault.find_product("Test Toner B").expiry_status(THIS_YEAR, THIS_MONTH)
    check(5, "Boundary", "Expiry 2027-02 then 2027-03 (today 2026-12)",
          "Expiring soon, OK", status_a + ", " + status_b)
    vault.remove_product("Test Toner A")
    vault.remove_product("Test Toner B")

    before = len(vault.products)
    ok, message = vault.add_product("Rose Toner", "PureLeaf", "Toner", "sixty", "2027-09", "rose water, glycerin")
    check(6, "Invalid", 'Price "sixty"',
          "Enter a valid price greater than zero. Vault still 5",
          message + " Vault still " + str(len(vault.products)))
    ok, message = vault.add_product("Rose Toner", "PureLeaf", "Toner", "60", "2027-09", "rose water, glycerin")
    check(7, "Retry", 'Same product, price corrected to "60"',
          "Rose Toner added. Vault now 6",
          message + " Vault now " + str(len(vault.products)))

    ok_zero, message_zero = vault.add_product("Bad A", "X", "Toner", "0", "2027-01", "water")
    ok_negative, message_negative = vault.add_product("Bad B", "X", "Toner", "-5", "2027-01", "water")
    check(8, "Boundary", 'Price "0" and "-5"', "False, False", str(ok_zero) + ", " + str(ok_negative))

    ok, message = vault.add_product("Night Cream", "AquaRoot", "Moisturiser", "70", "12/2027", "squalane, ceramides")
    check(9, "Invalid", 'Expiry "12/2027"', "Enter expiry as YYYY-MM, for example 2027-03.", message)
    ok, message = vault.add_product("Night Cream", "AquaRoot", "Moisturiser", "70", "2027-12", "squalane, ceramides")
    check(10, "Retry", 'Expiry corrected to "2027-12"', "Night Cream added.", message)

    ok, message_name = vault.add_product("   ", "PureLeaf", "Toner", "30", "2027-05", "water")
    ok, message_ingredients = vault.add_product("Mist", "PureLeaf", "Toner", "30", "2027-05", " , , ")
    check(11, "Invalid", "Blank name; ingredients ' , , '",
          "Enter the product name. | Enter at least one ingredient, separated by commas.",
          message_name + " | " + message_ingredients)

    ok, text = vault.compare_products("Gentle Cleanser", "Niacinamide Serum")
    check(12, "Normal", "Compare Gentle Cleanser and Niacinamide Serum",
          "Shared ingredients: glycerin, niacinamide", text.split("\n")[1])

    vault.add_product("Retinol Serum", "DermaLab", "Serum", "80", "2027-10", "retinol, squalane")
    vault.add_product("Glow Peel Pads", "DermaLab", "Exfoliant", "40", "2027-10", "glycolic acid, glycerin")
    ok, text = vault.compare_products("Retinol Serum", "Glow Peel Pads")
    check(13, "Normal", "Compare Retinol Serum and Glow Peel Pads",
          "True", str("Flag: retinol with glycolic acid" in text))

    pm_routine = vault.build_routine("PM")
    am_routine = vault.build_routine("AM")
    check(14, "Normal", "Build PM and AM routines",
          "PM has no sunscreen: True, AM has no exfoliant: True",
          "PM has no sunscreen: " + str("Sunscreen" not in pm_routine) +
          ", AM has no exfoliant: " + str("Exfoliant" not in am_routine))

    vault = sample_vault()
    info = vault.vault_insights(THIS_YEAR, THIS_MONTH)
    check(15, "Normal", "Sample vault insights", "Serum (2)", ", ".join(info["duplicates"]))

    ok, text = lookup_ingredient("  NIACINAMIDE ")
    check(16, "Normal", 'Look up "  NIACINAMIDE "', "Function: Antioxidant", text.split("\n")[1])

    vault.save_vault(TEST_FILE)
    new_vault = SkincareVault()
    ok, message = new_vault.load_vault(TEST_FILE)
    new_info = new_vault.vault_insights(THIS_YEAR, THIS_MONTH)
    check(17, "File", "Save, new vault, load",
          "5 products, AED 275.00, Sunscreen AM only: ('AM',)",
          str(new_info["count"]) + " products, AED " + f"{new_info['total']:.2f}" +
          ", Sunscreen AM only: " + str(new_vault.find_product("Daily Sunscreen").routine_times()))

    empty_vault = SkincareVault()
    ok, message = empty_vault.load_vault("no_such_file.txt")
    check(18, "Invalid", "Load a file that does not exist",
          "No saved vault yet. Starting an empty vault.", message)

    passed = 0
    print("SKINWISE INTELLIGENCE - TEST LOG")
    print("=" * 60)
    for number, test_type, test_input, expected, actual, outcome in results:
        print(f"Test {number} [{test_type}] {test_input}")
        print("  Expected:", expected)
        print("  Actual  :", actual)
        print("  Result  :", outcome)
        if outcome == "PASS":
            passed = passed + 1
    print("=" * 60)
    print(f"{passed} of {len(results)} tests passed")
