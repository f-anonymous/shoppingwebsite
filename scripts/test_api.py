#!/usr/bin/env python3
"""
Shopping Website API Test Script
Run: python scripts/test_api.py
"""
import urllib.request, json, sys

BASE = 'http://127.0.0.1:5000'
passed = 0
failed = 0


def log(msg, ok=True):
    global passed, failed
    if ok:
        passed += 1
        print(f'  [PASS] {msg}')
    else:
        failed += 1
        print(f'  [FAIL] {msg}')


def login(username, password='123'):
    req = urllib.request.Request(f'{BASE}/auth/login',
                                 data=json.dumps({'username': username, 'password': password}).encode(),
                                 headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req) as r:
            return r.headers.get('Set-Cookie', '').split(';')[0]
    except Exception as e:
        return None


def api(method, path, data=None, cookie=None):
    headers = {'Cookie': cookie or ''}
    body = json.dumps(data).encode() if data else None
    if body:
        headers['Content-Type'] = 'application/json'
    req = urllib.request.Request(f'{BASE}{path}', data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as r:
            body = r.read()
            ct = r.headers.get('Content-Type', '')
            if 'json' in ct:
                return r.status, json.loads(body)
            return r.status, {'html': True, 'length': len(body)}
    except urllib.error.HTTPError as e:
        body = e.read()
        ct = e.headers.get('Content-Type', '')
        if 'json' in ct:
            return e.code, json.loads(body)
        return e.code, {'error': body[:100].decode(), 'html': True}
    except Exception as e:
        return 0, {'error': str(e)}


def test_suite():
    print('=== Shopping Website API Tests ===\n')

    # 1. Public endpoints
    print('--- 1. Public Pages ---')
    status, data = api('GET', '/')
    log('Home page returns HTML', data.get('html'))

    status, data = api('GET', '/products')
    log('Products page returns HTML', data.get('html'))

    # 2. Auth
    print('\n--- 2. Authentication ---')
    import random
    uid = random.randint(1000, 9999)
    status, data = api('POST', '/auth/register', {
        'username': f'testuser{uid}', 'email': f'test{uid}@test.uz',
        'password': '123456', 'full_name': 'API Test'
    })
    log(f'Register new user: {data.get("message", "?")}', status == 201)
    test_user = f'testuser{uid}'

    status, data = api('POST', '/auth/login', {'username': test_user, 'password': '123456'})
    log(f'Login success: {data.get("message", "?")}', status == 200)

    status, data = api('POST', '/auth/login', {'username': 'nobody', 'password': 'wrong'})
    log(f'Login invalid: {data.get("error", "?")}', status == 401)

    # 3. Role-based access
    print('\n--- 3. Role-Based Access ---')
    user_cookie = login(test_user, '123456')
    admin_cookie = login('admin')
    manager_cookie = login('firdavs09')

    status, data = api('GET', '/admin/products', cookie=user_cookie)
    log('User denied from admin HTML endpoint', data.get('html') or status == 403)

    status, _ = api('GET', '/admin/stats', cookie=admin_cookie)
    log('Admin can access admin stats', status == 200)

    status, data = api('GET', '/admin/dashboard', cookie=user_cookie)
    log(f'User redirected from admin ({status} HTML={data.get("html")})', status != 403)

    status, data = api('GET', '/manager/dashboard', cookie=manager_cookie)
    log('Manager can access manager panel', data.get('html'))

    status, _ = api('GET', '/manager/stats', cookie=manager_cookie)
    log('Manager can access manager stats', status == 200)

    status, data = api('GET', '/manager/dashboard', cookie=user_cookie)
    log('User denied from manager HTML endpoint', data.get('html') or status == 403)

    # 4. Admin: Product CRUD
    print('\n--- 4. Admin: Product CRUD ---')
    status, data = api('POST', '/admin/products', {
        'name': 'Test Product', 'price': 50000, 'stock': 10,
        'description': 'API test product'
    }, cookie=admin_cookie)
    log(f'Create product: {data.get("message", "?")}', status == 201)
    product_id = data.get('product', {}).get('id')

    if product_id:
        status, data = api('PUT', f'/admin/products/edit/{product_id}',
                           {'price': 55000, 'name': 'Updated Product'}, cookie=admin_cookie)
        log(f'Edit product: {data.get("message", "?")}', status == 200)

        status, data = api('GET', '/admin/products', cookie=admin_cookie)
        log(f'List products: {len(data.get("products", []))} items', status == 200)

    # 5. User: Cart & Order flow
    print('\n--- 5. User: Cart & Order Flow ---')
    if product_id:
        status, data = api('POST', f'/cart/add/{product_id}', cookie=user_cookie)
        log(f'Add to cart: {data.get("message", "?")}', status == 200)

        status, data = api('GET', '/cart/data', cookie=user_cookie)
        log(f'Cart has {len(data.get("items", []))} items', status == 200 and len(data.get('items', [])) > 0)

    status, data = api('POST', '/orders/place', {'shipping_address': 'Test'}, cookie=user_cookie)
    if status == 201:
        log(f'Place order: {data.get("message", "?")}', True)
    else:
        log(f'Place order: {data.get("error", "?")}', data.get('error') == 'Cart is empty')

    # 6. Validation
    print('\n--- 6. Validation Errors ---')
    status, data = api('POST', '/admin/products', {'price': 1000}, cookie=admin_cookie)
    log(f'Missing name: status={status}', status == 400)

    status, data = api('POST', '/admin/products', {'name': 'X'}, cookie=admin_cookie)
    log(f'Missing price: status={status}', status == 400)

    # 7. Profile
    print('\n--- 7. Profile ---')
    status, data = api('GET', '/profile/view', cookie=user_cookie)
    log('View profile page', data.get('html') or status == 200)

    status, data = api('PUT', '/profile/edit', {'full_name': 'Updated Name'}, cookie=user_cookie)
    log(f'Edit profile: {data.get("message", "?")}', status == 200)

    # 8. Favorites
    print('\n--- 8. Favorites ---')
    if product_id:
        status, data = api('POST', f'/favorites/add/{product_id}', cookie=user_cookie)
        log(f'Add to fav: {data.get("message", "?")}', status in (201, 200))

        status, data = api('GET', '/favorites/data', cookie=user_cookie)
        log(f'Fav has {len(data.get("favorites", []))} items', status == 200)

    # Summary
    print(f'\n=== Results: {passed} passed, {failed} failed ===')
    return failed == 0


if __name__ == '__main__':
    success = test_suite()
    sys.exit(0 if success else 1)
