# charts/models.py
from django.db import models

class Group(models.Model):
    ma_nhom = models.CharField(max_length=50, unique=True)
    ten_nhom = models.CharField(max_length=200)

    def __str__(self):
        return f"{self.ma_nhom} - {self.ten_nhom}"

class Product(models.Model):
    ma = models.CharField(max_length=50, unique=True)
    ten = models.CharField(max_length=300)
    group = models.ForeignKey(Group, on_delete=models.SET_NULL, null=True, blank=True)
    gia_nhap = models.FloatField(null=True, blank=True)

    def __str__(self):
        return f"{self.ma} - {self.ten}"

class Customer(models.Model):
    ma = models.CharField(max_length=50, unique=True)
    ten = models.CharField(max_length=300)
    phan_khuc = models.CharField(max_length=100, blank=True, null=True)
    # nếu bạn có 1 tập phân khúc cố định, có thể convert phan_khuc -> choices

    def __str__(self):
        return f"{self.ma} - {self.ten}"

class Order(models.Model):
    ma_don = models.CharField(max_length=100, unique=True)
    thoi_gian = models.DateTimeField(null=True, blank=True)
    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.ma_don

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)
    sl = models.IntegerField()
    don_gia = models.FloatField()
    thanh_tien = models.FloatField()

    def __str__(self):
        return f"{self.order.ma_don} - {self.product}"

# Create your models here.
