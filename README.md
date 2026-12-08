# SKINWISE INTELLIGENCE

A Gradio app that helps a student organise their skincare products: what each one contains, which order to use them in, when they expire and how much they have spent. It is an organising tool and does not give medical advice.

Course: Introduction to Python Programming (DBTE7556), CA4 Python Application Project.
Student: Esha Regish – 26030321010

## Features

1. **Skincare Vault** – add, remove, save and reopen products (plain text file).
2. **Ingredient IQ** – look up an ingredient; compare two products for shared ingredients and label-check flags.
3. **Routine Builder** – AM or PM routine in a fixed order (sunscreen morning only, exfoliants evening only).
4. **Insights and GlowBudget** – total spent against a monthly budget, duplicate categories, products near expiry.

## Files

| File | What it is |
| --- | --- |
| `skinwise_main.py` | Main program: classes, validation, file saving, and the Phase 2 tests |
| `skinwise_gui.py` | Gradio screen (Phase 3); uses `import skinwise_main` |
| `skinwise_vault.txt` | Sample saved vault: 5 products, AED 300 budget (one product per line) |
| `test_log.txt` | Output of `python skinwise_main.py` |
| `SKINWISE_INTELLIGENCE.ipynb` | Everything in one notebook for Google Colab |

## Required packages

- Python 3
- `gradio` (version 6)
- `arrow` (used only to read today's month for expiry status)

```
pip install "gradio>=6,<7" arrow
```

## Run

```
python skinwise_main.py   # Phase 2 test log
python skinwise_gui.py    # opens the app; click the printed link
```

In Google Colab, open `SKINWISE_INTELLIGENCE.ipynb` and run the cells from top to bottom.

## Open a saved record

1. Add products, then click **Save vault**. This writes `skinwise_vault.txt` next to `skinwise_gui.py`.
2. Stop the app and start it again. The vault is empty.
3. Click **Load vault**. The saved products and budget come back.

To try the sample data, keep the provided `skinwise_vault.txt` in the same folder and click **Load vault**.
