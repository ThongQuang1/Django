

# Register your models here.
# charts/admin.py
from django.contrib import admin
from .models import Group, Product, Customer, Order, OrderItem

@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ("ma_nhom", "ten_nhom")

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("ma", "ten", "group", "gia_nhap")

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("ma", "ten", "phan_khuc")

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("ma_don", "thoi_gian", "customer")
    inlines = [OrderItemInline]
