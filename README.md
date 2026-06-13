# Shopping Website

Flask asosidagi onlayn do'kon loyihasi. Uch xil rol: **admin**, **manager**, **user**.

## Texnologiyalar
- Python 3.9+ | Flask 3.x
- Flask-SQLAlchemy | MySQL (magazin DB)
- Jinja2 | vanilla JS
- Postman (API test)

## Ma'lumotlar Bazasi
- DB nomi: `magazin`
- Parol: `123`
- Connection: `postgresql://postgres:123@localhost:5432/magazin`

## Rollar va Huquqlar

| Rol | Huquqlar |
|-----|----------|
| **Admin** | Product qo'shish, tahrirlash, o'chirish; foydalanuvchilarni boshqarish; kategoriyalarni boshqarish; buyurtmalarni ko'rish |
| **Manager** | To'liq nazorat: product CRUD, buyurtma boshqaruvi, stock nazorati, foydalanuvchi boshqaruvi, cart/favorites, profil tahrirlash |
| **User** | Mahsulotlarni ko'rish, savatga qo'shish, buyurtma berish, favoritelar, profil tahrirlash |

## Loyiha Tuzilishi

```
shop/
├── blueprints/          # Flask Blueprints
│   ├── auth.py          # Login, register, logout
│   ├── main.py          # Asosiy sahifa, productlar
│   ├── cart.py          # Savat
│   ├── order.py         # Buyurtmalar
│   ├── favorite.py      # Sevimlilar
│   ├── admin.py         # Admin panel
│   ├── manager.py       # Manager panel
│   └── profile.py       # Profil
├── models/              # SQLAlchemy modellar
│   ├── user.py
│   ├── product.py
│   ├── category.py
│   ├── cart.py
│   ├── order.py
│   ├── order_item.py
│   └── favorite.py
└── schemas/             # JSON schema lar
    ├── user_schema.py
    ├── product_schema.py
    ├── cart_schema.py
    └── order_schema.py
app.py                   # Asosiy Flask app
config.py                # DB konfiguratsiya
utils.py                 # Decorator va yordamchi funksiyalar
```

## API Endpoints

### Authentication (`/auth`)
- `POST /auth/register` — Ro'yxatdan o'tish
- `POST /auth/login` — Kirish
- `GET /auth/logout` — Chiqish

### Products (`/`)
- `GET /` — Bosh sahifa
- `GET /products` — Productlar ro'yxati
- `GET /product/<id>` — Product haqida

### Cart (`/cart`)
- `POST /cart/add/<product_id>` — Savatga qo'shish
- `GET /cart/view` — Savatni ko'rish
- `PUT /cart/update/<item_id>` — Savatni yangilash
- `DELETE /cart/remove/<item_id>` — Savatdan o'chirish

### Orders (`/orders`)
- `POST /orders/place` — Buyurtma berish
- `GET /orders/history` — Buyurtmalar tarixi

### Favorites (`/favorites`)
- `POST /favorites/add/<product_id>` — Sevimlilarga qo'shish
- `DELETE /favorites/remove/<product_id>` — Sevimlilardan o'chirish
- `GET /favorites/view` — Sevimlilar ro'yxati

### Admin (`/admin`)
- `GET /admin/dashboard` — Admin panel
- `GET/POST /admin/products` — Productlarni boshqarish
- `PUT /admin/products/edit/<id>` — Product tahrirlash
- `DELETE /admin/products/delete/<id>` — Product o'chirish
- `GET /admin/users` — Foydalanuvchilar ro'yxati

### Manager (`/manager`)
- `GET /manager/dashboard` — Manager panel
- `GET/POST /manager/products` — Productlarni boshqarish
- `PUT /manager/orders/<id>/status` — Buyurtma statusini yangilash
- `GET /manager/stock` — Stock nazorati

### Profile (`/profile`)
- `GET /profile/view` — Profilni ko'rish
- `PUT /profile/edit` — Profilni tahrirlash

## Ishga Tushirish
```bash
venv\Scripts\activate
python app.py
```

## OpenCode Agentlari
- `shop-dev` — Flask backend developer
- `shop-admin` — Admin vazifalari
- `shop-manager` — Manager vazifalari
- `shop-user` — User vazifalari
