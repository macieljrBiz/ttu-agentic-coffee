# Contoso Coffee and Tea

A full-featured Flask web application for a coffee and tea e-commerce store with pre-order functionality and AI-powered recommendations.

## Features

- **User Authentication**: Secure login and registration system
- **Product Catalog**: Browse coffee, tea, and accessories with filtering
- **Shopping Cart**: Add items, update quantities, and manage orders
- **Checkout System**: Complete order process with shipping information
- **Pre-Order Service**: Order beverages ahead for in-store pickup
- **Order History**: View past orders and their status
- **AI-Powered Recommendations**: Personalized product suggestions using Azure OpenAI (see [Azure OpenAI Setup Guide](AZURE_OPENAI_SETUP.md))
- **Responsive Design**: Mobile-friendly interface

## Technology Stack

- **Backend**: Flask 3.0 (Python 3.11)
- **Frontend**: Jinja2 templates, HTML5, CSS3, JavaScript
- **Data Storage**: JSON files (users.json, products.json, orders.json)
- **Authentication**: Werkzeug password hashing
- **Session Management**: Flask sessions
- **AI Integration**: Azure OpenAI with Managed Identity support

## Project Structure

```
contoso-coffee/
├── app.py                  # Main Flask application
├── azure_openai_service.py # Azure OpenAI integration
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (not in git)
├── .env.example           # Environment variables template
├── AZURE_OPENAI_SETUP.md  # Azure OpenAI setup guide
├── data/                   # JSON data storage
│   ├── users.json         # User accounts
│   ├── products.json      # Product catalog
│   └── orders.json        # Order history
├── static/                # Static assets
│   ├── css/
│   │   └── style.css      # Main stylesheet
│   ├── js/
│   │   ├── main.js        # Main JavaScript
│   │   ├── checkout.js    # Checkout page scripts
│   │   └── service.js     # Pre-order page scripts
│   └── images/            # Product images
└── templates/             # Jinja2 templates
    ├── base.html          # Base template
    ├── index.html         # Home page
    ├── login.html         # Login page
    ├── register.html      # Registration page
    ├── products.html      # Product catalog
    ├── product_detail.html # Product details
    ├── cart.html          # Shopping cart
    ├── checkout.html      # Checkout page
    ├── order_confirmation.html # Order confirmation
    ├── orders.html        # Order history
    └── service.html       # Pre-order service
```

## Installation

1. **Clone the repository** (or navigate to the project directory)

2. **Create and activate a virtual environment** (already set up in your case):
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

3. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

4. **Configure Azure OpenAI** (Optional - for AI recommendations):
   - Copy `.env.example` to `.env`
   - Update with your Azure OpenAI endpoint and deployment details
   - See [AZURE_OPENAI_SETUP.md](AZURE_OPENAI_SETUP.md) for detailed instructions

## Running the Application

1. **Start the Flask development server**:
   ```powershell
   python app.py
   ```

2. **Access the application**:
   Open your web browser and navigate to: `http://localhost:5000`

## Demo Account

For testing purposes, a demo account is available:
- **Username**: `demo`
- **Password**: `demo123`

## AI-Powered Recommendations

When configured with Azure OpenAI, logged-in users will see personalized product recommendations on the home page based on their order history. The feature uses:

- **Azure OpenAI Service**: GPT-4 or GPT-4o models
- **Managed Identity**: Secure authentication without API keys
- **Contextual Analysis**: User's purchase history and available products

**Setup Required**: See [AZURE_OPENAI_SETUP.md](AZURE_OPENAI_SETUP.md) for complete configuration instructions.

**Note**: The application works fully without Azure OpenAI configured - AI recommendations simply won't appear.

## Features Guide

### User Registration & Login
- New users can register with username, email, and password
- Passwords are securely hashed using Werkzeug
- Login required for cart, checkout, and order features

### Product Browsing
- View all products or filter by category (Coffee, Tea, Accessories)
- Featured products displayed on home page
- Product details include description, price, and stock status

### Shopping Cart
- Add products to cart (login required)
- Update quantities or remove items
- View cart total before checkout

### Checkout Process
- Enter shipping information
- Review order summary with tax and shipping
- Place order (demo payment - no real processing)

### Pre-Order Service
- Select beverage type and size
- Choose pickup time within store hours (8 AM - 8 PM)
- Add special instructions for customization
- Orders appear in order history

### Order History
- View all past orders
- See order details, status, and totals
- Track both e-commerce and pre-orders

## Data Management

All data is stored in JSON files in the `data/` directory:

- **users.json**: User accounts with hashed passwords
- **products.json**: Product catalog with inventory
- **orders.json**: All orders (both e-commerce and pre-orders)

## Security Notes

⚠️ **Important**: This is a demonstration application. For production use:
- Change the `secret_key` in `app.py`
- Use a proper database (PostgreSQL, MySQL)
- Implement HTTPS
- Add CSRF protection
- Implement rate limiting
- Add input sanitization
- Use environment variables for configuration

## Customization

### Adding Products
Edit `data/products.json` to add new products:
```json
{
  "id": 11,
  "name": "Product Name",
  "category": "coffee|tea|accessories",
  "description": "Product description",
  "price": 19.99,
  "image": "/static/images/product.jpg",
  "featured": false,
  "stock": 50
}
```

### Styling
Modify `static/css/style.css` to customize the appearance.

### Color Scheme
The CSS uses CSS variables defined in `:root` for easy customization:
- `--primary-color`: #6f4e37 (coffee brown)
- `--secondary-color`: #a67c52 (lighter brown)
- `--accent-color`: #d4a574 (beige)

## Development

### Adding New Routes
Add new routes in `app.py`:
```python
@app.route('/your-route')
def your_route():
    return render_template('your_template.html')
```

### Creating New Templates
Templates extend `base.html` and use Jinja2 syntax:
```html
{% extends "base.html" %}
{% block content %}
<!-- Your content here -->
{% endblock %}
```

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers (iOS Safari, Chrome Mobile)

## License

This is a demonstration project for educational purposes.

## Contact

For questions or support, contact Contoso Coffee & Tea support.

---

**Enjoy your coffee and tea! ☕🍵**
