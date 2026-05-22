import random

from django.contrib.auth.models import User
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.contrib import messages
from .models import Item, Order, OrderItem
from .forms import OrderForm


# 1. Головна сторінка — список товарів з БД (ORM Baseline)
def index(request):
    items = Item.objects.filter(is_active=True).order_by('-created_at')
    return render(request, 'UI/index.html', {'items': items})


# 2. Детальна сторінка компонента ПК
def item_detail(request, pk):
    item = get_object_or_404(Item, pk=pk)
    return render(request, 'UI/item_detail.html', {'item': item})


# Твій існуючий login_view (без змін)
def login_view(request):
    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        user = authenticate(request, username=u, password=p)

        if user is not None:
            login(request, user)
            messages.success(request, f"С возвращением, {user.get_username()}!")
            return redirect(request.META.get('HTTP_REFERER', 'index'))
        else:
            messages.error(request, "Неверный login или пароль.")
            return redirect(request.META.get('HTTP_REFERER', 'index'))


# 3. Базовий сценарій: "Мої записи" для Покупця (доступно тільки після login)
@login_required
def my_orders(request):
    orders = Order.objects.filter(customer=request.user)
    return render(request, 'UI/my_orders.html', {'orders': orders})


@login_required
def manager_dashboard(request):
    if request.user.profile.role != 'manager':
        raise PermissionDenied

    # Тепер менеджер бачить УСІ замовлення магазину
    orders = Order.objects.all().order_by('-created_at')
    return render(request, 'UI/manager_dashboard.html', {'orders': orders})


# 5. Створення замовлення (ModelForm)
# 1. ДОБАВЛЕНИЕ В КОРЗИНУ (Сессии)
def add_to_cart(request, pk):
    item_id = str(pk)
    # Получаем корзину из сессии или создаем пустой словарь
    cart = request.session.get('cart', {})

    if item_id in cart:
        cart[item_id] += 1  # Увеличиваем количество
    else:
        cart[item_id] = 1  # Добавляем новый товар

    request.session['cart'] = cart
    messages.success(request, "Товар додано до кошика!")
    return redirect(request.META.get('HTTP_REFERER', 'index'))


# 2. ПРОСМОТР КОРЗИНЫ
def cart_view(request):
    cart = request.session.get('cart', {})
    cart_items = []

    # Достаем товары из БД на основе ключей в сессии
    items = Item.objects.filter(id__in=cart.keys())
    for item in items:
        cart_items.append({
            'item': item,
            'quantity': cart[str(item.id)]
        })

    return render(request, 'UI/cart.html', {'cart_items': cart_items})


@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk)
    # Захист: бачити може тільки власник або менеджер
    if request.user.profile.role != 'manager' and order.customer != request.user:
        raise PermissionDenied
    return render(request, 'UI/order_detail.html', {'order': order})


# 2. Логіка для кнопок + / - у кошику
def update_cart(request, pk, action):
    item_id = str(pk)
    cart = request.session.get('cart', {})

    if item_id in cart:
        if action == 'inc':
            cart[item_id] += 1
        elif action == 'dec':
            cart[item_id] -= 1
            if cart[item_id] <= 0:
                del cart[item_id]
        elif action == 'remove':
            del cart[item_id]

    request.session['cart'] = cart
    return redirect('cart')


# 3. Оновлений кошик із сумою
def cart_view(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total_price = 0

    items = Item.objects.filter(id__in=cart.keys())
    for item in items:
        qty = cart[str(item.id)]
        subtotal = item.price * qty
        total_price += subtotal
        cart_items.append({
            'item': item,
            'quantity': qty,
            'subtotal': subtotal
        })

    return render(request, 'UI/cart.html', {'cart_items': cart_items, 'total_price': total_price})


# 4. Створення замовлення з автоматичним менеджером
@login_required
def create_order(request):
    cart = request.session.get('cart', {})

    if not cart:
        messages.error(request, "Ваш кошик порожній!")
        return redirect('index')

    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.customer = request.user

            # --- АВТОМАТИЧНЕ ПРИЗНАЧЕННЯ МЕНЕДЖЕРА ---
            # Шукаємо всіх користувачів із роллю 'manager'
            managers = User.objects.filter(profile__role='manager')
            if managers.exists():
                # Призначаємо випадкового менеджера для розподілу навантаження
                order.assigned_manager = random.choice(managers)
            # ---------------------------------------

            order.save()

            for item_id, quantity in cart.items():
                item = Item.objects.get(id=item_id)
                OrderItem.objects.create(order=order, item=item, quantity=quantity)

            request.session['cart'] = {}
            messages.success(request, "Замовлення успішно оформлено!")
            return redirect('my_orders')
    else:
        form = OrderForm()

    return render(request, 'UI/order_form.html', {'form': form})
@login_required
def edit_order(request, pk):
    order = get_object_or_404(Order, pk=pk)

    # Перевірка власника об'єкта
    if order.customer != request.user:
        raise PermissionDenied

    if request.method == 'POST':
        form = OrderForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            messages.success(request, "Замовлення оновлено.")
            return redirect('my_orders')
    else:
        form = OrderForm(instance=order)
    return render(request, 'UI/order_form.html', {'form': form, 'edit': True})