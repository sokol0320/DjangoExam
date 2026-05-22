from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class Profile(models.Model):
    ROLE_CHOICES = [
        ('customer', 'Покупець'),
        ('manager', 'Менеджер'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=15, choices=ROLE_CHOICES, default='customer')

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()




class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Назва категорії")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Категорії"


class Item(models.Model):
    id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=200, verbose_name="Назва товару")
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='items', verbose_name="Категорія")
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, verbose_name="Ціна (грн)")
    image = models.ImageField(upload_to='products/', blank=True, null=True, verbose_name="Зображення") # Новое поле
    description = models.TextField(blank=True, verbose_name="Опис")
    characteristics = models.TextField(blank=True, verbose_name="Характеристики (кожна з нового рядка)")
    is_active = models.BooleanField(default=True, verbose_name="Активний")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title



class Order(models.Model):
    STATUS_CHOICES = [
        ('new', 'Нове'),
        ('processing', 'В обробці'),
        ('shipped', 'Відправлено'),
    ]
    # ПОЛЕ item УДАЛЕНО!
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='my_orders', verbose_name="Покупець")
    assigned_manager = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='managed_orders', verbose_name="Менеджер")
    comment = models.TextField(blank=True, verbose_name="Коментар до замовлення")
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='new')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Замовлення #{self.id} від {self.customer.username}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name="Замовлення")
    item = models.ForeignKey('Item', on_delete=models.CASCADE, verbose_name="Товар")
    quantity = models.PositiveIntegerField(default=1, verbose_name="Кількість")

    def __str__(self):
        return f"{self.quantity} x {self.item.title} (Замовлення #{self.order.id})"