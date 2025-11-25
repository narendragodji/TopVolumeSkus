# This file acts as a permanent "brain" for the AI, providing a detailed
# description of the dataset's structure, including real-world examples.
# It uses the exact column names from the source file.

DATA_DICTIONARY = {
    'Hero/NH': "Flag indicating whether the SKU is a Hero or Non-Hero model. Example: 'Hero', 'Not Hero'. Unique values: ['Hero','Not Hero']",

    'OEM': "Brand or Original Equipment Manufacturer of the device. Examples: 'HP', 'Lenovo', 'Dell', 'Others'.",

    'Rev Sum': "High-level revenue or product category grouping. Example: 'Non Hero Non Gaming Notebook', 'Hero Notebook', 'Gaming Notebook'.",

    'SubFamily': "Product model family or series. Example: 'Yoga 7 16', 'Notebook 15', 'OmniBook X 14'.",

    'Memory': "System RAM of the device in GB. Example: '8', '16'.",

    'Storage': "Internal storage capacity in GB. Example: '512', '1000'.",

    'Screen Size': "Display size of the device in inches. Example: '14', '15.6', '16'.",

    'Processor': "Detailed processor model name. Examples: 'Core Ultra 7 256V', 'Core i5 13420H', 'Ryzen AI 5 340'.",

    'Silicon Family': "Processor platform/generation. Example: 'Lunar Lake', 'Raptor Lake', 'Meteor Lake', 'Krackan Point'.",

    'Form Factor': "Device classification by hardware design. Example: 'CONVERTIBLE', 'TRADITIONAL NOTEBOOK', 'ULTRASLIM NOTEBOOK'.",

    'FormFactorType': "More specific device type. Example: '2 in 1', 'Notebook'.",

    'PB by ASP': "Price band of the SKU based on ASP (Average Selling Price). Example: '500 - 600', '700 - 800'.",

    'PB by MSRP': "Price band based on MSRP (Manufacturer Suggested Retail Price). Example: '900 - 1000', 'Greater than 1100'.",

    'MSRP': "Manufacturer’s Suggested Retail Price, in USD. Example: '$1,049', '$840'.",

    'Total Vol.': "Total units sold across the full reporting period.",

    'Vol. Contr %': "Percentage contribution of SKU’s volume within OEM or category. Example: '8%'.",

    'Disc %': "Discount percentage applied relative to MSRP. Example: '-35%', '-29%'.",

    'Disc $': "Discount amount in USD. Example: '$371', '$294'.",

    'ASP Avg': "Overall average selling price for the SKU over the full timeframe. Example: '649.23'.",

    'Vol. Contr%': "How much volumn percentage in sales units for the 3 month for which the data is provided whithin the data deta set. Example '4%' is the total contribution Under subfamily - Omnibook x 16 within the data set. for overall volume",

    # --------------------
    # WEEKLY VOLUME & ASP
    # --------------------
    'July \'26 W1 Vol': "Unit volume sold in July 2026 Week 1.",
    'July \'26 W1 ASP': "Average selling price in July 2026 Week 1.",

    'July \'26 W2 Vol': "Unit volume sold in July 2026 Week 2.",
    'July \'26 W2 ASP': "Average selling price in July 2026 Week 2.",

    'July \'26 W3 Vol': "Unit volume sold in July 2026 Week 3.",
    'July \'26 W3 ASP': "Average selling price in July 2026 Week 3.",

    'July \'26 W4 Vol': "Unit volume sold in July 2026 Week 4.",
    'July \'26 W4 ASP': "Average selling price in July 2026 Week 4.",

    'July \'26 W5 Vol': "Unit volume sold in July 2026 Week 5.",
    'July \'26 W5 ASP': "Average selling price in July 2026 Week 5.",

    'Aug \'26 W1 Vol': "Unit volume sold in August 2026 Week 1.",
    'Aug \'26 W1 ASP': "Average selling price in August 2026 Week 1.",

    'Aug \'26 W2 Vol': "Unit volume sold in August 2026 Week 2.",
    'Aug \'26 W2 ASP': "Average selling price in August 2026 Week 2.",

    'Aug \'26 W3 Vol': "Unit volume sold in August 2026 Week 3.",
    'Aug \'26 W3 ASP': "Average selling price in August 2026 Week 3.",

    'Aug \'26 W4 Vol': "Unit volume sold in August 2026 Week 4.",
    'Aug \'26 W4 ASP': "Average selling price in August 2026 Week 4.",

    'Sept \'26 W1 Vol': "Unit volume sold in September 2026 Week 1.",
    'Sept \'26 W1 ASP': "Average selling price in September 2026 Week 1.",

    'Sept \'26 W2 Vol': "Unit volume sold in September 2026 Week 2.",
    'Sept \'26 W2 ASP': "Average selling price in September 2026 Week 2.",

    'Sept \'26 W3 Vol': "Unit volume sold in September 2026 Week 3.",
    'Sept \'26 W3 ASP': "Average selling price in September 2026 Week 3.",

    'Sept \'26 W4 Vol': "Unit volume sold in September 2026 Week 4.",
    'Sept \'26 W4 ASP': "Average selling price in September 2026 Week 4."
}
