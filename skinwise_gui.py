import arrow
import gradio as gr
import skinwise_main


def today():
    now = arrow.now()
    return now.year, now.month


def vault_table(vault):
    year, month = today()
    return vault.table_rows(year, month)


def add_click(vault, name, brand, category, price_text, expiry_text, ingredient_text):
    ok, message = vault.add_product(name, brand, category, price_text, expiry_text, ingredient_text)
    if not ok:
        return vault, "Error: " + message, vault_table(vault), name, brand, price_text, expiry_text, ingredient_text
    return vault, message, vault_table(vault), "", "", "", "", ""


def remove_click(vault, name):
    ok, message = vault.remove_product(name)
    if not ok:
        return vault, "Error: " + message, vault_table(vault), name
    return vault, message, vault_table(vault), ""


def save_click(vault):
    message = vault.save_vault(skinwise_main.VAULT_FILE)
    return message


def load_click(vault):
    ok, message = vault.load_vault(skinwise_main.VAULT_FILE)
    return vault, message, vault_table(vault)


def lookup_click(ingredient):
    ok, message = skinwise_main.lookup_ingredient(ingredient)
    if not ok:
        raise gr.Error(message)
    return message


def compare_click(vault, name_a, name_b):
    ok, message = vault.compare_products(name_a, name_b)
    if not ok:
        raise gr.Error(message)
    return message


def routine_click(vault, time):
    return vault.build_routine(time)


def insights_click(vault, budget_text):
    if budget_text.strip() != "":
        ok, message = vault.set_budget(budget_text)
        if not ok:
            raise gr.Error(message)
    year, month = today()
    return vault, vault.insights_text(year, month), vault.spend_rows(year, month)


with gr.Blocks(title="SKINWISE INTELLIGENCE") as demo:
    vault_state = gr.State(skinwise_main.SkincareVault())
    gr.Markdown("# SKINWISE INTELLIGENCE")
    gr.Markdown("Understand your skincare. Make informed choices. "
                "This app organises products and does not give medical advice.")

    gr.Markdown("## 1. Skincare Vault")
    with gr.Row():
        with gr.Column():
            name = gr.Textbox(label="Product name", placeholder="Niacinamide Serum")
            brand = gr.Textbox(label="Brand", placeholder="PureLeaf")
            category = gr.Radio(list(skinwise_main.ROUTINE_ORDER), value="Serum", label="Category")
            with gr.Row():
                price = gr.Textbox(label="Price (AED)", placeholder="65")
                expiry = gr.Textbox(label="Expiry (YYYY-MM)", placeholder="2027-03")
            ingredients = gr.Textbox(label="Ingredients (comma-separated)",
                                     placeholder="niacinamide, zinc pca, glycerin")
            add_button = gr.Button("Add product", variant="primary")
            remove_name = gr.Textbox(label="Product to remove")
            with gr.Row():
                remove_button = gr.Button("Remove product")
                save_button = gr.Button("Save vault")
                load_button = gr.Button("Load vault")
        with gr.Column():
            status = gr.Textbox(label="Status", lines=2, interactive=False)
            gr.Markdown("Errors appear in Status. Fix the field and click Add product again.")
    table = gr.Dataframe(headers=["Name", "Brand", "Category", "Price (AED)", "Expiry", "Status"],
                         datatype=["str", "str", "str", "str", "str", "str"],
                         value=[], interactive=False, label="Your vault")

    gr.Markdown("## 2. Ingredient IQ")
    with gr.Row():
        with gr.Column():
            ingredient = gr.Textbox(label="Ingredient", placeholder="niacinamide")
            lookup_button = gr.Button("Look up")
            ingredient_result = gr.Textbox(label="Ingredient guide", lines=3, interactive=False)
        with gr.Column():
            product_a = gr.Textbox(label="Product A", placeholder="Gentle Cleanser")
            product_b = gr.Textbox(label="Product B", placeholder="Niacinamide Serum")
            compare_button = gr.Button("Compare")
            compare_result = gr.Textbox(label="Comparison", lines=4, interactive=False)

    gr.Markdown("## 3. Routine Builder")
    with gr.Row():
        with gr.Column():
            routine_time = gr.Radio(["AM", "PM"], value="AM", label="Routine")
            routine_button = gr.Button("Build routine")
        with gr.Column():
            routine_result = gr.Textbox(label="Routine steps", lines=6, interactive=False)

    gr.Markdown("## 4. Insights and GlowBudget")
    with gr.Row():
        with gr.Column():
            budget = gr.Textbox(label="Monthly budget (AED)", placeholder="300")
            insights_button = gr.Button("Show insights", variant="primary")
            spend_table = gr.Dataframe(headers=["Category", "Spent (AED)"], datatype=["str", "str"],
                                       value=[], interactive=False, label="Spending by category")
        with gr.Column():
            insights_result = gr.Textbox(label="Insights", lines=8, interactive=False)

    add_button.click(add_click,
                     inputs=[vault_state, name, brand, category, price, expiry, ingredients],
                     outputs=[vault_state, status, table, name, brand, price, expiry, ingredients])
    remove_button.click(remove_click, inputs=[vault_state, remove_name],
                        outputs=[vault_state, status, table, remove_name])
    save_button.click(save_click, inputs=[vault_state], outputs=[status])
    load_button.click(load_click, inputs=[vault_state], outputs=[vault_state, status, table])
    lookup_button.click(lookup_click, inputs=[ingredient], outputs=[ingredient_result])
    compare_button.click(compare_click, inputs=[vault_state, product_a, product_b],
                         outputs=[compare_result])
    routine_button.click(routine_click, inputs=[vault_state, routine_time], outputs=[routine_result])
    insights_button.click(insights_click, inputs=[vault_state, budget],
                          outputs=[vault_state, insights_result, spend_table])


if __name__ == "__main__":
    demo.launch(theme=gr.themes.Soft(primary_hue="green", neutral_hue="stone"))
