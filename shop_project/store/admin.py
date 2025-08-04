from django.contrib import admin
from .models import Category, Product, Cart, CartItem


# Настройка для Category
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')  # Отображаемые поля в списке
    prepopulated_fields = {'slug': ('name',)}  # Автозаполнение slug
    search_fields = ('name',)  # Поиск по имени
    list_filter = ('name',)  # Фильтр по имени


# Настройка для Product
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'category', 'created_at', 'available')  # Отображаемые поля
    list_filter = ('category', 'available', 'created_at')  # Фильтры
    search_fields = ('name', 'description')  # Поиск
    prepopulated_fields = {'slug': ('name',)}  # Автозаполнение slug
    list_editable = ('price', 'available')  # Редактирование прямо в списке
    date_hierarchy = 'created_at'  # Навигация по датам
    ordering = ('-created_at',)  # Сортировка по дате (новые сверху)
    fieldsets = (  # Группировка полей в форме редактирования
        (None, {
            'fields': ('name', 'slug', 'category')
        }),
        ('Подробности', {
            'fields': ('description', 'price', 'image', 'available')
        }),
    )


# Настройка для Cart
@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('id', 'created_at', 'item_count')  # Поля в списке
    search_fields = ('id',)

    def item_count(self, obj):
        return obj.cartitem_set.count()

    item_count.short_description = 'Кол-во товаров'


# Настройка для CartItem
@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('cart', 'product', 'quantity')  # Поля в списке
    list_filter = ('cart',)  # Фильтр по корзине
    search_fields = ('product__name',)  # Поиск по имени продукта
    list_editable = ('quantity',)  # Редактирование количества


# Глобальные настройки админки
admin.site.site_header = "Админ-панель магазина"  # Заголовок
admin.site.site_title = "Управление магазином"  # Title в браузере
admin.site.index_title = "Добро пожаловать в админ-панель"  # Приветствие


class ProductAdmin(admin.ModelAdmin):
    ...
    actions = ['make_unavailable']

    def make_unavailable(self, request, queryset):
        queryset.update(available=False)
    make_unavailable.short_description = "Сделать товары недоступными"